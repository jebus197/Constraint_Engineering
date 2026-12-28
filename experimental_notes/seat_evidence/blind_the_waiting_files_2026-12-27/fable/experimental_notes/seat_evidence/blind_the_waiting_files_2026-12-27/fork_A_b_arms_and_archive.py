# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4453a7aa06d0b003c8d683458e360e766ea559f6e90cbaebbc4cd327cb37ff96
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""fork_A, A(b) continued. (1) the brief's reason for typing, played with the real test and a stand-in
archive that holds the real archive's folder NAMES (empty folders) plus 1 arm that has run.
(2) which rule decides 'has an archived run', and what a failed START does to it."""
import dataclasses, importlib.util, json, os, pathlib, re, shutil, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
assert os.environ.get("CDSFL_SHADOW_LOG_DIR")
import pytest
import bench.reference_runner_v3 as rr
spec = importlib.util.spec_from_file_location(
    "quiet_test", REPO / "bench/tests/test_the_quiet_run_is_seven_where_it_can_be_2026-10-17.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
KNOBS = ("hardened_gate_enabled", "gamma_alt_threshold", T.KNOB)

def call(fn, *a):
    try:
        fn(*a); return "GREEN"
    except AssertionError as e:
        return "RED: " + str(e).replace("\n", " | ")[:300]

def archive_names(extra=()):
    logs = pathlib.Path(tempfile.mkdtemp(prefix="forkA_logs_"))
    for d in (REPO / "bench" / "logs").iterdir():
        if d.is_dir():
            (logs / d.name).mkdir()
    for n in extra:
        (logs / n).mkdir()
    return logs

def tree(edit=lambda r: None):
    root = pathlib.Path(tempfile.mkdtemp(prefix="forkA_cfg_"))
    for d in (REPO / "bench").glob("exp*_configs"):
        shutil.copytree(d, root / d.name)
    edit(root); return root

def run(root, logs, runner):
    mp = pytest.MonkeyPatch(); mp.setattr(T, "CONFIG_ROOT", root); mp.setattr(T, "LOGS", logs)
    try: return call(T.test_a_waiting_config_does_not_type_another_stop_rule, runner)
    finally: mp.undo()

class Moved:                                   # the runner as the test reads it, with the quiet run ruled 4
    REQUIRED_QUIET_RUN = 4
    RunnerConfig = dataclasses.make_dataclass("RunnerConfig", [
        (f.name, object, dataclasses.field(default=(4 if f.name == T.KNOB else
          (f.default if f.default is not dataclasses.MISSING else None)))) for f in dataclasses.fields(rr.RunnerConfig)])

def strip(root):
    for p in list(root.glob("exp5[0126]_configs/*.json")) + [root / "exp53_configs/53_control_zero_restart_2026-12-27.json"]:
        d = json.loads(p.read_text())
        for k in KNOBS: d.pop(k, None)
        p.write_text(json.dumps(d))

print("1. THE BRIEF'S REASON FOR TYPING. Cell A of exp52 has run; then the quiet run is ruled 4.")
logs = archive_names(["exp52_factorial_cell_A_20270105T000000Z"])
t = tree(); print("   values TYPED  :", run(t, logs, Moved)); shutil.rmtree(t)
t = tree(strip); print("   keys REMOVED  :", run(t, logs, Moved))
print("   keys REMOVED, constant NOT changed:", run(t, logs, rr)); shutil.rmtree(t); shutil.rmtree(logs)

print("\n2. WHAT 'HAS AN ARCHIVED RUN' RESTS ON: a folder in bench/logs whose name BEGINS with experiment_name.")
logs = archive_names(["exp53_control_zero_restart_20270105T090000Z"])      # what paid_start.prepared leaves BEFORE round 1
def old_value(root):
    p = root / "exp53_configs/53_control_zero_restart_2026-12-27.json"; d = json.loads(p.read_text())
    d["hardened_gate_enabled"] = False; d["gamma_alt_threshold"] = 0.3; p.write_text(json.dumps(d))
t = tree(old_value)
print("   the restart's START was refused after its folder was made (no round ran); file typed false and 0.3 :",
      run(t, logs, rr)); shutil.rmtree(t); shutil.rmtree(logs)

print("\n3. WOULD AN EXACT RULE CHANGE ANY FILE'S CLASS TODAY? (measured on the real archive)")
real = REPO / "bench" / "logs"
names = [d.name for d in real.iterdir() if d.is_dir()]
rows = []
for p, cfg in T._configs():
    name = T._find(cfg, "experiment_name") or T._find(cfg, "name")
    if not name: continue
    prefix = [n for n in names if n.startswith(str(name))]
    own = re.compile(re.escape(str(name)) + r"_\d{8}T\d{6}Z")
    exact = [n for n in prefix if own.fullmatch(n)]
    ran = [n for n in exact if any((real / n).glob("r*_*.json")) or (real / n / "checkpoint.json").is_file()
           or (real / n / "runner_state.json").is_file() or (real / n / "completion_signal.json").is_file()]
    rows.append((p.parent.name + "/" + p.name, len(prefix), len(exact), len(ran)))
differ_exact = [r for r in rows if bool(r[1]) != bool(r[2])]
differ_ran = [r for r in rows if bool(r[1]) != bool(r[3])]
print(f"   settings files with a name: {len(rows)}; archived by prefix: {sum(1 for r in rows if r[1])}; "
      f"by exact name_<time>: {sum(1 for r in rows if r[2])}; exact AND holding a round or a checkpoint: {sum(1 for r in rows if r[3])}")
print("   class differs, prefix vs exact name:", differ_exact)
print("   class differs, prefix vs exact name with a round or checkpoint:", differ_ran)
