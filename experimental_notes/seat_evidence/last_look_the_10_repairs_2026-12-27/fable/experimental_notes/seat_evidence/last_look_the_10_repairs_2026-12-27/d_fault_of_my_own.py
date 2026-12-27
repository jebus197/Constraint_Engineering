# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 335a6947988c71187ee299a45a91482258487d2579c86975e673b91175183e0e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question E(a), D: 1 run taken out of the 4th entry of the register, and the guard tests of the register called on that copy.
Printed is what they say.  The register itself is not touched."""
import json
import pathlib
import tempfile

import tests_by_hand

REPO = tests_by_hand.REPO
T = tests_by_hand.load(str(REPO / "bench/tests/test_archived_runs_are_marked_not_edited_2026-10-11.py"))
data = json.loads(T.REGISTER.read_text())
gone = sorted(data["confounds"][-1]["runs"])[40]
del data["confounds"][-1]["runs"][gone]
with tempfile.TemporaryDirectory() as tmp:
    T.REGISTER = pathlib.Path(tmp) / "archived_run_confounds.json"
    T.REGISTER.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    passed, failed, skips = tests_by_hand.run(T)
print(f"with the run {gone} taken out of the entry: {passed} passed, {len(failed)} failed, {skips} skipped")
print("FALSIFIED: no test of the register notices a run that is left out of its 4th entry" if not failed else failed[0])
