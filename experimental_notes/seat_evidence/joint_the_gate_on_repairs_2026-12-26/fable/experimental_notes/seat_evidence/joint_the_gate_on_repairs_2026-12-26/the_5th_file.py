# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e9fb030b242ca7835be4e7c94fa747955bf3aad4f167391927c912b14760cad8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION D. The note says that 4 test files stay red on `main` until the next batch.
The project's own ticket pf:697ee0104e0d names a 5th that is green today and "turns red
as soon as the last 2 open entries that the task list still names as on the way to B20
are closed". Which 2, and is it so?  The REAL test function is called, once on the task
list as it is and once on a temporary copy in which those entries are closed (the
`task_list` seam of bench/on_path.survey is used; the project's list is not changed).

usage: python3 -B the_5th_file.py <tree>
"""
import importlib.util, pathlib, re, shutil, sys, tempfile
TREE = pathlib.Path(sys.argv[1]).resolve()
sys.dont_write_bytecode = True
sys.path.insert(0, str(TREE))
import pytest  # noqa: F401  (the test module imports it; no session is started)
spec = importlib.util.spec_from_file_location("onpath_test", TREE / "bench/tests/test_the_on_path_partition_binds_2026-11-29.py")
T = importlib.util.module_from_spec(spec); sys.modules["onpath_test"] = T; spec.loader.exec_module(T)
on_path = T.on_path
cls = next(c for c in vars(T).values() if isinstance(c, type) and hasattr(c, "test_the_surfaces_really_do_disagree_right_now"))

def call():
    try:
        cls().test_the_surfaces_really_do_disagree_right_now()
        return "GREEN"
    except AssertionError as e:
        return "RED: " + str(e)[:70]

s = on_path.survey()
print("entries the task list names as on the way to B20:", s.from_task_list, "| from tickets:", s.from_tickets)
today = call()
print("the test today:", today)
src = TREE / "experimental_notes/CDSFL_MASTER_TASK_LIST.md"
text = src.read_text(encoding="utf-8")
tmp = pathlib.Path(tempfile.mkdtemp(prefix="fable_joint_5th_"))
try:
    closed = text
    for ident in s.from_task_list:
        closed, n = re.subn(rf"(<!-- task: {ident} \| state: )OPEN", r"\1CLOSED", closed)
        assert n == 1, (ident, n)
    p = tmp / "CDSFL_MASTER_TASK_LIST.md"; p.write_text(closed, encoding="utf-8")
    real = on_path.survey
    on_path.survey = lambda *a, **k: real(*a, **{**k, "task_list": p})
    try:
        after = call()
        s2 = on_path.survey()
    finally:
        on_path.survey = real
    print(f"with {' and '.join(s.from_task_list)} closed: entries {s2.entries} | the test: {after}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
note = (TREE / "experimental_notes/The_Orchestrator_Run_Analysis_2026-12-26.md").read_text()
says = all(i in note for i in s.from_task_list) and "5th" in note
print("the note names the 5th file's condition:", says)
assert not (today == "GREEN" and after.startswith("RED") and not says), (
    "FALSIFIED: a 5th test file turns red when these 2 entries are closed, and the note counts 4")
