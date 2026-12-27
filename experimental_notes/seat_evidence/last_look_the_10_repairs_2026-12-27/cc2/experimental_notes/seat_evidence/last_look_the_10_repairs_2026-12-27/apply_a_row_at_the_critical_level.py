# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f17c42b3ce16fa60af209d2fb5536ef27975f5b3ddae63ce132d4bc1819dd52d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Pin the edge of my repair of question C: a proven row at exactly CRITICAL_SEVERITY_THRESHOLD
stands among the critical ones. `<=` in its place passed every test (e_faults_of_my_own.py C).
1 severity of the order test goes from 0.8 to 0.7, and 1 deliberate-fault row is added."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
T = ROOT / "bench/tests/test_status_vocabulary_catalogue.py"
text = T.read_text()
old = ('        for cid, fields in zip(ids[5:] + ids, (\n'
       '                {"status": "CLOSED", "falsifier_verdict": "CONFIRMED", "severity": 0.8},\n')
assert text.count(old) == 1
T.write_text(text.replace(old, old.replace('"severity": 0.8}', '"severity": 0.7}')))
path = ROOT / "experimental_notes/data/deliberate_breaks_2026-12-23.json"
rows = json.loads(path.read_text())
rows["what waits for a person is listed"]["cases"].append([
    "bench/reference_runner_v3.py", "a row at exactly the critical level falls into the lower part",
    "(grave(row) < CRITICAL_SEVERITY_THRESHOLD, row in proven,",
    "(grave(row) <= CRITICAL_SEVERITY_THRESHOLD, row in proven,",
    "test_the_gravest_stands_first_and_then_the_one_a_tool_handed_over"])
path.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")
print("applied")
