"""What the archive shows of 7 things that both reviewers of the blind round, or the tracing after it, put in question. Each run counts once.

1. A repair was tried with the test its finding had at that moment, and never again after that test had been replaced.
2. What the closed findings stand on: their own test, a repair that was seen to cure, the checks on a repair alone, or no repair at all.
3. The place of the gravest finding in the list for a person, had it been written in the order of filing (without the rows that the joint round added).
4. Findings with a proven test that were told to attach one, because their repair could not be scored.
5. Why the gate on repairs refused a repair.
6. Why a repair of a program was left without a score. Until 2026-12-26 its author read "no baseline, no test command" whatever the cause was.
7. What the control on a corrected copy had said of a test that was replaced afterwards. The registry text went on printing it.
Run from the project folder; some seconds."""
import collections
import contextlib
import io
import os
import pathlib
import re
import sys
import tempfile
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from registers import ROOT, registers  # noqa: E402

sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
sys.dont_write_bytecode = True
os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.gettempdir()
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    from bench.reference_runner_v3 import _disc_sha, findings_for_a_person

trial, closed, months, places, asked, refused, unscored, control = (collections.Counter() for _ in range(8))
lists = []
for path, _, entries in registers():
    day = re.search(r"20\d{6}", path.parent.name)
    for cid, e in entries.items():
        test, outcome = e.get("falsifier_verdict"), (e.get("fix_efficacy") or {}).get("outcome")
        if test == "CONFIRMED" and e.get("proposed_fix") and e.get("falsifier_code") and outcome:
            trial["proven at the end, with a repair and an answer of its trial"] += 1
            if outcome == "INDETERMINATE_NO_BASELINE":
                routes = e.get("routing_history") or []
                trial["the answer is still: its test does not show the fault"] += 1
                trial["of these, sent back for a new test at least once"] += bool(routes)
                trial["of these, the last new test CONFIRMED"] += bool(routes) and "CONFIRMED" in [
                    str(routes[-1].get(k)) for k in ("verdict", "outcome", "result")]
        said = e.get("discrimination") or {}
        if said.get("outcome"):
            own = said.get("falsifier_sha") == _disc_sha((e.get("falsifier_code") or "").strip())
            control["on the test the finding has" if own else f"on a test that is gone, {said['outcome']}, the finding {e.get('status')}"] += 1
        if e.get("status") == "CLOSED":
            closed["closed"] += 1
            closed["its own test shows the fault"] += test == "CONFIRMED"
            closed["its repair was seen to cure it"] += outcome == "FIX_CURES_ITS_OWN_FALSIFIER"
            closed["no repair at all"] += not (e.get("proposed_fix") or "").strip()
            if test != "CONFIRMED" and e.get("bugzilla_verified"):
                closed["on the checks of its repair alone"] += 1
                months[day.group(0)[:6] if day else "?"] += 1
        sk = e.get("sk_result") or {}
        if test == "CONFIRMED" and sk.get("tristate") == "NO_SCORE" and "_untried" not in (sk.get("gate_details") or {}):
            asked["told to attach a test, with a proven one"] += 1
        if sk.get("tristate") == "ESCALATE":
            gates = sk.get("gate_details") or {}
            unscored[gates.get("error") or (gates.get("e1_efficacy") or {}).get("detail") or "no check gave an answer"] += 1
        if sk.get("tristate") == "REJECTED":
            gates = sk.get("gate_details") or {}
            failed = [k for k, v in gates.items() if v == 0 or (isinstance(v, dict) and v.get("score") == 0)]
            refused["a check failed" if failed else gates.get("error") or "new defects in a text's listings" if (
                gates.get("error") or gates.get("_prose_one_sided")) else "its threshold"] += 1
    now = [row for row in findings_for_a_person(types.SimpleNamespace(entries=entries))
           if not row["message"].startswith("its test shows the fault, and no tool has seen")]
    if now:
        filed = sorted(now, key=lambda row: list(entries).index(row["finding"]))
        grave = [float(row["severity"] or 0) for row in filed]
        places[grave.index(max(grave)) == 0] += 1
        lists.append((grave.index(max(grave)) + 1, len(grave)))
print("1.", dict(trial))
print("2.", dict(closed), "| on the checks alone, by month:", dict(sorted(months.items())))
print(f"3. {sum(places.values())} runs with a list; in the order of filing the gravest stands first in {places[True]};", "at worst (place, rows):", max(lists))
print("4.", dict(asked))
print("5.", sum(refused.values()), "refused:", dict(refused))
print("6.", sum(unscored.values()), "without a score:", dict(unscored))
print("7.", sum(control.values()), "verdicts of the control:", dict(control))
