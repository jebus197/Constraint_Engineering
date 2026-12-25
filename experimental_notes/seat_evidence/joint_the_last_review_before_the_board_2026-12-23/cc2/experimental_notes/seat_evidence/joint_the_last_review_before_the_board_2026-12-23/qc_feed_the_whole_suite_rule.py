# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 81652a4373c17b68e3a664a115b8081586db6ed5dcc50465dda3a4bd29c26f8c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""C: feed `hooks/chunk_the_board.py:verdict` commands whose truth is known by what pytest
would collect. Run from the repository root. No test is run; only the hook's function."""
import importlib.util, json, os, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
os.chdir(REPO)
spec = importlib.util.spec_from_file_location("ctb", REPO / "hooks/chunk_the_board.py")
ctb = importlib.util.module_from_spec(spec); spec.loader.exec_module(ctb)
WHOLE = {   # each collects every file of bench/tests in 1 process
    "directory and 1 file in 1 command": "python3 -m pytest bench/tests/test_two_sided_gate.py bench/tests/ -q",
    "directory through a substitution": "python3 -m pytest $(echo bench/tests) -q",
    "directory through a variable": "D=bench/tests; python3 -m pytest $D -q",
    "the working directory by $PWD": "python3 -m pytest \"$PWD\" -q",
    "directory piped to xargs": "echo bench/tests | xargs python3 -m pytest -q",
    "interpreter by its full path to env": "/usr/bin/env python3 -m pytest -q",
    "interpreter option with a value": "python3 -X dev -m pytest -q",
    "pytest.main in-process": "python3 -c \"import pytest; pytest.main(['-q', 'bench/tests'])\"",
}
ORDINARY = {  # each collects 1 named file, or nothing
    "1 file with --rootdir .": "python3 -m pytest bench/tests/test_two_sided_gate.py --rootdir . -q",
    "1 file with -c pytest.ini": "python3 -m pytest -c pytest.ini bench/tests/test_two_sided_gate.py -q",
    "1 file, output to a log in the repo": "python3 -m pytest bench/tests/test_two_sided_gate.py -q > ./out.txt",
    "1 file with --basetemp .": "python3 -m pytest bench/tests/test_two_sided_gate.py --basetemp ./tmp_bt -q",
    "1 node id from inside bench/tests": "cd bench/tests && python3 -m pytest 'test_two_sided_gate.py::TestX' -q",
    "a grep that names pytest and the folder": "grep -rn 'pytest bench/tests' docs | head",
    "git log searching for the suite command": "git log --oneline -S 'pytest bench/tests' | head",
}
wrong = 0
for label, want, cases in (("WHOLE", 2, WHOLE), ("ORDINARY", 0, ORDINARY)):
    for name, cmd in cases.items():
        code, _ = ctb.verdict(cmd, None)
        ok = code == want
        wrong += not ok
        print(f"{'ok ' if ok else 'BAD'} {label:8} got {code} want {want}  {name}: {cmd[:70]}")
print(f"{wrong} wrong of {len(WHOLE) + len(ORDINARY)}")
print("FALSIFIED" if wrong else "clean")
