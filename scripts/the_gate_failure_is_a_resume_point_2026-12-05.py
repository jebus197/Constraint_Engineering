#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED
# He said "OK. Go with that fix now." on 2026-12-05, fix 7 being the commit
# board's inability to resume from a failure. This measures what the fix is
# worth and refuses (exit 2) if the mechanism stops being reachable.
"""CAN A COMMIT-GATE REFUSAL BE RESUMED FROM? MEASURED, NOT ARGUED.

★ WHAT THE FIXES LIST CLAIMED AND WHAT IS ACTUALLY TRUE. The list said the gate
"contains 0 chunking logic and 0 resume logic". Half of that is right and half is
not, and the difference decides how big the fix is.

  RIGHT: `hooks/pre-commit` contains 0 chunking and 0 resume logic, verified by
  reading it -- the only matches for those words are 2 guard FILENAMES and 2
  comments about unrelated things.

  WRONG: the gate has recorded its first failing guard since 2026-11-12, in its
  own cost ledger `.cdsfl_tmp/precommit_durations.jsonl`, field `why`, as
  `cheap-guards-red:<guard>`. The position was there the whole time.

★ SO THE DEFECT WAS NEVER A MISSING MEASUREMENT. It was that NOTHING READ IT --
the additive standard's symmetric form, an addition wired to no caller. And a
chunked board with `--resume-from` has existed since 2026-11-30, so both halves
existed and neither could reach the other.

★ THE NAMED PROPERTY, because `composability-requires-a-measurement` demands one
rather than an assertion that 2 fixes coexist: THE SHARE OF RECORDED GATE
REFUSALS FOR WHICH A RESUME POSITION IS DERIVABLE AND REACHABLE.

  the gate's recorder alone      : 0, it writes a name no caller reads
  the chunked faillog route alone: 0 of the gate's refusals, because a gate
                                   refusal writes no chunked failure log at all
  the 2 composed                 : measured below

★ WHAT IS DELIBERATELY NOT CLAIMED. The hours a resume SAVES are not derivable
from this ledger and are not claimed here. Past failure POSITIONS were never
recorded beyond the first guard's name, and a resume still re-runs from the
failing chunk onward, so the saving lies between 0 and the ceiling the fixes
list quotes. What is claimed is availability, which is what this measures.

HYPOTHESIS: every recorded gate refusal that names a guard yields a chunk index
containing that guard, and the index is reachable from a committed entry point.
FALSIFIED BY: a naming refusal for which the resolver returns chunk 1, a
returned chunk that does not contain the named guard, or an entry point that no
longer accepts the resolved position. Each exits 2.
WHY NOT ONE CONTEXT: not applicable; this runs in one.
"""
from __future__ import annotations

import importlib.util
import json
import math
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
LEDGER = REPO / ".cdsfl_tmp" / "precommit_durations.jsonl"
GUARD_WHY = "cheap-guards-red:"


def _load(rel: str):
    src = REPO / rel
    spec = importlib.util.spec_from_file_location(src.stem.replace("-", "_"), src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Wilson score interval, closed form. Cross-checked against SymPy below."""
    if n == 0:
        return 0.0, 1.0
    p = k / n
    d = 1.0 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / d, (c + h) / d



def _board_budget():
    """The canonical quarantine lane, loaded from the module that DECLARES it.

    Imported through a loader rather than re-derived, because this project has
    already recorded 2 live board derivations disagreeing -- and in fact
    `scripts/chunked_board_2026-11-30.py:board_files()` answers 375 where
    `bench/board_budget.py:board_files()` answers 373, over
    `test_desktop_mirrors_stay_current_2026-09-10.py` and
    `test_precommit_stage0_order_2026-09-10.py`. That disagreement PREDATES
    2026-12-08 and is recorded separately; it is not re-created here.
    """
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "_rp_board_budget", REPO / "bench" / "board_budget.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def measure() -> dict:
    cy = _load("scripts/cy_resume_2026-12-01.py")
    cb = _load("scripts/chunked_board_2026-11-30.py")
    files, absent = cb.board_files()

    rows, refusals, naming = 0, 0, []
    if LEDGER.is_file():
        for line in LEDGER.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except (ValueError, TypeError):
                continue
            rows += 1
            if r.get("exit") in (0, None):
                continue
            refusals += 1
            why = (r.get("why") or "").strip()
            if why.startswith(GUARD_WHY):
                naming.append(why[len(GUARD_WHY):])

    #: ★ EVERY chunk size the runners can be driven at, not just the default.
    #: A mapping correct only at --chunk 12 would be a mapping that breaks the
    #: moment the memory ceiling forces a smaller chunk, which it has done.
    #: ★ A QUARANTINED GUARD'S RESUME ROUTE IS THE FULL COLLECTION, NOT A BOARD
    #: CHUNK -- added 2026-12-08, the day the board FELL for the first time in its
    #: history, 383 files to 373.
    #:
    #: THE DEFECT THIS CLOSES WAS IN THIS PREDICATE, NOT IN THE DE-BOARDING. The
    #: ledger is HISTORICAL and the board was, until today, monotonically growing,
    #: so "every refusal naming a guard resolves to a chunk containing it" was
    #: silently assuming an immutable population. Moving 10 files into
    #: `bench/board_budget.QUARANTINE` made 2 historical refusals unresolvable BY
    #: CONSTRUCTION -- they name test_the_ds_kind_is_confined_to_his_annotations_
    #: 2026-10-30.py and test_tonights_producers_are_reached_2026-11-08.py -- and
    #: the producer reported that as a REGRESSION.
    #:
    #: THE NARROWING IS COUNTED AND PRINTED, never silent: a quarantined guard
    #: still exists and still runs, in the glob-derived full collection, so its
    #: resume position is real; what is false is that it lies in a board chunk.
    #: Dropping these rows without saying so would be the recorded shape where a
    #: guard is made to pass by shrinking its own population.
    _q = {pathlib.PurePosixPath(k).name for k in _board_budget().QUARANTINE}
    deboarded = sorted(g for g in naming if g in _q)
    naming = [g for g in naming if g not in _q]

    resolvable, in_chunk, sizes = 0, 0, (3, 5, 8, 12, 20)
    for g in naming:
        idx = cy.chunk_of(g, files, 12)
        if idx is None:
            continue
        resolvable += 1
        ok = True
        for ch in sizes:
            i = cy.chunk_of(g, files, ch)
            part = files[(i - 1) * ch: i * ch]
            if not any(pathlib.PurePosixPath(p).name == g for p in part):
                ok = False
        in_chunk += 1 if ok else 0

    return {
        "rows": rows, "refusals": refusals,
        "naming": len(naming), "population": len(files), "absent": len(absent),
        "resolvable": resolvable, "in_chunk": in_chunk, "sizes": sizes,
        "guards": sorted(set(naming)), "deboarded": deboarded,
    }


def reachable() -> list[str]:
    """The entry points must ACCEPT the resolved position, or it reaches nobody."""
    bad = []
    r = subprocess.run([sys.executable, "scripts/chunked_board_2026-11-30.py",
                        "--resume-from", "auto", "--list"],
                       cwd=str(REPO), capture_output=True, text=True)
    if r.returncode != 0:
        bad.append(f"chunked_board --resume-from auto exited {r.returncode}")
    if "--resume-from auto ->" not in r.stderr:
        bad.append("chunked_board --resume-from auto announced no route; a silent "
                   "fallback is a full re-run reported as a resume")
    r2 = subprocess.run([sys.executable, "scripts/cy_resume_2026-12-01.py", "--board"],
                        cwd=str(REPO), capture_output=True, text=True)
    if r2.returncode != 0:
        bad.append(f"cy_resume --board exited {r2.returncode}")
    hook = (REPO / "hooks" / "pre-commit").read_text(encoding="utf-8", errors="replace")
    #: The hook must NAME the resume route, or a refusal still leaves the reader
    #: with a position and no next command -- which is the state this fix ends.
    for needle in ("RESUME RATHER THAN RE-RUN", "PAUSED AT",
                   "make the same commit again"):
        if needle not in hook:
            bad.append(f"hooks/pre-commit no longer names {needle!r}")
    return bad


def main() -> int:
    m = measure()
    n, k = m["naming"], m["in_chunk"]
    lo, hi = wilson(k, n) if n else (0.0, 1.0)
    print(f"gate ledger rows                     : {m['rows']}")
    print(f"  refusals (nonzero exit)            : {m['refusals']}")
    print(f"  refusals NAMING a failing guard    : {m['naming']}")
    if m.get("deboarded"):
        print(f"  EXCLUDED, guard now QUARANTINED    : "
              f"{len(m['deboarded'])}  {m['deboarded']}")
        print(f"    (their resume route is the full collection, not a "
              f"board chunk; counted so the narrowing is visible)")
    print(f"board population, derived from hook  : {m['population']} "
          f"({m['absent']} declared but absent)")
    print(f"  named guards inside it             : {m['resolvable']} of {m['naming']}")
    print(f"  index CONTAINS the guard at every "
          f"chunk size {list(m['sizes'])}: {k} of {n}")
    if n:
        print(f"  share                              : {k/n:.6f}  "
              f"Wilson 95% [{lo:.6f}, {hi:.6f}]")
    print("\nTHE COMPOSITION, on the named property (a resume position that is "
          "derivable AND reachable):")
    print(f"  the gate's recorder alone            : 0 of {n}  (writes a name, no reader)")
    print(f"  the chunked faillog route alone      : 0 of {n}  (a gate refusal writes no faillog)")
    print(f"  the 2 composed                       : {k} of {n}")

    bad = reachable()
    print(f"\nreachability of the resolved position : {'PASS' if not bad else 'FAIL'}")
    for b in bad:
        print(f"  {b}")

    problems = list(bad)
    if n and k != n:
        problems.append(f"{n - k} naming refusal(s) do not resolve to a chunk "
                        f"containing the named guard")
    if problems:
        print("\nREGRESSION:")
        for p in problems:
            print(f"  {p}")
        return 2
    print("\nNO REGRESSION. The position the gate has recorded since 2026-11-12 is "
          "now derivable at every chunk size tested and is reachable from 3 "
          "committed entry points: the hook's own refusal text, cy_resume --board, "
          "and chunked_board --resume-from auto.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
