# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: bd36904c53ef492ef3a7e5b3806b0cae4a43c22177ba341134600ac85724a234
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable: calls test FUNCTIONS directly (no pytest run, as the brief orders).
Usage: fable_E_call_tests.py [--before]   (--before: the reviewers' code sandbox as it was dispatched)
This seat already works inside a kernel fence, where a 2nd fence cannot be put up, so `sandbox-exec`
is reported as absent to the code under test: the play then takes the branch of a machine without it."""
import importlib.util, os, pathlib, shutil, sys, tempfile, traceback
REPO = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).parent
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="fable_shadow_"))
os.environ["CDSFL_NO_CY_WATCHDOG"] = "1"
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
import pytest
import bench
if "--before" in sys.argv:
    spec = importlib.util.spec_from_file_location("bench.falsifier_verify", HERE / "before" / "falsifier_verify.py")
    before = importlib.util.module_from_spec(spec); sys.modules["bench.falsifier_verify"] = before
    spec.loader.exec_module(before); bench.falsifier_verify = before
_which = shutil.which
shutil.which = lambda name, *a, **k: None if name == "sandbox-exec" else _which(name, *a, **k)

def load(rel):
    spec = importlib.util.spec_from_file_location(pathlib.Path(rel).stem.replace("-", "_"), REPO / rel)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod

def plain(fixture):
    for how in ("_get_wrapped_function", ):
        if hasattr(fixture, how):
            return getattr(fixture, how)()
    return getattr(fixture, "__wrapped__", None) or fixture.__pytest_wrapped__.obj

results = []
def run(name, call):
    try:
        call(); results.append((name, "passed"))
    except BaseException as e:      # noqa: BLE001
        results.append((name, f"FAILED: {type(e).__name__}: {str(e)[:230]}"))

ev = load("bench/tests/test_a_falsifier_cannot_read_the_evidence_2026-10-12.py")
with pytest.MonkeyPatch.context() as mp:
    run("evidence::test_what_a_paid_run_closes_is_refused_here_too", lambda: ev.test_what_a_paid_run_closes_is_refused_here_too(mp))
den = ev._the_real_denied()
for rel in ("bench/logs/round/cc2.json", "experimental_notes/seat_evidence/round/seat/file.py"):
    run(f"evidence::test_this_exams_own_evidence_is_refused[{rel}]", lambda rel=rel: ev.test_this_exams_own_evidence_is_refused(den, rel))
for rel in ("experimental_notes/CDSFL_MASTER_TASK_LIST.md", "bench/reference_runner_v3.py", "bench/falsifier_verify.py"):
    run(f"evidence::test_the_honest_reads_still_work[{rel}]", lambda rel=rel: ev.test_the_honest_reads_still_work(den, rel))
run("evidence::test_the_tier_precedes_the_allowlist", lambda: ev.test_the_tier_precedes_the_allowlist(den))

ps = load("bench/tests/test_nothing_simulation_only_reaches_a_paid_run_2026-10-17.py")
import bench.reference_runner_v3 as runner
def with_start(test, *extra):
    with pytest.MonkeyPatch.context() as mp:
        tmp = pathlib.Path(tempfile.mkdtemp(prefix="fable_tmp_path_"))
        play = plain(ps.paid_start)(runner, mp, tmp)
        test(play, *extra)
run("paid::test_a_paid_start_has_what_the_simulated_runs_taught", lambda: with_start(ps.test_a_paid_start_has_what_the_simulated_runs_taught, runner))
run("paid::test_a_resume_goes_on_with_its_own_run_or_is_refused", lambda: with_start(ps.test_a_resume_goes_on_with_its_own_run_or_is_refused))
run("paid::test_no_step_of_the_simulated_start_is_forgotten", ps.test_no_step_of_the_simulated_start_is_forgotten)
for name in sorted(n for n in dir(ps) if n.startswith("test_the_start_")):
    run(f"paid::{name}", lambda name=name: with_start(getattr(ps, name)))
for n, r in results:
    print(f"{r[:6]:7} {n}" + ("" if r == "passed" else f"\n        {r}"))
print(sum(r == "passed" for _, r in results), "passed,", sum(r != "passed" for _, r in results), "failed")
