#!/usr/bin/env python3
"""How many guards have EVER failed in the recorded history, and what does that
tell us -- and not tell us -- about which ones earn their place?

HIS QUESTION, 2026-12-14: *"in formal standard/conventional software engineering
terms, how in cases like this is 'sane' defined? Are we there, and if not, what
do we need to do to get there?"*

THE 3 CONVENTIONAL CRITERIA, and this measures the one previously called
unmeasurable here:
  1. FEEDBACK LATENCY -- a pre-merge gate returns in seconds to low minutes.
  2. TEST SIZE DISTRIBUTION -- roughly 80 per cent small and fast.
  3. COST PER DEFECT FOUND -- a test earns its place by catching defects.

Criterion 3's proper instrument is a MUTATION SCORE per guard. At a 4.77 h full
suite that is unaffordable on this machine, and the unaffordability is itself
the finding. What IS affordable is the weaker question this answers: has the
guard ever appeared in a recorded failure?

★★★ READ THE LIMIT BEFORE QUOTING THE NUMBER. 'NEVER FAILED' IS NOT 'NEVER
USEFUL', and treating it as such would be the worst kind of pruning. A guard
that never fired may have had nothing to catch -- or may be the REASON there
was nothing to catch, which is a guard working perfectly. The figure is a FLOOR
on how many have ever caught something, over a window of 8 snapshots spanning
23 days of a 9-month project. It is evidence about the INSTRUMENT COVERAGE of
this project's own records, not a licence to delete anything.
"""
from __future__ import annotations
import argparse
import collections
import json
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
RECORD = "resources/suite_record.json"


def snapshots() -> list:
    """Every revision of the suite record that NAMES its failures, oldest first."""
    out = []
    revs = subprocess.run(
        ["git", "-C", str(REPO), "log", "--format=%h", "--follow", "--", RECORD],
        capture_output=True, text=True).stdout.split()
    for h in revs:
        blob = subprocess.run(["git", "-C", str(REPO), "show", f"{h}:{RECORD}"],
                              capture_output=True, text=True)
        if blob.returncode != 0:
            continue
        try:
            d = json.loads(blob.stdout)
        except json.JSONDecodeError:
            continue
        names = [str(x) for x in (d.get("failed_tests") or [])]
        if names:
            out.append({"when": d.get("when") or "",
                        "files": {n.split("::")[0] for n in names}})
    out.sort(key=lambda s: s["when"])
    return out


def living_guards() -> set:
    return {"bench/tests/" + p.name
            for p in (REPO / "bench" / "tests").glob("test_*.py")}


def interval(x: int, n: int) -> dict:
    from statsmodels.stats.proportion import proportion_confint
    import mpmath as mp
    mp.mp.dps = 30
    lo, hi = proportion_confint(x, n, 0.05, "wilson")
    z = mp.mpf("1.959963984540054"); ph = mp.mpf(x) / n; den = 1 + z ** 2 / n
    c = (ph + z ** 2 / (2 * n)) / den
    h = z * mp.sqrt(ph * (1 - ph) / n + z ** 2 / (4 * n ** 2)) / den
    lcp, hcp = proportion_confint(x, n, 0.05, "beta")
    return {"x": x, "n": n, "p": x / n, "wilson": (lo, hi),
            "agree": max(abs(float(c - h) - lo), abs(float(c + h) - hi)),
            "cp": (lcp, hcp)}


def _say(label: str, iv: dict) -> None:
    print(f"  {label}: {iv['x']} of {iv['n']} = {iv['p']:.6f}  "
          f"Wilson [{iv['wilson'][0]:.6f}, {iv['wilson'][1]:.6f}] "
          f"(2 routes agree {iv['agree']:.1e})  "
          f"C-P [{iv['cp'][0]:.6f}, {iv['cp'][1]:.6f}]")


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv[1:])
    snaps = snapshots()
    if len(snaps) < 2:
        print("REFUSED -- fewer than 2 snapshots name their failures, so coverage "
              "cannot be measured. An ABSENCE of evidence, not evidence of none.")
        return 3
    alive = living_guards()
    ever = {f for s in snaps for f in s["files"]} & alive
    hits = collections.Counter(f for s in snaps for f in s["files"] if f in alive)
    if args.json:
        print(json.dumps({"snapshots": len(snaps), "alive": len(alive),
                          "ever_failed": len(ever)}, indent=2))
        return 0
    print("=" * 74)
    print("HAS A GUARD EVER CAUGHT ANYTHING? -- a FLOOR, over a 23-day window")
    print("=" * 74)
    print(f"\n  snapshots naming failures : {len(snaps)}  "
          f"({snaps[0]['when'][:10]} to {snaps[-1]['when'][:10]})")
    print(f"  guard files alive today   : {len(alive)}\n")
    _say("have failed at least once  ", interval(len(ever), len(alive)))
    _say("never appeared in a failure", interval(len(alive) - len(ever), len(alive)))
    print(f"\n  the 8 most frequently failing, with their snapshot counts:")
    for f, c in hits.most_common(8):
        print(f"    {c} of {len(snaps)}  {f}")
    print("\n  ★ 'NEVER FAILED' IS NOT 'NEVER USEFUL'. A guard that never fired may")
    print("    have had nothing to catch, or may be the reason there was nothing to")
    print("    catch. This is a FLOOR over 8 snapshots in 23 days of a 9-month")
    print("    project. The instrument that would actually answer criterion 3 is a")
    print("    mutation score per guard; at 4.77 h per suite that is unaffordable")
    print("    on this machine, and the unaffordability is the finding.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
