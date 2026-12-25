# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0d15f6fe1c87e881236644e19ecf4e633264447c5b862bda12bf0f76d4d72e0e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""G, item 22: hooks/chunk_the_board.py:_not_his_word spends his words when a green result is
dated after them, comparing the first 19 characters 'as time does' because 'both stamps are
UTC'. scripts/suite_record.py writes its `when` as LOCAL time with its offset
(datetime.now().astimezone().isoformat()). Driven through the real function, with a stand-in
session record and a stand-in result in a temporary folder (REPO moved there): the green suite
ran at 08:50 UTC, which is 09:50 under British Summer Time, and his words came at 09:30 UTC.
Prints FALSIFIED if his fresh words are refused as already spent.
"""
import importlib.util, json, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
spec = importlib.util.spec_from_file_location("ctb", REPO / "hooks/chunk_the_board.py")
H = importlib.util.module_from_spec(spec); spec.loader.exec_module(H)
T = Path(tempfile.mkdtemp(prefix="cc2_g22_")); (T / "resources").mkdir()
words = "yes, run the full suite now please, all of it"
(T / "transcript.jsonl").write_text(json.dumps({"origin": {"kind": "human"}, "timestamp": "2026-07-01T09:30:00.000Z",
                                                "message": {"content": words}}) + "\n")
(T / "resources/suite_record.json").write_text(json.dumps({"exit_code": 0, "passed": 1, "when": "2026-07-01T09:50:00+01:00"}))
H.REPO = T
cmd = f'# SUITE-AGREED: "{words}"\npython3 scripts/chunked_suite_2026-11-30.py'
why = H._not_his_word("SUITE", cmd, T / "transcript.jsonl")
print("refusal:", why or "(none: his words allow it)")
print("FALSIFIED: a green suite 40 minutes BEFORE his words spent them" if "used them" in why else "NOT FALSIFIED")
