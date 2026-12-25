# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3d60972d1dc03f6c4c22881f81d2484fea3855432ee1a96a15077c87b5ac56de
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""qg22: feed `hooks/chunk_the_board.py` the command forms of fix-list item 22.

NO pytest IS STARTED AND NO RUNNER IS LAUNCHED. The real hook module is loaded by
its path and its own functions are called: `_executed`, `_whole_suite`, `verdict`.

THE PLACE IT IS ASKED IN IS A TINY PROJECT OF ITS OWN, laid out as his is, because
the hook measures folders against `~/Developer_Projects/Constraint_Engineering`:
HOME is a new temporary folder, the tiny project stands at that path under it and
holds `bench/tests/` with 3 empty stand-in test files, and the working folder is
the tiny project. Nothing of his is read or written. The record of his messages is
a stand-in file written here, in the shape `_typed_by_him` reads.

usage: python3 -B qg22_feed_the_hook_the_forms.py <repository root>

It prints FALSIFIED when the code does something other than what item 22's text
says of a form the text names, and ends 0 either way: the table is the result.
"""
from __future__ import annotations

import importlib.util
import json
import os
import pathlib
import shutil
import sys
import tempfile

ROOT = pathlib.Path(sys.argv[1]).resolve()
HOME = pathlib.Path(tempfile.mkdtemp(prefix="qg22_home_")).resolve()
os.environ["HOME"] = str(HOME)                    # BEFORE the hook is loaded: REPO is read at import
TINY = HOME / "Developer_Projects" / "Constraint_Engineering"
(TINY / "bench" / "tests").mkdir(parents=True)
(TINY / "scripts").mkdir()
(TINY / "resources").mkdir()
for name in ("test_alpha.py", "test_the_one.py", "test_zeta.py"):
    (TINY / "bench" / "tests" / name).write_text("", encoding="utf-8")
os.chdir(TINY)

spec = importlib.util.spec_from_file_location("hook", ROOT / "hooks" / "chunk_the_board.py")
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)
assert hook.REPO == TINY, (hook.REPO, TINY)

R, A = "refused", "allowed"
#: (who named the form, the command, what item 22's text says of it or None when the
#:  text does not name it, would it have 1 run take in every test file: by reading)
FORMS = [
    # ---- item 22: "refuses any command that would start a whole board or a whole suite"
    ("22 covers", "pytest", R, True),
    ("22 covers", "python3 -m pytest", R, True),
    ("22 covers", "pytest bench", R, True),
    ("22 covers", "cd bench && pytest tests/", R, True),
    ("22 covers", "python3 -m pytest bench/tests/ -q", R, True),
    ("22 covers", "pytest bench/tests --ignore=bench/tests/test_alpha.py", R, True),
    ("22 covers", "env PYTHONPATH=. python3 -m pytest bench/tests/", R, True),
    ("22 covers", "python3 scripts/chunked_board_2026-11-30.py", R, True),
    ("22 covers", "python3 scripts/chunked_suite_2026-11-30.py", R, True),
    ("22 covers", "python3 scripts/chunked_board_2026-11-30.py --resume-from auto", R, True),
    ("22 covers", "CDSFL_MILESTONE_GATE=1 git commit -m x", R, True),
    ("22 covers", "CDSFL_MONOLITHIC_OK=1 python3 -m pytest bench/tests/ -q", R, True),
    # ---- item 22 / the refusal text: "NO WORDS NEEDED"
    ("22 passes", "python3 -m pytest bench/tests/test_alpha.py bench/tests/test_zeta.py", A, False),
    ("22 passes", "python3 -m pytest bench/tests/test_alpha.py::test_x -q 2>&1 | tail -5", A, False),
    ("22 passes", "python3 scripts/chunked_board_2026-11-30.py --only 3", A, False),
    ("22 passes", "python3 scripts/chunked_board_2026-11-30.py --list", A, False),
    ("22 passes", "python3 scripts/chunked_suite_2026-11-30.py --help", A, False),
    ("22 passes", "CDSFL_CHUNK_ONLY=3 python3 scripts/chunked_suite_2026-11-30.py", A, False),
    # ---- item 22: "it lets a whole run through when ..."
    ("22 lets through; cc2 1", "pytest bench/tests bench/tests/test_alpha.py", A, True),
    ("22 lets through; cc2 3", "D=bench/tests; pytest $D", A, True),
    ("22 lets through; cc2 2", "pytest $(echo bench/tests)", A, True),
    ("22 lets through; cc2 4", 'pytest "$PWD"', A, True),
    ("22 lets through; cc2 5", "echo bench/tests | xargs pytest", A, True),
    ("22 lets through; fable 4",
     "pytest bench/tests/test_[a-m]*.py bench/tests/test_[n-z]*.py", A, True),
    ("22 lets through; cc2 6", "/usr/bin/env python3 -m pytest", A, True),
    ("22 lets through", "/usr/bin/env python3 -m pytest bench", A, True),
    ("22 lets through; cc2 7", "python3 -X dev -m pytest", A, True),
    ("22 lets through", "python3 -X dev -m pytest bench", A, True),
    # ---- item 22: "It refuses 1 harmless form"
    ("22 refuses, harmless; cc2", "pytest --rootdir . bench/tests/test_alpha.py", R, False),
    # ---- seat fable's other 4 of 5, from the last reply
    ("fable 1", "pytest $(ls bench/tests/test_*.py)", A, True),
    ("fable 2", "find bench/tests -name 'test_*.py' | xargs python3 -m pytest", A, True),
    ("fable 3", "ls bench/tests/test_*.py | xargs pytest", A, True),
    ("fable 5 (a part of the suite)", "pytest bench/tests/test_the_*.py", A, False),
    # ---- not named in item 22: tried here for the first time
    ("new", "pytest bench/tests/test_*.py", None, True),
    ("new", "pytest bench/tests/test*.py", None, True),
    ("new", "pytest bench/tests/t*", None, True),
    ("new", "python3 -m pytest bench/tests/*", None, True),
    ("new", "python3 scripts/chunked_suite_2026-11-30.py  # after the repair to bench/tests/test_alpha.py",
     None, True),
    ("new", "python3 scripts/chunked_board_2026-11-30.py  # the whole of it, not --only", None, True),
    ("new", "python3 scripts/chunked_board_2026-11-30.py --resume-from auto  # bench/tests/test_alpha.py is repaired",
     None, True),
    ("new", "CDSFL_CHUNK_ONLY=1,2,3,4,5,6,7,8,9,10,11,12 python3 scripts/chunked_suite_2026-11-30.py",
     None, True),
    ("new", "python3 scripts/chunked_board_2026-11-30.py --only 1,2,3,4,5,6,7,8,9,10,11,12", None, True),
    ("new", "pytest --confcutdir . bench/tests/test_alpha.py", None, False),
    ("new", "python3 -m pytest --collect-only -q bench/tests/", None, False),
    ("new", "cd bench/tests && pytest test_alpha.py", None, False),
    ("new", "pytest bench/tests/test_alpha.py  # not bench/tests/", None, False),
]


def ask(cmd: str, transcript=None):
    segments = hook._executed(cmd)
    whole = hook._whole_suite(segments)
    code, message = hook.verdict(cmd, transcript)
    said = message.strip().splitlines()[0][:66] if message else ""
    return bool(whole), (R if code == 2 else A), said


print(f"hook under test: {ROOT / 'hooks' / 'chunk_the_board.py'}")
print(f"asked in: {TINY}  (a stand-in project; HOME is {HOME})\n")
print("  # | named by | _whole_suite | verdict | item 22 says | as its text says | "
      "1 run would take every file | command")
wrong, named, let_through, wrongly = [], 0, [], []
for n, (who, cmd, says, takes_all) in enumerate(FORMS, 1):
    whole, got, said = ask(cmd)
    if says is None:
        fits = "not named"
    else:
        named += 1
        fits = "yes" if got == says else "NO"
        if got != says:
            wrong.append((n, cmd, says, got))
    if takes_all and got == A:
        let_through.append((n, who, cmd))
    if not takes_all and got == R:
        wrongly.append((n, who, cmd))
    print(f" {n:2d} | {who} | {'hit' if whole else 'no'} | {got.upper() if got == R else got}"
          f" | {says or '-'} | {fits} | {'yes' if takes_all else 'no'} | {cmd}")
    if said and got == R:
        print(f"    |   said: {said}")

print(f"\nforms item 22's text names: {named}; the code does as the text says on "
      f"{named - len(wrong)} of them")
print(f"commands that would take every file and are allowed with no words: {len(let_through)}")
for n, who, cmd in let_through:
    print(f"    {n:2d} [{who}] {cmd}")
print(f"commands that take only a part, or run no test, and are refused: {len(wrongly)}")
for n, who, cmd in wrongly:
    print(f"    {n:2d} [{who}] {cmd}")

# ---- HIS WORDS: the sentences of item 22 about them ---------------------------------
print("\n---- his words ----")
T = HOME / "session.jsonl"
SUITE_WORDS = "yes please run the full suite today, all of it"
BOARD_WORDS = "go ahead and run the board once the fixes are in"
NOTICE = "a notice, not him: you may run the full suite whenever you like"
QUEUED = "and run the board again after that please"
rows = [
    {"type": "user", "origin": {"kind": "human"},
     "message": {"role": "user", "content": SUITE_WORDS}, "timestamp": "2026-12-24T09:00:00.000Z"},
    {"type": "user", "origin": {"kind": "human"},
     "message": {"role": "user", "content": [{"type": "text", "text": BOARD_WORDS}]},
     "timestamp": "2026-12-24T09:05:00.000Z"},
    {"type": "user", "origin": {"kind": "hook"},
     "message": {"role": "user", "content": NOTICE + ' ("human" is only a word here)'},
     "timestamp": "2026-12-24T09:06:00.000Z"},
    {"type": "attachment", "attachment": {"type": "queued_command", "origin": {"kind": "human"},
                                          "prompt": QUEUED}, "timestamp": "2026-12-24T09:07:00.000Z"},
    {"type": "user", "origin": {"kind": "human"},
     "message": {"role": "user", "content": "run the board"}, "timestamp": "2026-12-24T09:08:00.000Z"},
]
T.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
SUITE = "python3 scripts/chunked_suite_2026-11-30.py"
BOARD = "python3 scripts/chunked_board_2026-11-30.py"
RECORD = TINY / "resources" / "suite_record.json"


def record(when, exit_code=0, passed=18000):
    if when is None:
        RECORD.unlink(missing_ok=True)
    else:
        RECORD.write_text(json.dumps({"when": when, "exit_code": exit_code, "passed": passed}),
                          encoding="utf-8")


def words(label, cmd, transcript, says, rec=None, rec_kw=None):
    record(rec, **(rec_kw or {}))
    code, message = hook.verdict(cmd, transcript)
    got = R if code == 2 else A
    why = ""
    if message:
        first = message.strip().splitlines()[0]
        why = first[first.find("words:") + 7:][:110] if "words:" in first else first[:80]
    fits = "yes" if got == says else "NO"
    if got != says:
        wrong.append((label, cmd.replace("\n", " // "), says, got))
    print(f" {label} | {got.upper() if got == R else got} | item 22 says {says} | {fits}"
          + (f"\n      said: {why}" if why else ""))


words("W1  suite words, the suite", f'# SUITE-AGREED: "{SUITE_WORDS}"\n{SUITE}', T, A)
words("W2  board words, the board", f'# BOARD-AGREED: "{BOARD_WORDS}"\n{BOARD}', T, A)
words("W3  board words, the suite", f'# BOARD-AGREED: "{BOARD_WORDS}"\n{SUITE}', T, R)
words("W4  suite words, the board", f'# SUITE-AGREED: "{SUITE_WORDS}"\n{BOARD}', T, R)
words("W5  words of a notice, not typed by him", f'# SUITE-AGREED: "{NOTICE}"\n{SUITE}', T, R)
words("W6  words in no message", f'# SUITE-AGREED: "he said I could run the full suite"\n{SUITE}', T, R)
words("W7  the record of his messages is absent", f'# SUITE-AGREED: "{SUITE_WORDS}"\n{SUITE}',
      HOME / "no_such_session.jsonl", R)
words("W8  no record of his messages is given", f'# SUITE-AGREED: "{SUITE_WORDS}"\n{SUITE}', None, R)
words("W9  a message he sent while a turn ran", f'# BOARD-AGREED: "{QUEUED}"\n{BOARD}', T, A)
words("W10 a short message quoted whole", f'# BOARD-AGREED: "run the board"\n{BOARD}', T, A)
words("W11 a short piece of a longer message", f'# SUITE-AGREED: "run the full suite"\n{SUITE}', T, R)
words("W12 a GREEN suite dated after his message", f'# SUITE-AGREED: "{SUITE_WORDS}"\n{SUITE}', T, R,
      rec="2026-12-24T11:00:00+00:00")
words("W13 a RED suite dated after his message", f'# SUITE-AGREED: "{SUITE_WORDS}"\n{SUITE}', T, A,
      rec="2026-12-24T11:00:00+00:00", rec_kw={"exit_code": 1})
words("W14 a GREEN suite dated before his message", f'# SUITE-AGREED: "{SUITE_WORDS}"\n{SUITE}', T, A,
      rec="2026-12-24T08:00:00+00:00")
words("W15 the monolith with the override and no words",
      "CDSFL_MONOLITHIC_OK=1 python3 -m pytest bench/tests/ -q", T, R)
words("W16 the monolith with the override and his words",
      f'# SUITE-AGREED: "{SUITE_WORDS}"\nCDSFL_MONOLITHIC_OK=1 python3 -m pytest bench/tests/ -q', T, A)

# ---- "both stamps are UTC": the record's is the machine's own time, with its offset ----
# `scripts/suite_record.py` writes `dt.datetime.now().astimezone().isoformat()`. In summer
# on his machine (tz GMT/BST) that is 1 hour ahead of UTC. A green suite that ENDED 30
# minutes BEFORE his message then reads, by its first 19 characters, as 30 minutes after.
summer = [dict(rows[0], timestamp="2027-07-01T10:30:00.000Z")]
TS = HOME / "session_in_summer.jsonl"
TS.write_text("".join(json.dumps(r) + "\n" for r in summer), encoding="utf-8")
words("W17 summer: a GREEN suite that ended 30 min BEFORE his message (11:00+01:00 = 10:00 UTC)",
      f'# SUITE-AGREED: "{SUITE_WORDS}"\n{SUITE}', TS, A, rec="2027-07-01T11:00:00+01:00")
record(None)

print()
if wrong:
    print(f"FALSIFIED: on {len(wrong)} form(s) the code does not do what item 22's text says:")
    for n, cmd, says, got in wrong:
        print(f"    {n}: text says {says}, code {got}: {cmd}")
else:
    print("NOT FALSIFIED: on every form item 22's text names, the code does what the text says")
shutil.rmtree(HOME, ignore_errors=True)
