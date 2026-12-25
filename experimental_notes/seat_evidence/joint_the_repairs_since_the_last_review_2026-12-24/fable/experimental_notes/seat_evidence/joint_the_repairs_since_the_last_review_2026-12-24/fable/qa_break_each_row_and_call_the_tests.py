# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b9e930ba926c24606a5a72fedd19e65ecc4047a3f6ef78210b42888b2260b14a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""For each of the 4 break rows added for the runner repairs: apply the break to a copy of the
runner in a symlinked overlay of the project, play the legs with THAT runner, and call the
row's test directly.  This is what scripts/break_it_on_purpose_2026-12-23.py does for a row,
without pytest.  A row whose test still passes is a break nobody would notice."""
import importlib.util, json, os, pathlib, shutil, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[4]
spec = importlib.util.spec_from_file_location(
    "the_new_close_tests",
    REPO / "bench/tests/test_a_run_cut_off_late_in_its_close_is_the_same_run_2026-12-24.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
rows = json.loads((REPO / "experimental_notes/data/deliberate_breaks_2026-12-23.json").read_text())[
    "a run cut off late in its close is the same run"]["cases"]
unnoticed = 0
for file, label, old, new, test in rows:
    over = pathlib.Path(tempfile.mkdtemp(prefix="qa_break_"))
    try:
        for e in REPO.iterdir():
            if e.name != "bench":
                os.symlink(e, over / e.name)
        (over / "bench").mkdir()
        for e in (REPO / "bench").iterdir():
            if e.name != "reference_runner_v3.py":
                os.symlink(e, over / "bench" / e.name)
        src = (REPO / file).read_text(); assert src.count(old) == 1
        (over / file).write_text(src.replace(old, new))
        tmp = pathlib.Path(tempfile.mkdtemp(prefix="qa_break_runs_"))
        case = T.TestARunCutOffLateInItsCloseIsTheSameRun()
        try:
            record = T.play_them(tmp, over)
            args = [(f,) for f in T.FILES] if "file" in getattr(case, test).__code__.co_varnames else [()]
            failed = []
            for a in args:
                try:
                    getattr(case, test)(record, *a)
                except (AssertionError, KeyError) as exc:
                    failed.append(f"{a} {type(exc).__name__}")
            said = f"NOTICED by {test}: {failed}" if failed else f"NOT NOTICED by {test}"
        except AssertionError as exc:
            said = "NOTICED: a leg did not end as the test expects -- " + str(exc)[-160:].replace("\n", " ")
            failed = ["fixture"]
        unnoticed += not failed
        print(f"{label}: {said}", flush=True)
        shutil.rmtree(tmp, ignore_errors=True)
    finally:
        shutil.rmtree(over, ignore_errors=True)
print("FALSIFIED: %d break(s) go unnoticed" % unnoticed if unnoticed else "NOT FALSIFIED: every one of the 4 breaks is noticed")
