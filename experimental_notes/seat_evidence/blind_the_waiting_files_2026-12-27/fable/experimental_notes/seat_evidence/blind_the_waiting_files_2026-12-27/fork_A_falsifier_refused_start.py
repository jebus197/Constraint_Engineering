# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 658f0cec835fb7da2daff951e6a03e15012a9ce79f8c636d7b6a93004ae203da
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER, fork_A. Claim: a paid START that is refused after its folder was made (paid_start.prepared makes
the folder before anything is asked) takes the settings file out of the reach of
test_a_waiting_config_does_not_type_another_stop_rule, so the file may then type hardened false and gamma 0.3
and the test stays green. Prints FALSIFIED when that is so; exits clean when the test turns red as it should.
usage: python3 fork_A_falsifier_refused_start.py <path of the test file to try>"""
import importlib.util, json, os, pathlib, shutil, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
assert os.environ.get("CDSFL_SHADOW_LOG_DIR"), "set CDSFL_SHADOW_LOG_DIR to a scratch folder"
import pytest
import bench.reference_runner_v3 as rr                               # the REAL runner: its constants decide
import importlib.machinery
spec = importlib.util.spec_from_file_location(                       # a loader by name: the copy ends in .orig
    "quiet_test_tried", sys.argv[1], loader=importlib.machinery.SourceFileLoader("quiet_test_tried", sys.argv[1]))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)

logs = pathlib.Path(tempfile.mkdtemp(prefix="forkA_logs_"))          # the real archive's run folders, as stand-ins
for d in (REPO / "bench" / "logs").iterdir():
    if d.is_dir():
        (logs / d.name).mkdir()
        if any(d.glob("r*_*.json")):
            (logs / d.name / "r0_standin_00000000T000000Z.json").write_text("{}")
refused = logs / "exp53_control_zero_restart_20270105T090000Z"       # what a refused paid start leaves behind
refused.mkdir(); (refused / "console.log").write_text("REFUSED"); (refused / "start_20270105T090000Z.json").write_text("{}")
root = pathlib.Path(tempfile.mkdtemp(prefix="forkA_cfg_"))
for d in (REPO / "bench").glob("exp*_configs"):
    shutil.copytree(d, root / d.name)
p = root / "exp53_configs" / "53_control_zero_restart_2026-12-27.json"
cfg = json.loads(p.read_text()); cfg["hardened_gate_enabled"] = False; cfg["gamma_alt_threshold"] = 0.3
p.write_text(json.dumps(cfg))
mp = pytest.MonkeyPatch(); mp.setattr(T, "CONFIG_ROOT", root); mp.setattr(T, "LOGS", logs)
try:
    T.test_a_waiting_config_does_not_type_another_stop_rule(rr)
    seen = False
except AssertionError as e:
    seen = "53_control_zero_restart" in str(e)
    print("the test said:", str(e).replace("\n", " | ")[:260])
finally:
    mp.undo(); shutil.rmtree(root); shutil.rmtree(logs)
if not seen:
    print("FALSIFIED: the restart's file types hardened false and gamma 0.3 after a refused start, and the test is green")
    sys.exit(1)
print("clean: the test names the file")
