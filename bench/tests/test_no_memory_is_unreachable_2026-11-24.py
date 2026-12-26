#!/usr/bin/env python3
"""Every memory file must be reachable by at least 1 route, and the producer must say so by EXECUTION.

DESTINATION `bench/tests/`. Entry B243, 15 of 381 memory files are reachable by
no route -- WITHDRAWN, because the measured figure is 0.

WHY THIS GUARD EXISTS. On 2026-11-24 an unreachable-memory count was reported as
218, then 41, then 15, then 0. Every one of those figures reproduced exactly;
each fall came from finding a ROUTE that had not been enumerated. A claim of the
form "N items lack property X" is only as strong as the enumeration of ways to
have X, and nothing checked that enumeration. The repair is a producer that
derives the set on every run, and this guard is what makes the producer binding
rather than decorative -- `additive-standard`'s symmetric form: an addition
nothing reaches is not additive.

★ IT ASSERTS NON-VACUITY BEFORE IT ASSERTS THE RESULT. "0 unreachable" passes
trivially if the population is empty, if the glob matched nothing, or if every
file got excluded as a backup. So the population must be non-empty, the backup
exclusion must have actually excluded something, and at least 4 routes must have
been walked. Without those, a producer that silently stopped working would make
this guard green in exactly the state it exists to detect.

★ IT PINS A RELATION, NOT THE WAYPOINT LEVELS. The per-route counts move with
every memory added and with the route ORDER the producer walks -- 230/48/17/0
over 393 files where an earlier run gave 218/41/15/0 over 381. Pinning those
numbers would make a correct producer go red the next time a memory is written,
which is the defect of pinning current behaviour as correct. What is pinned is
that the cumulative unreachable count NEVER RISES as routes are added, which is
true by construction and false if the producer's accumulation breaks.

★ AND IT PINS THE ABSENT-DIRECTORY PATH AS DISTINCT FROM HEALTHY. The memory
directory lives OUTSIDE the repository, so a fresh clone has no subject to
measure. A guard that skipped there would be silent on every machine but this
one. Instead the producer exits 2 and says in as many words that nothing was
checked, and that is asserted -- "nothing to check" must never be reported as
"nothing wrong".
"""
from __future__ import annotations

import pathlib
import re
import subprocess
import sys

import pytest


def _repo() -> pathlib.Path:
    for start in (pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve()):
        for c in [start, *start.parents]:
            if ((c / "bench").is_dir() and (c / "hooks").is_dir()
                    and (c / "scripts").is_dir()):
                return c
    raise AssertionError("cannot locate the repository root by marker")


REPO = _repo()
PRODUCER = REPO / "scripts" / "is_any_memory_unreachable_2026-11-24.py"


def _run(*args: str) -> subprocess.CompletedProcess:
    assert PRODUCER.is_file(), (
        f"{PRODUCER.relative_to(REPO)} is ABSENT. This guard and the memory note "
        f"'an enumeration of routes is not a measurement' both cite it as the "
        f"only place the unreachable set may be quoted from. A cited producer no "
        f"clone can run is not evidence.")
    return subprocess.run([sys.executable, str(PRODUCER), *args],
                          capture_output=True, text=True, timeout=300,
                          cwd=str(REPO))


@pytest.fixture(scope="module")
def live() -> subprocess.CompletedProcess:
    return _run()


def _int_after(text: str, label: str) -> int:
    m = re.search(re.escape(label) + r"[^0-9\-]*(-?\d+)", text)
    assert m, f"the producer's output does not carry {label!r}:\n{text}"
    return int(m.group(1))


def _waypoints(text: str) -> list[tuple[str, int, int]]:
    """(route, reached, unreachable) for each cumulative route line."""
    out = []
    for m in re.finditer(
            r"^\s*\+\s+(\S+)\s+new\s+(\d+)\s+reached\s+(\d+)\s+UNREACHABLE\s+(\d+)\s*$",
            text, re.M):
        out.append((m.group(1), int(m.group(3)), int(m.group(4))))
    return out


def test_the_producer_runs_at_all(live):
    assert live.returncode in (0, 1, 2), (
        f"the producer exited {live.returncode}, which is none of its 3 declared "
        f"codes.\nstdout:\n{live.stdout}\nstderr:\n{live.stderr}")
    assert live.stdout.strip(), "the producer printed nothing"


def test_the_memory_directory_is_either_measured_or_declared_absent(live):
    if live.returncode == 2:
        assert "MEM DIR ABSENT" in live.stdout
        assert "NOT a clean result" in live.stdout, (
            "an absent memory directory must say that nothing was checked, "
            "because 'nothing to check' read as 'nothing wrong' is the exact "
            "failure this producer exists to prevent")
        pytest.skip("memory directory is outside the repository and absent here; "
                    "the absent path itself is asserted above and in "
                    "test_an_absent_directory_is_not_a_clean_result")
    assert "POPULATION (memories)" in live.stdout


def test_the_population_is_not_empty(live):
    if live.returncode == 2:
        pytest.skip("no memory directory on this machine")
    n = _int_after(live.stdout, "POPULATION (memories):")
    assert n > 0, ("the population is empty, so '0 unreachable' would pass "
                   "vacuously; the glob or the exclusion has broken")


def test_the_backup_exclusion_actually_excluded_something(live):
    """The 218 came from counting the trim tool's own backups as memories."""
    if live.returncode == 2:
        pytest.skip("no memory directory on this machine")
    excluded = _int_after(live.stdout, "dated backups EXCLUDED:")
    assert excluded > 0, (
        "0 backups were excluded, so the exclusion that fixed the 218 is "
        "untested by this run. A population must exclude its own instruments, "
        "and an exclusion that excludes nothing cannot be shown to work.")

    # ★ AND THE COUNT MUST TIE, because the line above only asserts what the
    # producer PRINTS. Found by mutation on 2026-11-24: removing the exclusion
    # from the population construction left this printed figure untouched, so
    # the assertion above stayed green while the behaviour it names was gone --
    # `execute-do-not-grep` inside a guard that looked behavioural. The identity
    # below cannot hold unless the population genuinely excludes both sets.
    all_md = _int_after(live.stdout, "all .md files:")
    surfaces = _int_after(live.stdout, "index + siblings:")
    population = _int_after(live.stdout, "POPULATION (memories):")
    assert all_md == excluded + surfaces + population, (
        f"the partition does not tie: {all_md} files != {excluded} backups + "
        f"{surfaces} index/sibling + {population} memories = "
        f"{excluded + surfaces + population}. Either the exclusion is not "
        f"applied to the population it reports, or a file is being counted "
        f"twice.")


def test_at_least_four_routes_are_walked(live):
    if live.returncode == 2:
        pytest.skip("no memory directory on this machine")
    wp = _waypoints(live.stdout)
    assert len(wp) >= 4, (
        f"only {len(wp)} route(s) were walked. The count fell to 0 only on the "
        f"4th route; a producer walking fewer has lost one, and the figure it "
        f"reports is about its own enumeration rather than about reachability.")
    routes = [w[0] for w in wp]
    assert any("OVERFLOW" in r.upper() for r in routes), (
        f"the overflow route is the one that took the count to 0 and it is "
        f"absent from {routes}")
    assert any("wikilink" in r.lower() for r in routes), (
        f"the wikilink route is the only route to some memories and it is "
        f"absent from {routes}")


def test_the_cumulative_unreachable_count_never_rises(live):
    """Adding a route can only reach more, so this is true by construction."""
    if live.returncode == 2:
        pytest.skip("no memory directory on this machine")
    wp = _waypoints(live.stdout)
    seq = [w[2] for w in wp]
    assert seq == sorted(seq, reverse=True), (
        f"the cumulative unreachable counts {seq} are not non-increasing. Each "
        f"route only ADDS to the reachable set, so a rise means the "
        f"accumulation is broken rather than that a memory was lost.")
    reached = [w[1] for w in wp]
    assert reached == sorted(reached), (
        f"the cumulative reached counts {reached} are not non-decreasing")


def test_no_memory_is_unreachable(live):
    if live.returncode == 2:
        pytest.skip("no memory directory on this machine")
    k = _int_after(live.stdout, "UNREACHABLE MEMORIES:")
    assert k == 0, (
        f"{k} memory file(s) are reachable by no route. A memory with no pointer "
        f"is not loaded and not linked, so it cannot inform anything. Add a "
        f"pointer, or a [[wikilink]] from a memory that is itself reachable. "
        f"The producer names the set:\n{live.stdout}")
    assert live.returncode == 0, (
        f"0 unreachable was reported but the exit code was {live.returncode}")


def test_an_absent_directory_is_not_a_clean_result(tmp_path):
    """The distinct third exit code, asserted on every machine."""
    missing = tmp_path / "no-memory-dir-here"
    r = _run("--mem-dir", str(missing))
    assert r.returncode == 2, (
        f"an absent memory directory exited {r.returncode}, not 2. 0 would be "
        f"read as healthy and 1 as a real defect; both are wrong when nothing "
        f"was measured.\nstdout:\n{r.stdout}")
    assert "MEM DIR ABSENT" in r.stdout
    assert "NOT a clean result" in r.stdout
    assert "UNREACHABLE MEMORIES" not in r.stdout, (
        "a run that measured nothing must not print a reachability verdict")


def test_the_producer_uses_the_loaders_own_parser():
    """Not a text assertion about style: a DIFFERENT parser is the defect.

    `execute-do-not-grep` applies to the producer's dependency, not to its
    prose. If this producer grew a regex of its own for index pointers, it and
    the loader could each be internally correct and disagree with each other --
    which is how 2 self-consistent descriptions of one format drift apart. The
    import is the contract, so the import is what is checked.
    """
    src = PRODUCER.read_text(encoding="utf-8")
    assert "_memory_index_pointers" in src, (
        "the producer no longer calls the loader's own pointer parser")
    assert "cdsfl_sv" in src, (
        "the producer no longer sources its parser from scripts/cdsfl_sv.py")
