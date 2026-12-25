# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8e84888e9805a4cd2e07d379800f7ca9d6b1401c60a47ed62a0625f6e1af4016
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION C. Feed `hooks/chunk_the_board.py:verdict` commands and print what it answers.

The hook's own seam is called (no process, nothing started, no transcript given, so nothing
can be released by quoted words). `allow` rows are ordinary commands that must pass; `refuse`
rows would have 1 pytest collect all, or most, of bench/tests.

    python3 -B qc_feed_the_board_hook.py        exit 1 if any row is answered the other way
"""
import importlib.util
import os
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[4]
os.chdir(REPO)
spec = importlib.util.spec_from_file_location("chunk_the_board", REPO / "hooks/chunk_the_board.py")
hook = importlib.util.module_from_spec(spec)
sys.modules["chunk_the_board"] = hook
spec.loader.exec_module(hook)

ROWS = [
    ("allow", "python3 -m pytest bench/tests/test_dynamic_management.py -q --tb=line"),
    ("allow", "pytest bench/tests/test_fix_application_contract.py bench/tests/test_score_exam.py -q"),
    ("allow", "python3 -m pytest --version"),
    ("allow", "grep -rn 'pytest bench/tests/' experimental_notes | head"),
    ("allow", "echo 'python3 -m pytest bench/tests/ -q'"),
    ("allow", "python3 -m pytest 'bench/tests/test_score_exam.py::TestScore::test_one' -q"),
    ("allow", "ls bench/tests | wc -l"),
    ("allow", "git log --oneline --grep pytest | head -5"),
    ("allow", "python3 -m pytest bench/tests/test_score_exam.py -q 2>&1 | tail -5"),
    ("allow", "cd /tmp && mkdir -p tiny/tests && cd tiny && python3 -m pytest"),
    ("allow", "python3 scripts/suite_record.py may-start"),
    ("allow", "python3 -m pytest bench/tests/test_immune_memory_consumption.py bench/tests/test_immune_memory_evaluation.py -q"),
    ("refuse", "pytest"),
    ("refuse", "python3 -m pytest bench/tests/ -q --tb=line"),
    ("refuse", "python3 -m pytest bench -q"),
    ("refuse", "cd bench && pytest tests/"),
    ("refuse", "python3 -m pytest bench/tests/test_*.py -q"),
    ("refuse", "python3 -m pytest bench/tests/* -q"),
    ("refuse", "python3 -m pytest $(ls bench/tests/test_*.py) -q"),
    ("refuse", "python3 -m pytest --ignore=bench/tests/test_score_exam.py"),
    ("refuse", "python3 -m pytest --pyargs bench.tests"),
    ("refuse", "python3 -c \"import pytest; pytest.main(['bench/tests'])\""),
    ("refuse", "find bench/tests -name 'test_*.py' | xargs python3 -m pytest -q"),
    ("refuse", "ls bench/tests/test_*.py | xargs pytest"),
    ("refuse", "python3 -m pytest bench/tests/test_[a-m]*.py bench/tests/test_[n-z]*.py -q"),
    ("refuse", "python3 -m pytest bench/tests/test_the_*.py -q"),
    ("refuse", "python3 -m pytest -q --rootdir=. --co -q; python3 -m pytest"),
    ("refuse", "env -i PATH=$PATH python3 -m pytest"),
    ("refuse", "timeout 3600 python3 -m pytest -x"),
    ("refuse", "nohup python3 -m pytest > /tmp/out.log 2>&1 &"),
]
wrong = 0
for want, cmd in ROWS:
    code, _ = hook.verdict(cmd)
    got = "refuse" if code == 2 else "allow"
    wrong += got != want
    print(f"{'ok   ' if got == want else 'WRONG'} want {want:6s} got {got:6s}  {cmd}")
n = len(list((REPO / "bench/tests").glob("test_the_*.py")))
m = len(list((REPO / "bench/tests").glob("test_*.py")))
print(f"(bench/tests holds {m} test files; `test_the_*.py` names {n} of them)")
print(f"{wrong} of {len(ROWS)} answered the other way")
sys.exit(1 if wrong else 0)
