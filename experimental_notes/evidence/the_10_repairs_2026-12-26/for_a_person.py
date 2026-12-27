"""What each archived run left for a person, and what its report said of it (repair 4).

The log of the orchestrator run said of 7 findings that they were flagged for a human, and the list for that person in the report was empty. Here the
function that fills the list now, `findings_for_a_person`, reads the register at the end of every archived run.

Since the joint round of 2026-12-26 it also names each proven finding whose test no tool has seen fall silent on a repaired file. These rows are counted by
themselves, and only in runs that tried repairs at all. For an archived run their number is an upper bound: its trials often had only the first of several
pieces of a repair, and did not see a file that a test opens by its short name.

And 3 orders of the list are compared, by who stands among the first 10 rows: all sorted together by severity (until 2026-12-27), every undecided row
before the proven ones (for some hours of that day), and the present one: the critical rows before the others, and in each grade the undecided first.
With the path of a report, that report alone is read, each row printed. Run from the project folder; some seconds."""
import collections
import contextlib
import io
import json
import os
import pathlib
import sys
import tempfile
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from registers import ROOT, registers  # noqa: E402

sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
sys.dont_write_bytecode = True
os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.gettempdir()
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    from bench.reference_runner_v3 import CRITICAL_SEVERITY_THRESHOLD as CRITICAL, findings_for_a_person

UNSEEN = "its test shows the fault, and no tool has seen that test fall silent"


def listed(entries):
    """The rows as they were before the joint round, and the ones it added."""
    rows = findings_for_a_person(types.SimpleNamespace(entries=entries))
    return [[x for x in rows if x["message"].startswith(UNSEEN) is new] for new in (False, True)]


if len(sys.argv) > 1:
    for kind, rows in zip(("marked or never settled", "proven, its test never seen to fall silent"),
                          listed(json.loads(pathlib.Path(sys.argv[1]).read_text())["registry"]["entries"])):
        print(f"{kind}: {len(rows)}", *(f"\n   {x['finding']} {x['severity']} {x['status']}: {x['message'][:150]}" for x in rows))
    sys.exit()

def grave(row):
    return float(row["severity"] or 0)


count, why, orders = collections.Counter(), collections.Counter(), collections.Counter()
for f, report, entries in registers():
    now, unseen = listed(entries)
    count["runs"] += 1
    count["findings"] += len(entries)
    count["left for a person"] += len(now)
    count["runs that left some"] += bool(now)
    count["of these runs, with an empty list in the report"] += bool(now) and not report.get("hil_flags")
    present, filed = findings_for_a_person(types.SimpleNamespace(entries=entries)), list(entries)
    together = sorted(present, key=lambda x: (-grave(x), not entries[x["finding"]].get("hil_escalated"), filed.index(x["finding"])))
    for kind, rows in (("undecided", now), ("proven", unseen)):
        for order, there in (("all sorted together", together), ("every undecided row first", now + unseen)):
            pushed = [x for x in rows if grave(x) >= CRITICAL and present.index(x) < 10 <= there.index(x)]
            orders[f"critical {kind} rows among the first 10 now, below them with {order}"] += len(pushed)
            orders[f"critical {kind} rows among the first 10 now, below them with {order}: runs"] += bool(pushed)
    for order, there in (("all sorted together", together), ("every undecided row first", now + unseen), ("the present order", present)):
        orders[f"critical rows behind a row that is not critical, {order}"] += sum(
            grave(x) >= CRITICAL and any(grave(y) < CRITICAL for y in there[:n]) for n, x in enumerate(there))
    orders["rows"] += len(present)
    if any(e.get("fix_efficacy") for e in entries.values()):
        count["runs that tried repairs"] += 1
        count["of their findings, proven and with no tool that saw the test fall silent"] += len(unseen)
    why.update(" ".join(x["message"].split())[:60] for x in now)
    if f.parent.name.startswith("orchestrator_sim_20261225"):
        print("the orchestrator run:", [x["finding"] for x in now], "| list in its report:", report.get("hil_flags"))
print(dict(count))
print("the orders of the list:", *(f"\n   {n:4d}  {w}" for w, n in orders.items()))
print("the commonest reasons:", *(f"\n   {n:4d}  {w}" for w, n in why.most_common(6)))
