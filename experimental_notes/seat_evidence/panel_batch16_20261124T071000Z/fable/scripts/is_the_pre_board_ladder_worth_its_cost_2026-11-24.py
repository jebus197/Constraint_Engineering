# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'panel_batch16_20261124T071000Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a713e4df4f59735c802ac2e24130efc80cb25440cdf1c5a7d720f9cb59168c84
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Is the pre-board ladder worth its cost? The break-even, with the term it was missing.

DESTINATION `scripts/`. 2026-11-24, panel seat, batch-16 review target 3. This
gives the break-even argument a committed producer, which it did not have
(`measured-rate-travels-with-its-script`).

THE NAIVE RULE AND ITS 2 DEFECTS. The in-session argument was: ladder cost
L = 840.27 s against a board B = 2651.53 s gives q* = L/B = 0.316900, and the
gate refuses 44 of 92 = 0.478261 > q*, so the ladder pays.

  1. ★ THE DECIDING PROBABILITY IS NOT THE BOARD'S REFUSAL RATE. Running the
     ladder saves a board only when the LADDER CATCHES the defect that would
     have refused the board. The ladder is selection-based and structurally
     blind to part of the gate (B241's own measurement: the board found 5
     failures where the ladder found 2; a guard red at HEAD sat off the list
     entirely). Per attempt: with the ladder, cost = L + (1 - c*q)*B; without,
     cost = B. The ladder pays iff c*q > L/B, where c = P(ladder catches |
     board would refuse). Setting c = 1 silently is what made the naive rule
     look decided.

  2. THE 44/92 WINDOW IS STALE AND INCONSISTENT WITH B's WINDOW. Against the
     dispatched ledger, 44/92 reproduces only as the FIRST 92 determinate
     rows -- the oldest boards -- while B = 2651.53 is the mean of the LAST
     60. The committed producer prints 58 of 119 = 0.487395 on the full
     window. A decision about future boards must take q and B from the same,
     current window.

WHAT CANCELS AND SO IS NOT A DEFECT. The board running ~1.95x per landed
commit does not change the rule: the fix-retry count is defect-driven and
identical on both arms, so the repeat factor multiplies both sides of the
per-attempt comparison and cancels. The 1-shot-L-versus-repeated-B objection
is a red herring; the catch rate is the real missing term.

WHAT L AND c ARE, HONESTLY. L = 840.27 s is 1 observed ladder pass of 84
guards (B245); n = 1, no interval exists, and the ladder's size varies per
batch. c = 2/5 from B241's single board (2 of 5 failures caught); n = 5, so
its Wilson interval is wide and is carried everywhere below.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import sys


def _repo() -> pathlib.Path:
    for start in (pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve()):
        for c in [start] + list(start.parents):
            if (c / "hooks" / "pre-commit").is_file() and (c / "bench").is_dir():
                return c
    raise SystemExit("cannot locate the repository root by marker")


REPO = _repo()
LEDGER = REPO / ".cdsfl_tmp" / "precommit_durations.jsonl"
INTERRUPTED_UNDER_SECONDS = 120   # same rule as the board-growth producer


def determinate_rows():
    out = []
    if not LEDGER.is_file():
        return out
    for line in LEDGER.read_text().splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
            s = float(r.get("seconds", 0))
            if s < INTERRUPTED_UNDER_SECONDS:
                continue
            w = dt.datetime.fromisoformat(str(r["at"]).replace("Z", "+00:00"))
            out.append((w, s, int(r.get("exit", 0))))
        except Exception:                                   # noqa: BLE001
            continue
    out.sort()
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ladder-seconds", type=float, default=840.27,
                    help="1 observed pass of 84 guards, entry B245; n=1")
    ap.add_argument("--catch", type=int, nargs=2, default=(2, 5),
                    metavar=("CAUGHT", "FAILURES"),
                    help="ladder catches per board failures, entry B241; n=5")
    a = ap.parse_args(argv)

    from statsmodels.stats.proportion import proportion_confint

    rows = determinate_rows()
    if len(rows) < 10:
        print(f"only {len(rows)} determinate ledger rows; nothing to decide")
        return 0
    secs = [s for _, s, _ in rows]
    last = rows[-60:] if len(rows) >= 60 else rows
    #: last-60 window because the per-board slope is 17.396874 s/board
    #: (committed producer), so the all-time mean understates the next board.
    B = sum(s for _, s, _ in last) / len(last)
    refused_rows = [s for _, s, x in last if x != 0]
    B_refused = (sum(refused_rows) / len(refused_rows)) if refused_rows else B
    ref = sum(1 for _, _, x in rows if x != 0)
    q = ref / len(rows)
    qlo, qhi = proportion_confint(ref, len(rows), method="wilson")
    ck, cn = a.catch
    c = ck / cn
    clo, chi = proportion_confint(ck, cn, method="wilson")
    L = a.ladder_seconds
    qstar = L / B

    print("=" * 74)
    print("IS THE PRE-BOARD LADDER WORTH ITS COST?")
    print("=" * 74)
    print(f"  L (ladder, 1 observation, n=1, no interval) : {L:.2f} s")
    print(f"  B (mean of last {len(last)} boards)              : {B:.2f} s")
    print(f"  B over REFUSED boards in that window (the run actually saved)"
          f" : {B_refused:.2f} s")
    print(f"  q (refusals {ref} of {len(rows)}) = {q:.6f}, "
          f"Wilson [{qlo:.6f}, {qhi:.6f}]")
    print(f"  c (ladder catch rate, {ck} of {cn}, B241) = {c:.6f}, "
          f"Wilson [{clo:.6f}, {chi:.6f}]")
    print(f"\n  q* = L/B = {qstar:.6f}")
    print(f"  NAIVE rule (c forced to 1):  q > q*  is  {q:.6f} > {qstar:.6f}"
          f"  -> {'LADDER PAYS' if q > qstar else 'LADDER DOES NOT PAY'}")
    cq = c * q
    print(f"  WELL-POSED rule:  c*q > q*  is  {cq:.6f} > {qstar:.6f}"
          f"  -> {'LADDER PAYS' if cq > qstar else 'LADDER DOES NOT PAY'} on the point estimate")
    lo, hi = clo * qlo, chi * qhi
    print(f"  interval on c*q (product of Wilson bounds, conservative): "
          f"[{lo:.6f}, {hi:.6f}]")
    if lo > qstar:
        print("  VERDICT: the ladder pays, and the interval clears q*.")
    elif hi < qstar:
        print("  VERDICT: the ladder does not pay, and the interval clears q*.")
    else:
        print("  VERDICT: UNDECIDED -- the c*q interval straddles q*. The binding"
              "\n  unknown is c, measured on 1 board (n=5). The next cheap"
              "\n  measurement is c over the next few boards, not more modelling.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
