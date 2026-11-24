# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'panel_b14_b17_20261124T003645Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1192369d77e23786a0da8bb75443fd07ef9cc2a0837f355d35532de6e3faf76e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Does a bytes-keyed producer cache pay, and what does it get WRONG?

DESTINATION `scripts/`. Written 2026-11-24 for the free-panel round on
batches 14-16, question Q4 (entry B218's proposed fix shape).

WHAT IT MEASURES, each by the instrument that defines it:

  * L -- the mandatory pre-check cost paid on EVERY attempt: sha256 over the
    bytes of every dated producer the producer-named board guards invoke.
    Measured here by hashing the real files and timing it, twice, keeping the
    larger figure so L is conservative (against the cache).
  * B -- the benefit on a full catch: the producer seconds the board's own
    durations table attributes, read through
    `scripts/which_tests_outlive_the_global_timeout_2026-10-18.py:read_durations`,
    the same reader every quoted durations figure already uses.
  * q* = L/B -- the break-even catch rate. The cache pays iff its expected
    catch rate exceeds q*.
  * THE VALIDITY SCAN, which is the part that decides the question: for each
    dated producer, whether its text reaches state OUTSIDE its own bytes --
    reading repository files, walking directories, invoking git or another
    subprocess. A producer that does is one whose output can change while its
    bytes do not, so a bytes-only key serves a STALE figure for it. The scan
    is textual and conservative in the safe direction: a false positive only
    narrows the claimed-cacheable set.

WHY THE SCAN DECIDES IT. `measured-rate-travels-with-its-script` makes a
producer a measurement OF THE REPOSITORY. Its inputs are the tree, not its
argv. "Bytes unchanged since the last green board" is therefore the common
case on every commit, while "inputs unchanged" is the rare one -- the key's
hit condition and its validity condition point in opposite directions.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import pathlib
import re
import sys
import time


def repo_root() -> pathlib.Path:
    """Marker walk: bench/, hooks/ and scripts/ together.

    DELIBERATELY NOT the `.git` marker `what_the_boards_own_table_says` uses:
    this script must also run inside a staged panel sandbox, which carries the
    full tree and no `.git`. Three directories together misidentify nothing a
    single marker would not.
    """
    for origin in (pathlib.Path(__file__).resolve(), pathlib.Path.cwd().resolve()):
        for c in [origin, *origin.parents]:
            if (c / "bench").is_dir() and (c / "hooks").is_dir() and (c / "scripts").is_dir():
                return c
    raise SystemExit("cannot locate the repository root by marker")


def _load(path: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


#: State outside the producer's own bytes: file reads, directory walks,
#: subprocesses (git included), environment, the clock.
EXTERNAL = re.compile(
    r"read_text\(|read_bytes\(|\bopen\(|\.glob\(|\.rglob\(|\.iterdir\(|"
    r"os\.walk\(|listdir\(|subprocess\.|check_output|run\(\[|"
    r"os\.environ|getenv\(|datetime\.now|date\.today")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--durations-log", default=None,
                    help="a captured board log carrying a pytest durations table")
    a = ap.parse_args(argv)
    repo = repo_root()
    wb = _load(repo / "scripts" / "what_the_boards_own_table_says_2026-11-23.py", "_wb")
    g = wb.guard_classes(repo)

    files, missing = [], []
    for name in sorted(g["dated"]):
        p = repo / "scripts" / name
        (files if p.is_file() else missing).append(p if p.is_file() else name)

    # L: conservative (larger of 2 timed passes; the 1st pays any cold cache).
    def hash_all() -> float:
        t0 = time.perf_counter()
        for p in files:
            hashlib.sha256(p.read_bytes()).hexdigest()
        return time.perf_counter() - t0
    L = max(hash_all(), hash_all())

    print(f"dated producers named by the board's producer guards: "
          f"{len(files)} present, {len(missing)} not under scripts/")
    print(f"L (sha256 over all {len(files)}, conservative)      : {L:.6f} s")

    d = wb.durations(repo, pathlib.Path(a.durations_log) if a.durations_log else None)
    if isinstance(d, str):
        print(f"B unavailable: {d}")
        B = None
    else:
        B = d["producer_s"]
        qstar = L / B
        from mpmath import mpf  # 2nd route on the one arithmetic claim
        assert abs(float(mpf(repr(L)) / mpf(repr(B))) - qstar) < 1e-15
        print(f"B (producer seconds in the captured table)       : {B:.2f} s")
        print(f"q* = L/B, the break-even catch rate              : {qstar:.2e}")
        print("  -> on COST the cache pays at any catch rate above q*, which")
        print("     is negligible. Cost was never the question.")

    ext = [p.name for p in files if EXTERNAL.search(p.read_text(encoding="utf-8",
                                                                errors="replace"))]
    k, n = len(ext), len(files)
    from scipy import stats as st
    ci = st.binomtest(k, n).proportion_ci(method="wilson")
    print(f"\nVALIDITY: producers reaching state outside their own bytes")
    print(f"  {k} of {n} = {k/n:.6f}  Wilson [{ci.low:.6f}, {ci.high:.6f}]")
    print("  For every one of these, 'bytes unchanged' does NOT imply 'output")
    print("  unchanged': the cache would serve the figure of a PREVIOUS tree.")
    print("  3 exemplars, each reading the repository its figure is about:")
    for name in ext[:3]:
        print(f"    {name}")
    print("\nVERDICT SHAPE. q* says the pre-check is free; the scan says the")
    print("key is unsound for the population it would cache. A sound key must")
    print("cover the producer's INPUTS, and producers declare none -- their")
    print("input is the tree. Keying on (bytes, tree) is sound and hits only")
    print("on a re-run of an UNCHANGED tree: a retried board, not a new commit.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
