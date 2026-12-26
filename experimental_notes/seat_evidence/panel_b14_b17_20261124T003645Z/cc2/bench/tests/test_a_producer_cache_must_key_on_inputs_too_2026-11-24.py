# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_b14_b17_20261124T003645Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ca1c39ff11dd0dbda42756077a12b05ef9af0be8545885fee130eebbe6138246
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A bytes-only producer cache serves a STALE answer. The closure key does not.

WRITTEN 2026-11-24 by the free panel, as the runnable falsifier for brief Q4.

Q4 proposed caching a producer's execution against ``sha256`` of the producer's
own bytes, and asked what that gets wrong. This file ANSWERS BY EXECUTION rather
than by argument: it builds a producer that globs a directory, caches it, adds a
file to that directory, and then shows the 2 keys disagreeing --
``bytes_only_key`` is unchanged, so a bytes-only cache would serve the previous
count, while ``lookup`` correctly reports a miss.

IT IMPORTS THE REAL MODULE, never a retyped copy, because a model-authored copy
of the function under test proves nothing about the repository's actual code.

THE FIXTURE PRODUCER IS BUILT IN A TMP TREE, not taken from ``scripts/``, for 1
reason stated rather than implied: the mutation this file needs is ADDING A FILE
to a globbed directory, and doing that inside the real tree would alter what 68
of the 332 board guards measure while they are running. The MECHANISM is
identical -- the real case is
``a_rule_excluded_from_blocking_still_blocks_2026-11-08.py``, which globs
``bench/tests`` and is the board's slowest row at 97.83 s.
"""
from __future__ import annotations

import pathlib
import sys

import pytest

_HERE = pathlib.Path(__file__).resolve()


def _repo_root() -> pathlib.Path:
    """Walk up for a MARKER rather than counting path parents."""
    for c in [_HERE, *_HERE.parents]:
        if (c / "bench").is_dir() and (c / "hooks").is_dir():
            return c
    raise RuntimeError("cannot locate the repository root by marker")


ROOT = _repo_root()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bench.dm import _producer_cache as pc  # noqa: E402  the REAL module


GLOBBER = (
    "import pathlib, sys\n"
    "d = pathlib.Path('data')\n"
    "print(len(sorted(d.glob('*.txt'))))\n"
    "sys.exit(0)\n"
)
READER = (
    "import pathlib, sys\n"
    "print(pathlib.Path('data/one.txt').read_text().strip())\n"
    "sys.exit(0)\n"
)
SHELLER = (
    "import subprocess, sys\n"
    "subprocess.run([sys.executable, '-c', 'pass'], check=False)\n"
    "print('shelled')\n"
    "sys.exit(0)\n"
)
FAILER = "import sys\nsys.exit(3)\n"


@pytest.fixture()
def tree(tmp_path: pathlib.Path) -> pathlib.Path:
    """A minimal tree carrying the markers the module's root logic expects."""
    (tmp_path / "bench").mkdir()
    (tmp_path / "hooks").mkdir()
    (tmp_path / ".cdsfl_tmp").mkdir()
    d = tmp_path / "data"
    d.mkdir()
    (d / "one.txt").write_text("alpha\n")
    return tmp_path


def _producer(tree: pathlib.Path, name: str, src: str) -> pathlib.Path:
    p = tree / "scripts"
    p.mkdir(exist_ok=True)
    f = p / name
    f.write_text(src)
    return f


class TestTheTraceObservesInputsRatherThanDeclaringThem:
    def test_a_globbed_directory_is_recorded_as_an_input(self, tree):
        prod = _producer(tree, "globber_2026-11-24.py", GLOBBER)
        tr = pc.trace_run(prod, tree)
        assert tr["exit"] == 0, tr["stderr"]
        assert tr["stdout"].strip() == "1"
        assert "data" in tr["lists"], (
            "a directory LISTING is an input and must be recorded; a cache that "
            f"sees only opens would miss it. recorded={tr}")

    def test_an_opened_file_is_recorded_as_an_input(self, tree):
        prod = _producer(tree, "reader_2026-11-24.py", READER)
        tr = pc.trace_run(prod, tree)
        assert tr["exit"] == 0, tr["stderr"]
        assert "data/one.txt" in tr["opens"], tr


class TestTheProposedBytesOnlyKeyIsUnsound:
    """The falsifier proper: 2 keys, 1 mutation, opposite verdicts."""

    def test_adding_a_file_leaves_the_bytes_key_unchanged_but_invalidates_the_closure(self, tree):
        prod = _producer(tree, "globber_2026-11-24.py", GLOBBER)
        tr = pc.trace_run(prod, tree)
        assert tr["stdout"].strip() == "1"
        key_before = pc.store(tree, prod, tr)
        assert key_before != pc.UNCACHEABLE, "an input-closed producer must be cacheable"
        assert pc.lookup(tree, prod) is not None, "a fresh entry must be a hit"
        bytes_before = pc.bytes_only_key(prod)

        # THE MUTATION. The producer's own bytes are untouched; its INPUT moves.
        (tree / "data" / "two.txt").write_text("beta\n")
        assert prod.read_text() == GLOBBER, "the producer itself must not have changed"

        # The producer's CORRECT answer has changed.
        assert pc.trace_run(prod, tree)["stdout"].strip() == "2"

        # 1. The proposed key fails to notice. This is the defect, demonstrated.
        assert pc.bytes_only_key(prod) == bytes_before, (
            "FALSIFIED: expected the bytes-only key to be blind to an input "
            "change -- if it changed, the premise of this finding is wrong")

        # 2. The closure key does notice, so lookup reports a miss.
        assert pc.lookup(tree, prod) is None, (
            "FALSIFIED: the closure key served a STALE entry after its input "
            "moved; keying on the input set is then no better than keying on "
            "bytes and the fix does not work")

    def test_an_unchanged_tree_still_hits_so_the_cache_can_actually_pay(self, tree):
        """A key that invalidates on everything is sound and worthless."""
        prod = _producer(tree, "globber_2026-11-24.py", GLOBBER)
        pc.store(tree, prod, pc.trace_run(prod, tree))
        for attempt in range(3):
            assert pc.lookup(tree, prod) is not None, (
                f"attempt {attempt}: an untouched tree must HIT, else the cache "
                "never pays and the break-even argument is vacuous")


class TestTheFailSafesRefuseRatherThanGuess:
    def test_a_producer_that_shells_out_is_refused_not_cached(self, tree):
        prod = _producer(tree, "sheller_2026-11-24.py", SHELLER)
        tr = pc.trace_run(prod, tree)
        assert tr["exit"] == 0, tr["stderr"]
        assert tr["opaque"], "an opaque subprocess must be recorded"
        assert pc.store(tree, prod, tr) == pc.UNCACHEABLE
        assert pc.lookup(tree, prod) is None, (
            "20 of 159 producers invoke git; caching one wrongly costs a false "
            "green board, so an incomplete closure must never be stored")

    def test_a_failing_producer_is_never_cached(self, tree):
        prod = _producer(tree, "failer_2026-11-24.py", FAILER)
        tr = pc.trace_run(prod, tree)
        assert tr["exit"] == 3
        assert pc.store(tree, prod, tr) == pc.UNCACHEABLE
        assert pc.lookup(tree, prod) is None

    def test_a_deleted_input_invalidates_because_absence_is_state(self, tree):
        prod = _producer(tree, "reader_2026-11-24.py", READER)
        pc.store(tree, prod, pc.trace_run(prod, tree))
        assert pc.lookup(tree, prod) is not None
        (tree / "data" / "one.txt").unlink()
        assert pc.lookup(tree, prod) is None, (
            "a producer whose input vanished must re-run, not report the old "
            "answer")

    def test_an_absent_cache_file_is_a_miss_and_not_an_error(self, tree):
        prod = _producer(tree, "reader_2026-11-24.py", READER)
        assert pc.lookup(tree, prod) is None, (
            "the mechanism is ADDITIVE: with no cache present a caller must "
            "fall through to a normal execution")
