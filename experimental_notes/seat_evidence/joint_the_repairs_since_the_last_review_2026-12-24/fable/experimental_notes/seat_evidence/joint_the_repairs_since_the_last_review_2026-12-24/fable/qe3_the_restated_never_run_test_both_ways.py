# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7084a0570dd3c10174c5b3d3248d30dacc1351b20f659a2ec998a2190132712a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question E(d). The restated `test_the_never_run_finding_is_unchanged` and the test added
beside it, called directly (no pytest): on the project as it is, on a made-up tree in which
the run has been started, and with the status program broken 2 ways.  Writes only in a
scratch folder."""
import importlib.util, pathlib, shutil, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[4]
spec = importlib.util.spec_from_file_location(
    "the_status_tests", REPO / "bench/tests/test_b20s_status_instrument_measures_2026-11-04.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)

class Patch:                                   # what pytest's monkeypatch does for setattr
    def setattr(self, obj, name, value): setattr(obj, name, value)

def call(fn, *a):
    try:
        fn(*a); return "PASSES"
    except AssertionError as exc:
        return "FAILS (" + (str(exc).strip().splitlines() or ["no message"])[0][:90] + ")"

def old(real_output):                          # the assertion as it was dispatched
    assert "experiment_run" in real_output
    assert "NEVER RUN" in real_output

tmp = pathlib.Path(tempfile.mkdtemp(prefix="qe3_"))
try:
    today = T._run(T._load())
    print("the project as it is      | old:", call(old, today), "| restated:", call(T.test_the_never_run_finding_is_unchanged, today))
    m = T._load(); sand = T._planted(tmp / "a"); m.REPO = sand
    (sand / "bench/logs/orchestrator_sim_20261224T190000Z").mkdir()
    started = T._run(m)
    print("the run has been started  | old:", call(old, started), "| restated:", call(T.test_the_never_run_finding_is_unchanged, started))
    (tmp / "b").mkdir()
    print("the added 2-way test, program as it is:", call(T.test_a_started_run_is_named_and_a_tree_without_one_is_never_run, tmp / "b", Patch()))
    src = T.SRC.read_text()
    line = 'verdicts["experiment_run"] = "NEVER RUN" if not (cands or declared) else str(cands or declared)'
    assert src.count(line) == 1
    for label, broken in (("always NEVER RUN", 'verdicts["experiment_run"] = "NEVER RUN"'),
                          ("never NEVER RUN", 'verdicts["experiment_run"] = str(cands or declared)')):
        bad = tmp / (label.replace(" ", "_") + ".py"); bad.write_text(src.replace(line, broken))
        real_src, T.SRC = T.SRC, bad
        try:
            out = T._run(T._load())
            (tmp / label.replace(" ", "_")).mkdir()
            print(f"program broken: {label:17s}| old: {call(old, out)} | restated: {call(T.test_the_never_run_finding_is_unchanged, out)}"
                  f" | added 2-way: {call(T.test_a_started_run_is_named_and_a_tree_without_one_is_never_run, tmp / label.replace(' ', '_'), Patch())}")
        finally:
            T.SRC = real_src
finally:
    shutil.rmtree(tmp, ignore_errors=True)
