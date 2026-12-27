# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3bad037103549475b030bd642f73926d17aec6e7bc614fd68988d09be663dd0e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question C: the list for a person in 3 orders, over every archived run that leaves such a list, each run once.

  as it stands   all undecided rows, then the proven ones whose test nobody saw fall silent, each part gravest first
  together       all rows sorted together, as before 2026-12-27
  in 2 grades    the critical rows (severity >= 0.7, the project's own level) first, undecided before proven, then the others

Counted for each order: the critical undecided and the critical proven rows among the first 10 rows, and the runs in which a
critical row stands below the 10th while a row that is not critical stands among the first 10, and the place of the gravest row.
Then the rows are checked 1 by 1: a row on the list whose reason is untrue, and a finding that is not on the list though no
tool settled it.  Nothing is written into the project."""
import collections
import contextlib
import io
import os
import pathlib
import sys
import types

os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_last_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "experimental_notes/evidence/the_10_repairs_2026-12-26"), str(REPO / "bench"), str(REPO)]
sys.dont_write_bytecode = True
from registers import registers  # noqa: E402

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    import bench.reference_runner_v3 as rr  # noqa: E402

UNSEEN = "its test shows the fault, and no tool has seen that test fall silent"


def sev(row):
    try:
        return float(row["severity"] or 0)
    except (TypeError, ValueError):
        return 0.0


if __name__ == "__main__":
    count, untrue, missing, worst = collections.Counter(), [], [], collections.defaultdict(lambda: (0, 0))
    for f, report, entries in registers():
        rows = rr.findings_for_a_person(types.SimpleNamespace(entries=entries))
        if not rows:
            continue
        count["runs with a list"] += 1
        proven = {r["finding"] for r in rows if r["message"].startswith(UNSEEN)}
        filed = list(entries)
        key = lambda r: (-sev(r), not entries[r["finding"]].get("hil_escalated"), filed.index(r["finding"]))  # noqa: E731
        orders = {"as it stands": rows, "together": sorted(rows, key=key),
                  "in 2 grades": sorted(rows, key=lambda r: (sev(r) < 0.7, r["finding"] in proven, *key(r)))}
        count["rows"] += len(rows)
        count["critical undecided rows"] += sum(sev(r) >= 0.7 and r["finding"] not in proven for r in rows)
        count["critical proven rows"] += sum(sev(r) >= 0.7 and r["finding"] in proven for r in rows)
        for name, order in orders.items():
            first = order[:10]
            count[f"{name}: critical undecided among the first 10"] += sum(sev(r) >= 0.7 and r["finding"] not in proven for r in first)
            count[f"{name}: critical proven among the first 10"] += sum(sev(r) >= 0.7 and r["finding"] in proven for r in first)
            count[f"{name}: runs with a critical row below the 10th and a lesser one among the first 10"] += (
                any(sev(r) >= 0.7 for r in order[10:]) and any(sev(r) < 0.7 for r in first))
            top = max(map(sev, order))
            place = next(n for n, r in enumerate(order, 1) if sev(r) == top)
            count[f"{name}: runs in which the gravest row does not stand first"] += place > 1
            worst[name] = max(worst[name], (place, len(order)))
        # 1 by 1: is each row true, and is anything unsettled left out?
        on = {r["finding"]: r for r in rows}
        for cid, e in entries.items():
            status, verdict = e.get("status"), e.get("falsifier_verdict")
            trial = (e.get("fix_efficacy") or {}).get("outcome")
            control = (e.get("discrimination") or {}).get("outcome")
            if cid in on and on[cid]["message"].startswith(UNSEEN):
                if verdict != "CONFIRMED" or trial == rr._FIX_CURES_OUTCOME or control == rr.DISC_PASSED:
                    untrue.append((f.parent.name[:40], cid, status, verdict, trial, control))
                said = on[cid]["message"].split(": ", 1)[1]
                if said == "no repair of it was tried" and e.get("fix_efficacy"):
                    untrue.append((f.parent.name[:40], cid, "said untried, but a trial is on record", e["fix_efficacy"]))
            if cid not in on and status not in ("MERGED", "DUPLICATE"):
                settled = status in rr.TERMINAL_STATUSES
                if not settled or e.get("hil_escalated"):
                    missing.append((f.parent.name[:40], cid, status, verdict))
                elif verdict == "CONFIRMED" and trial != rr._FIX_CURES_OUTCOME and control != rr.DISC_PASSED:
                    missing.append((f.parent.name[:40], cid, status, verdict, trial, control))
                count[f"not on the list: {status}, own test said {verdict}, trial {trial}, control {control}"] += 1
    for k, v in count.items():
        print(f"{v:6d}  {k}")
    print("the worst place of the gravest row (place, rows of that list):", dict(worst))
    print("rows whose reason is untrue:", len(untrue), untrue[:5])
    print("unsettled findings that are not on the list:", len(missing), missing[:5])
