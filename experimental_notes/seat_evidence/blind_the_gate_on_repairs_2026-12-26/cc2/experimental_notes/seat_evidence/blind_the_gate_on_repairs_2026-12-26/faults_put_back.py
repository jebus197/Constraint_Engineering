# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ea86ecbf60141da1b27d562004087beaed3c602894b7ba138d5716c32237554f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Do the 3 repaired tests still catch what they were written for? Each is imported and called by hand (no pytest).

    python3 -B faults_put_back.py            from the repository root; writes only to a temporary folder

For each test: (1) called on the real archive / store as it stands; (2) called with its fault put back.
"""
import dataclasses, importlib.util, json, pathlib, sys, tempfile, traceback
ROOT = pathlib.Path.cwd(); sys.path.insert(0, str(ROOT)); TESTS = ROOT / "bench/tests"
LOGS = ROOT / "bench/logs"; ORCH = "orchestrator_sim_20261225T234012Z"


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_").removesuffix(".py"), TESTS / name)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def call(label, f, *a):
    try:
        f(*a); print(f"   {label}: PASSES")
    except AssertionError as e:
        print(f"   {label}: FAILS -> {str(e).splitlines()[0][:150]}")
    except Exception as e:  # a skip or a broken call is shown as what it is
        print(f"   {label}: {type(e).__name__} {str(e)[:150]}")


tmp = pathlib.Path(tempfile.mkdtemp(prefix="seat_faults_"))

# ---------------------------------------------------------------- 1. a declared mode is reconciled
print("1. test_no_archived_report_yields_a_disagreement")
M1 = load("test_a_declared_mode_is_reconciled_2026-10-18.py")
call("on the real archive", M1.test_no_archived_report_yields_a_disagreement)
fake = tmp / "t1"; (fake / "bench/logs").mkdir(parents=True)
for run in M1.KNOWN_ARCHIVE_DISAGREEMENTS:
    for rep in (LOGS / run).rglob("*_report.json"):
        dst = fake / "bench/logs" / run / rep.relative_to(LOGS / run); dst.parent.mkdir(parents=True, exist_ok=True)
        dst.symlink_to(rep)
real_repo = M1.REPO; M1.REPO = fake
call("only the known runs", M1.test_no_archived_report_yields_a_disagreement)
again = fake / "bench/logs/orchestrator_sim_20270101T000000Z"; again.mkdir()
(again / "b20_memory_report.json").symlink_to(LOGS / ORCH / "b20_memory_report.json")
call("FAULT BACK: the same disagreement in a NEW run", M1.test_no_archived_report_yields_a_disagreement)
M1.REPO = real_repo

# ---------------------------------------------------------------- 2. a model's word does not close a finding
print("2. test_the_unbacked_closure_count_is_still_what_the_comment_says")
M2 = load("test_a_models_word_does_not_close_a_finding_2026-11-03.py")
T2 = M2.TestTheArchiveFigureIsRecomputed()
call("on the real archive", T2.test_the_unbacked_closure_count_is_still_what_the_comment_says)
fake2 = tmp / "t2"; fake2.mkdir()
for rep in LOGS.glob("*/*_report.json"):
    (fake2 / rep.parent.name).mkdir(exist_ok=True); (fake2 / rep.parent.name / rep.name).symlink_to(rep)
real_logs = M2.LOGS; M2.LOGS = fake2
call("the same archive through symlinks", T2.test_the_unbacked_closure_count_is_still_what_the_comment_says)


def new_run(name, start, verdict):
    d = fake2 / name; d.mkdir()
    entry = {"status": "CLOSED", "status_mechanism": "verified_flag", "falsifier_verdict": verdict}
    rep = {"start_time": start, "registry": {"entries": {"C0001": entry}}}
    st = json.loads((LOGS / ORCH / "b20_memory_report.json").read_text())["registry"]["entries"]
    # copy the field names the test reads from a real closure, so the fake is read as the test reads a real one
    real = next(e for e in st.values() if e.get("status_mechanism") == "verified_flag")
    entry.update({k: real[k] for k in real if k not in entry and k not in ("falsifier_verdict", "bugzilla_verified")})
    (d / "x_report.json").write_text(json.dumps(rep)); return d


import shutil  # noqa: E402
d = new_run("fault_since_20270101T000000Z", "2027-01-01T00:00:00Z", "REFUTED")
call("FAULT BACK: a new run closes 1 finding on a model's word", T2.test_the_unbacked_closure_count_is_still_what_the_comment_says)
shutil.rmtree(d)
d = new_run("fault_epoch_start", 1798761600.0, "REFUTED")
call("FAULT BACK, start_time as epoch seconds", T2.test_the_unbacked_closure_count_is_still_what_the_comment_says)
shutil.rmtree(d)
d = new_run("proven_since_20270101T000000Z", "2027-01-01T00:00:00Z", "CONFIRMED")
call("no fault: a new run closes 1 finding with proof", T2.test_the_unbacked_closure_count_is_still_what_the_comment_says)
shutil.rmtree(d); M2.LOGS = real_logs

# ---------------------------------------------------------------- 3. unreachable blockers are counted, not dropped
print("3. test_unreachable_blockers_are_counted_not_dropped")
M3 = load("test_the_on_path_partition_binds_2026-11-29.py")
T3 = M3.TestTheDisagreementIsReportedNotHidden()


def fixtures(k):
    p = tmp / f"t3_{k}"; p.mkdir()
    (p / "MINI_TASK_LIST.md").write_text(M3.MINI, encoding="utf-8")
    return p / "MINI_TASK_LIST.md", M3.TicketStore(p / "tickets.jsonl")


call("real survey, made-up store", T3.test_unreachable_blockers_are_counted_not_dropped, *fixtures("a"))
real_survey = M3.on_path.survey
M3.on_path.survey = lambda *a, **k: dataclasses.replace(real_survey(*a, **k), unreachable=())
call("FAULT BACK: survey drops the blockers that name no entry", T3.test_unreachable_blockers_are_counted_not_dropped, *fixtures("b"))
M3.on_path.survey = lambda *a, **k: dataclasses.replace(
    real_survey(*a, **k), unreachable=tuple(u.split(":")[1] for u in real_survey(*a, **k).unreachable))
call("FAULT BACK: survey counts them but loses the kind prefix", T3.test_unreachable_blockers_are_counted_not_dropped, *fixtures("c"))
M3.on_path.survey = real_survey
print("   the live store now holds unreachable blockers:", real_survey().unreachable)
