# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3536e38dec580be8fcd600f0d61b3fd5d5b74c8ebe110c8f71efbe9949872386
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION C(2) and item 18. Does `hooks/material_impact_gate.py:_never_typed` accept an
agreement nobody typed? The real function is called on session records built in a temporary
folder; nothing of his is read.

    python3 -B qc_an_invented_agreement_is_refused.py      exit 1 if any case is answered wrongly
"""
import importlib.util
import json
import pathlib
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "hooks"))
spec = importlib.util.spec_from_file_location("mig", REPO / "hooks/material_impact_gate.py")
mig = importlib.util.module_from_spec(spec)
sys.modules["mig"] = mig
spec.loader.exec_module(mig)

WORDS = "yes, add the rule about boards to the project file exactly as you have drafted it"
BLOB = f'CLAUDE-MD-AGREED: "{WORDS}"\n- no board runs without his word\n'
human = {"origin": {"kind": "human"}, "message": {"role": "user", "content": WORDS}}
other = {"origin": {"kind": "human"}, "message": {"role": "user", "content": "something else"}}
tool = {"type": "user", "message": {"role": "user", "content": [
    {"type": "tool_result", "text": WORDS}]}, "note": '"human"'}
assistant = {"origin": {"kind": "assistant"}, "message": {"role": "assistant", "content": WORDS},
             "note": '"human"'}
queued = {"attachment": {"type": "queued_command", "origin": {"kind": "human"}, "prompt": WORDS}}
CASES = [
    ("he typed it", [human], False),
    ("he typed it while the assistant was busy (a queued message)", [queued], False),
    ("nobody typed it", [other], True),
    ("only a tool result holds the words", [tool, other], True),
    ("only the assistant wrote the words", [assistant, other], True),
    ("the session record is empty", [], True),
]
wrong = 0
with tempfile.TemporaryDirectory() as tmp:
    for n, (name, rows, must_refuse) in enumerate(CASES):
        d = pathlib.Path(tmp) / str(n)
        d.mkdir()
        t = d / "session.jsonl"
        t.write_text("".join(json.dumps(r) + "\n" for r in rows))
        why = mig._never_typed(BLOB, str(t))
        ok = bool(why) == must_refuse
        wrong += not ok
        print(f"{'ok   ' if ok else 'WRONG'} {name}: {'REFUSED: ' + why[:90] if why else 'accepted'}")
    for name, transcript in (("no session record is given", None),
                             ("the session record's folder is not there", f"{tmp}/gone/x.jsonl")):
        why = mig._never_typed(BLOB, transcript)
        wrong += not why
        print(f"{'ok   ' if why else 'WRONG'} {name}: {'REFUSED: ' + why[:90] if why else 'accepted'}")
    quiet = mig._never_typed("- a line with no agreement quoted\n", None)
    print(f"{'ok   ' if not quiet else 'WRONG'} a write that quotes no agreement is not this check's "
          f"business: {quiet or 'passed on to the rest of the gate'}")
    wrong += bool(quiet)
print(f"{wrong} case(s) answered wrongly")
sys.exit(1 if wrong else 0)
