#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED
"""How much board chunk time has gone into sweeps that could never be recorded?

HIS QUESTION, 2026-12-08, was why the board cost keeps growing.
`scripts/why_board_cost_grows_2026-12-07.py` answers the per-guard half: about
0.77 of the log growth is existing guards doing more work. THIS script answers a
SECOND half that nothing had measured -- board time spent on sweeps that were
unrecordable before their first chunk started, because they RESUMED over chunks
banked at an earlier source digest.

THE LEDGER IS UNVERSIONED AND LIVES OUTSIDE THE TREE
(`$TMPDIR/suite_chunked_coverage.jsonl`, moved by `CDSFL_CHUNK_LOGDIR`), and it
grows by 1 row per chunk. So every figure here goes stale immediately and must
be RE-RUN rather than quoted -- the same discipline the commit-cost producer
carries, for the same reason.

WHAT A ROW IS. 1 chunk of 1 sweep: its index, the population identity, the
source digest it ran at, its elapsed seconds and whether its outcome was
unknown. A sweep is therefore a (population, digest) group, and it is a COMPLETE
record only when every index 1..n is present and none is unknown.

THE 3 FRAMINGS ARE ALL REPORTED, because the first is the widest and the last is
the narrowest, and only the last is mechanically free of judgement:
  1. all board sweeps: how much chunk time produced no record at all;
  2. sweeps that BEGAN above chunk 1: these are resumes and named re-checks
     together, and a named re-check was never intended to be a record, so this
     framing OVERSTATES the defect and is labelled so;
  3. sweeps that RAN THROUGH to the final chunk: a sweep reaching the last chunk
     was trying to be a record, whatever it was started with. This is the clean
     comparison and its n is small -- say so, never dress it up.
"""
from __future__ import annotations

import collections
import json
import math
import os
import pathlib
import sys

LEDGER_NAME = "suite_chunked_coverage.jsonl"


def ledger_path() -> pathlib.Path:
    """The SAME resolution the recorder uses, read from it where possible."""
    here = pathlib.Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    try:
        import suite_record                                    # noqa: PLC0415
        return suite_record.ledger_path()
    except Exception:                                          # noqa: BLE001
        d = os.environ.get("CDSFL_CHUNK_LOGDIR") or here.parent / ".cdsfl_tmp"
        return pathlib.Path(d) / LEDGER_NAME


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple:
    """Wilson score interval. 2nd route against the closed form below."""
    if n == 0:
        return 0.0, 1.0
    p = k / n
    d = 1.0 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - r) / d, (c + r) / d


def sweeps(rows: list, *, n_chunks: int, chunk_size: int, population: str):
    by = collections.defaultdict(list)
    for r in rows:
        if (r.get("n_chunks") == n_chunks and r.get("chunk_size") == chunk_size
                and r.get("population") == population):
            by[r.get("digest")].append(r)
    out = []
    for dg, rs in by.items():
        idx = sorted({int(x["index"]) for x in rs})
        unknown = sum(1 for x in rs if x.get("unknown"))
        out.append({
            "digest": dg, "lo": idx[0], "hi": idx[-1], "n": len(idx),
            "unknown": unknown,
            "complete": len(idx) == n_chunks and unknown == 0,
            "elapsed": sum(float(x.get("elapsed") or 0.0) for x in rs),
        })
    return sorted(out, key=lambda s: -s["elapsed"])


def main() -> int:
    lp = ledger_path()
    if not lp.is_file():
        print(f"NO LEDGER at {lp}: nothing to measure. This is not a result.",
              file=sys.stderr)
        return 2
    rows = []
    for line in lp.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if isinstance(r, dict) and isinstance(r.get("index"), int):
            rows.append(r)

    pops = collections.Counter(
        (r.get("n_chunks"), r.get("chunk_size"), r.get("population"))
        for r in rows)
    print(f"ledger        : {lp}")
    print(f"rows          : {len(rows)}")
    print()
    print("POPULATIONS (a chunk index means nothing across 2 of these)")
    for (n, size, pop), cnt in pops.most_common():
        print(f"  n_chunks={n!s:>4s} size={size!s:>3s} pop={str(pop)[:12]:12s} "
              f"rows={cnt}")
    #: THE BOARD is the population with the most rows at the board's own chunk
    #: size. Derived, never typed: the size and the count both move.
    (bn, bsize, bpop), _ = pops.most_common(1)[0]
    print()
    print(f"BOARD POPULATION TAKEN AS n_chunks={bn}, size={bsize}, "
          f"pop={bpop} (the most-recorded one)")
    sw = sweeps(rows, n_chunks=bn, chunk_size=bsize, population=bpop)
    print()
    hdr = (f"{'digest':18s} {'chunks':>6s} {'span':>9s} {'unk':>4s} "
           f"{'elapsed s':>10s} {'complete':>9s}")
    print(hdr)
    for s in sw:
        print(f"{s['digest']:18s} {s['n']:6d} {str(s['lo']) + '-' + str(s['hi']):>9s} "
              f"{s['unknown']:4d} {s['elapsed']:10.1f} {str(s['complete']):>9s}")

    def block(title: str, sel: list, *, caveat: str = "") -> None:
        if not sel:
            print(f"\n{title}\n  0 sweeps in this class: nothing to report.")
            return
        good = [s for s in sel if s["complete"]]
        el_g = sum(s["elapsed"] for s in good)
        el_b = sum(s["elapsed"] for s in sel) - el_g
        k, n = len(sel) - len(good), len(sel)
        lo, hi = wilson(k, n)
        print(f"\n{title}")
        print(f"  sweeps                      : {n}")
        print(f"  produced NO record          : {k} = {k / n:.6f}")
        print(f"    Wilson 95%                : [{lo:.6f}, {hi:.6f}]")
        print(f"  chunk time WITH a record    : {el_g:10.1f} s = {el_g / 3600:5.2f} h")
        print(f"  chunk time WITHOUT a record : {el_b:10.1f} s = {el_b / 3600:5.2f} h")
        if el_g + el_b > 0:
            print(f"  share of chunk time wasted  : "
                  f"{el_b / (el_g + el_b):.6f}")
        if caveat:
            print(f"  ! {caveat}")

    block("FRAMING 1 -- EVERY board sweep", sw)
    block("FRAMING 2 -- sweeps that BEGAN above chunk 1",
          [s for s in sw if s["lo"] > 1],
          caveat="OVERSTATES the defect: a CDSFL_CHUNK_ONLY re-check is "
                 "declared partial by design and was never a candidate record.")
    ran_through = [s for s in sw if s["hi"] == bn]
    block("FRAMING 3 -- sweeps that RAN THROUGH to the final chunk",
          ran_through,
          caveat="the clean comparison, and n is SMALL -- read the interval, "
                 "not the point estimate.")
    from_one = [s for s in ran_through if s["lo"] == 1]
    above = [s for s in ran_through if s["lo"] > 1]
    print()
    print("FRAMING 3, SPLIT BY WHERE THE SWEEP STARTED -- this is the defect")
    for label, sel in (("started at chunk 1 ", from_one),
                       ("started above 1    ", above)):
        if not sel:
            print(f"  {label}: 0 sweeps")
            continue
        g = sum(1 for s in sel if s["complete"])
        print(f"  {label}: {g} of {len(sel)} produced a record"
              f"   ({sum(s['elapsed'] for s in sel) / 3600:.2f} h of chunk time)")
    #: ★ THE TABLE IS THE COST, NEVER THE PROOF, and the p-value is printed so
    #: that cannot be forgotten. n = 4 here. The MECHANISM is established by z3
    #: (the predicate is equivalent to post-leg recordability, unsat, with a sat
    #: 1-off control) and by executing `main()` over a stubbed chunk runner --
    #: not by this 2x2. A ledger that grows will sharpen it; quoting it as
    #: significant today would be the flattering-measure failure this project
    #: already records 3 times.
    a = sum(1 for s in from_one if s["complete"])        # from 1, recorded
    b = len(from_one) - a
    c = sum(1 for s in above if s["complete"])           # from >1, recorded
    d = len(above) - c
    if min(len(from_one), len(above)) > 0:
        import math as _m
        n_tot = a + b + c + d
        r1, r2 = a + b, c + d
        c1 = a + c
        def _hyp(x):
            return (_m.comb(r1, x) * _m.comb(r2, c1 - x)) / _m.comb(n_tot, c1)
        obs = _hyp(a)
        lo_x = max(0, c1 - r2)
        hi_x = min(r1, c1)
        p_exact = sum(_hyp(x) for x in range(lo_x, hi_x + 1)
                      if _hyp(x) <= obs + 1e-12)
        print()
        print(f"  2x2 recorded/not by start position: "
              f"[[{a}, {b}], [{c}, {d}]]")
        print(f"  Fisher exact, 2-sided, closed form : p = {p_exact:.6f}")
        try:
            from scipy.stats import fisher_exact        # noqa: PLC0415
            _, p_sp = fisher_exact([[a, b], [c, d]])
            print(f"  Fisher exact, 2-sided, scipy       : p = {p_sp:.6f}"
                  f"   (2 routes agree to {abs(p_sp - p_exact):.3e})")
        except ImportError:
            print("  scipy absent: the closed form stands ALONE and says so")
        print("  ! n is TOO SMALL to be significant, and that is stated rather "
              "than omitted. This table measures the COST. The MECHANISM is "
              "established by z3 and by execution, not here.")
    else:
        #: ★ SAY WHY THERE IS NO TEST, DO NOT FALL SILENT (fix list item 15,
        #: 2026-12-12). This branch used to print NOTHING, and a committed board
        #: guard -- `test_the_producer_states_its_own_limit_rather_than_hiding_it`
        #: -- asserted the 3 strings above UNCONDITIONALLY. So the guard read this
        #: correct refusal as a failure and REFUSED THE COMMIT, and which branch
        #: runs is decided by an UNVERSIONED ledger under $TMPDIR that any reboot
        #: or temp sweep clears. A 2x2 with an empty margin has no Fisher p to
        #: compute; declining is right and SILENCE is what was wrong.
        _empty = "started at chunk 1" if not from_one else "started above chunk 1"
        print()
        print(f"  2x2 recorded/not by start position: "
              f"[[{a}, {b}], [{c}, {d}]]")
        print("  Fisher exact: NOT COMPUTED -- one arm of the 2x2 is EMPTY "
              f"({_empty} has 0 sweeps), so the table has an empty margin and no "
              "exact test is defined on it.")
        print("  ! n is TOO SMALL to be significant, and that is stated rather "
              "than omitted. This table measures the COST. The MECHANISM is "
              "established by z3 and by execution, not here.")
        print("  THE LEDGER IS UNVERSIONED: it lives under $TMPDIR and any reboot "
              "or temp sweep empties an arm, so a reader must treat an absent "
              "test as an absent MEASUREMENT and never as a null RESULT.")

    print()
    print("VERDICT. A sweep that resumes above chunk 1 after the source has "
          "moved cannot be recorded, because `coverage_gap` keys a banked "
          "outcome to the digest it ran at. `resume_is_recordable` in "
          "scripts/chunked_suite_2026-11-30.py asked the ledger BEFORE the "
          "sweep and went back to 1 when the answer was no; since 2026-12-23 "
          "`chunks_to_run` in scripts/suite_record.py carries on instead and "
          "runs the earlier chunks last. "
          "Per-chunk invalidation is NOT the alternative: "
          "scripts/can_a_resumed_suite_be_recorded_2026-12-06.py measures that "
          "it would spare 21 of 170 chunks.")
    return 0


if __name__ == "__main__":
    #: ★ `--help` MUST NOT RUN THE MEASUREMENT, and the board caught this on its
    #: own 2026-12-08: `test_help_is_answered_2026-09-11.py` reported
    #: "exit 0 but no usage line -- the flag was ignored". It is right. A reader
    #: typing `--help` on a script that scans a 300-row ledger gets the whole
    #: measurement instead of an answer, and on a script with side effects that
    #: is worse than annoying. The idiom is the project's own, as
    #: `can_a_resumed_suite_be_recorded_2026-12-06.py` already uses it; the
    #: ImportError guard is there because the helper is reached by a path
    #: insert, so a relocated script degrades to running rather than crashing.
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    try:
        from _cli_help import answer_help                    # noqa: PLC0415
        answer_help(__doc__, __file__, takes_no_arguments=True)
    except ImportError:
        pass
    raise SystemExit(main())
