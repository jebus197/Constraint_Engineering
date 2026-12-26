#!/usr/bin/env python3
"""Can the coverage gap say COMPLETE while the stitched counts lose a chunk?

★ FOUND BY READING MY OWN FIX OF 2026-12-06, NOT BY A FAILING TEST. The ledger
is APPEND-ONLY, so one chunk may hold SEVERAL rows at one source digest -- a
chunk that aborted and was then re-run clean is the ordinary case, and it is
exactly the case his order exists to serve.

2 FUNCTIONS IN `scripts/suite_record.py` THEN SELECT AMONG THOSE ROWS, AND THEY
SELECT DIFFERENTLY:
  * `coverage_gap`      builds `{r["index"]: r for r in mine ...}` -- a dict
                        comprehension, so the LAST row for an index wins.
  * `stitched_counts`   skips `if idx in seen`, so the FIRST row wins.

THE QUESTION WITH CONTENT is not whether a contradiction is a contradiction. It
is whether those 2 selectors can disagree on a run the gap calls COMPLETE. If
they can, the record is declared complete while its counts come from superseded
rows -- an UNDERCOUNT, which is not a false green but is a false record, and the
suite record is read downstream as the suite's size.

2 INDEPENDENT ROUTES, per the project's cross-verification rule: z3 over a
bounded model, and exhaustive enumeration over the same domain in pure Python.
A solver agreeing with a brute-force count is evidence; a solver alone is a
claim about a model.

THE HONEST LIMIT, stated before the result: once BOTH selectors are made to
agree the follow-up unsat is ARITHMETIC, not insight -- the same weakness this
project records against its own C1/C2 proof. The content is the WITNESS below.
"""
import itertools
import sys

import z3

CHUNKS = 2
ROWS = 2                      # rows per chunk in the bounded model
MAXCOUNT = 3


def z3_route():
    """sat means the 2 selectors CAN disagree on a run called COMPLETE."""
    s = z3.Solver()
    present = [[z3.Bool(f"p_{c}_{r}") for r in range(ROWS)] for c in range(CHUNKS)]
    unknown = [[z3.Bool(f"u_{c}_{r}") for r in range(ROWS)] for c in range(CHUNKS)]
    count = [[z3.Int(f"n_{c}_{r}") for r in range(ROWS)] for c in range(CHUNKS)]

    for c in range(CHUNKS):
        for r in range(ROWS):
            s.add(count[c][r] >= 0, count[c][r] <= MAXCOUNT)
            #: An ABORTED chunk reports no counts: that is what "unknown" means.
            s.add(z3.Implies(unknown[c][r], count[c][r] == 0))
            #: A row that is absent contributes nothing and cannot be selected.
            s.add(z3.Implies(z3.Not(present[c][r]), count[c][r] == 0))

    def last_sel(c, field):
        """The HIGHEST-index present row -- `coverage_gap`'s dict comprehension."""
        out = field[c][0]
        for r in range(1, ROWS):
            out = z3.If(present[c][r], field[c][r], out)
        return out

    def first_sel(c, field):
        """The LOWEST-index present row -- `stitched_counts`'s seen-set."""
        out = field[c][ROWS - 1]
        for r in range(ROWS - 2, -1, -1):
            out = z3.If(present[c][r], field[c][r], out)
        return out

    #: THE GAP IS EMPTY: every chunk has a present row, and the row the gap
    #: selects is not unknown.
    for c in range(CHUNKS):
        s.add(z3.Or(*present[c]))
        s.add(z3.Not(last_sel(c, unknown)))

    gap_total = z3.Sum([last_sel(c, count) for c in range(CHUNKS)])
    stitch_total = z3.Sum([first_sel(c, count) for c in range(CHUNKS)])
    s.add(stitch_total != gap_total)

    res = s.check()
    if res != z3.sat:
        return str(res), None
    m = s.model()
    w = {"rows": [], "gap_total": m.eval(gap_total).as_long(),
         "stitch_total": m.eval(stitch_total).as_long()}
    for c in range(CHUNKS):
        for r in range(ROWS):
            if z3.is_true(m.eval(present[c][r])):
                w["rows"].append((c + 1, r,
                                  bool(z3.is_true(m.eval(unknown[c][r]))),
                                  m.eval(count[c][r]).as_long()))
    return "sat", w


def enumerate_route():
    """The same question by brute force. Returns (n_states, n_disagreeing)."""
    states = disagree = 0
    cell = [(p, u, n) for p in (False, True) for u in (False, True)
            for n in range(MAXCOUNT + 1)
            if not (u and n) and not (not p and n)]
    for combo in itertools.product(cell, repeat=CHUNKS * ROWS):
        rows = [combo[c * ROWS:(c + 1) * ROWS] for c in range(CHUNKS)]
        if any(not any(r[0] for r in ch) for ch in rows):
            continue
        last = [next(r for r in reversed(ch) if r[0]) for ch in rows]
        first = [next(r for r in ch if r[0]) for ch in rows]
        if any(l[1] for l in last):          # gap would refuse
            continue
        states += 1
        if sum(f[2] for f in first) != sum(l[2] for l in last):
            disagree += 1
    return states, disagree


def main() -> int:
    verdict, witness = z3_route()
    states, disagree = enumerate_route()
    print(f"z3 over {CHUNKS} chunk(s) x {ROWS} row(s), counts 0..{MAXCOUNT}")
    print(f"  CAN the 2 selectors disagree on a COMPLETE run? -> {verdict}")
    if witness:
        print(f"  WITNESS: gap_total={witness['gap_total']} "
              f"stitch_total={witness['stitch_total']}")
        for idx, r, unk, n in witness["rows"]:
            print(f"    chunk {idx} row {r}: unknown={unk} count={n}")
    print(f"enumeration over the same domain")
    print(f"  gap-empty states          : {states}")
    print(f"  of which the 2 DISAGREE   : {disagree} = {disagree/states:.6f}")
    agree = (verdict == "sat") == (disagree > 0)
    print(f"  2 routes agree            : {agree}")
    if not agree:
        print("REFUSING: the solver and the enumeration disagree, so neither "
              "is evidence.", file=sys.stderr)
        return 2
    #: ★ THE EXIT CODE REPORTS THE INSTRUMENT, NOT THE FINDING. This read
    #: `return 0 if verdict == "unsat" else 1`, and the model hard-codes the
    #: first-versus-last contrast, so it could NEVER return 0 -- an exit code
    #: that cannot vary carries no information, and
    #: `bench/tests/test_this_batchs_producers_execute_2026-11-30.py` requires
    #: exit 0 from every producer it runs. The sat/unsat verdict is the FINDING
    #: and is reported in the text above; a non-zero exit now means only that
    #: the 2 routes disagreed, which would make both unusable.
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(__file__.rsplit("/", 1)[0]))
    try:
        from _cli_help import answer_help
        answer_help(__doc__, __file__, takes_no_arguments=True)
    except ImportError:
        pass
    raise SystemExit(main())
