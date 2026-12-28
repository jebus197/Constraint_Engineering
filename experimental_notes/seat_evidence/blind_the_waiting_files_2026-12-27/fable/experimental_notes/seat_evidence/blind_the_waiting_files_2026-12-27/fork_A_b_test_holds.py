# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: fcbafbb6458410807c859aca39173d27f0912e6fdec42a2852d242b6b5b7624a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""fork_A, question A(b): does the test hold the typed values to the constants?
Imports the REAL test module and the REAL runner and calls the test functions directly (no pytest run).
Every break is made on a scratch COPY or by a patch that is undone; nothing in the tree is changed."""
import dataclasses, importlib.util, json, os, pathlib, shutil, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
assert os.environ.get("CDSFL_SHADOW_LOG_DIR")
import pytest
import bench.reference_runner_v3 as rr
spec = importlib.util.spec_from_file_location(
    "quiet_test", REPO / "bench/tests/test_the_quiet_run_is_seven_where_it_can_be_2026-10-17.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)

def call(fn, *a):
    try:
        fn(*a); return "GREEN"
    except AssertionError as e:
        return "RED: " + str(e).replace("\n", " | ")[:230]
    except BaseException as e:                                  # pytest.skip etc.
        return f"{type(e).__name__}: {str(e)[:160]}"

print("1. AS DELIVERED (real tree, real archive)")
mp = pytest.MonkeyPatch()
for name in ("test_the_default_derives_from_the_measurement",
             "test_no_unrun_config_converges_sooner_than_the_measurement_allows",
             "test_a_waiting_config_does_not_type_another_stop_rule",
             "test_an_already_run_config_is_left_as_the_record",
             "test_every_unrun_config_can_actually_reach_the_window",
             "test_the_unsatisfiable_archived_window_is_still_on_the_record"):
    fn = getattr(T, name)
    args = (rr,) if fn.__code__.co_argcount == 1 else ()
    print(f"   {name}: {call(fn, *args)}")
print("   test_the_text_of_a_waiting_config_is_accepted_as_a_target:",
      call(T.test_the_text_of_a_waiting_config_is_accepted_as_a_target, rr, mp)); mp.undo()

waiting = [(p, c) for p, c in T._configs() if not T._has_archived_run(c)]
typed = sorted({p.name for p, c in waiting if any(T._find(c, k) is not None for k in
               ("hardened_gate_enabled", "gamma_alt_threshold", T.KNOB))})
print(f"   waiting files (no archived run by the test's own rule): {len(waiting)}; of these type >=1 of the 3: {len(typed)}")
print("   ", typed)

def scratch_tree(edit):
    """A scratch copy of bench/exp*_configs, edited, and the test pointed at it."""
    root = pathlib.Path(tempfile.mkdtemp(prefix="forkA_cfg_"))
    for d in (REPO / "bench").glob("exp*_configs"):
        shutil.copytree(d, root / d.name)
    edit(root)
    return root

def with_root(root, fn, *a, logs=None):
    mp = pytest.MonkeyPatch()
    mp.setattr(T, "CONFIG_ROOT", root)
    if logs is not None:
        mp.setattr(T, "LOGS", logs)
    try:
        return call(fn, *a)
    finally:
        mp.undo()

def set_key(rel, key, value):
    def edit(root):
        p = root / rel; d = json.loads(p.read_text()); 
        if value is ...: d.pop(key, None)
        else: d[key] = value
        p.write_text(json.dumps(d))
    return edit

print("\n2. BREAK 1 FILE ON PURPOSE (scratch copy), 1 value at a time")
for rel, key, bad in (("exp56_configs/d9_multi_model_panel.json", "hardened_gate_enabled", False),
                      ("exp52_configs/52_factorial_cell_C.json", "gamma_alt_threshold", 0.3),
                      ("exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json", T.KNOB, 7),
                      ("exp53_configs/53_control_zero_restart_2026-12-27.json", T.KNOB, 7),
                      ("exp51_configs/51_biology_exam_live_redesigned_2026-09-10.json", T.KNOB, 2)):
    root = scratch_tree(set_key(rel, key, bad))
    print(f"   {rel} {key}={bad!r}: {with_root(root, T.test_a_waiting_config_does_not_type_another_stop_rule, rr)}")
    shutil.rmtree(root)

print("\n3. A 13th/14th NEW FILE that types an old value (glob or fixed list?)")
def new_file(root):
    (root / "exp57_configs").mkdir()
    (root / "exp57_configs" / "57_new.json").write_text(json.dumps(
        {"experiment_name": "exp57_new_thing", "hardened_gate_enabled": False, "max_rounds": 8}))
root = scratch_tree(new_file)
print("   new exp57 file, hardened false:", with_root(root, T.test_a_waiting_config_does_not_type_another_stop_rule, rr)); shutil.rmtree(root)

print("\n4. THE CONSTANT CHANGES BETWEEN 2 ARMS (the brief's reason for typing)")
# cell A has run (a stand-in archive that holds only cell A), then a new ruling makes the quiet run 4.
logs = pathlib.Path(tempfile.mkdtemp(prefix="forkA_logs_")); (logs / "exp52_factorial_cell_A_20270105T000000Z").mkdir()
class Moved:                                           # the runner as the test sees it, with 1 default moved
    REQUIRED_QUIET_RUN = 4
    RunnerConfig = dataclasses.make_dataclass("RunnerConfig", [
        (f.name, object, dataclasses.field(default=(4 if f.name == T.KNOB else
          (f.default if f.default is not dataclasses.MISSING else None)))) for f in dataclasses.fields(rr.RunnerConfig)])
root = scratch_tree(lambda r: None)
print("   typed files, constant 3 -> 4 after cell A ran:",
      with_root(root, T.test_a_waiting_config_does_not_type_another_stop_rule, Moved, logs=logs)); shutil.rmtree(root)
def strip_all(root):
    for p in root.glob("exp5[0126]_configs/*.json"):
        d = json.loads(p.read_text())
        for k in ("hardened_gate_enabled", "gamma_alt_threshold", T.KNOB): d.pop(k, None)
        p.write_text(json.dumps(d))
    p = root / "exp53_configs/53_control_zero_restart_2026-12-27.json"; d = json.loads(p.read_text())
    for k in ("hardened_gate_enabled", "gamma_alt_threshold", T.KNOB): d.pop(k, None)
    p.write_text(json.dumps(d))
root = scratch_tree(strip_all)
print("   keys REMOVED from the 13 files, constant 3 -> 4 after cell A ran:",
      with_root(root, T.test_a_waiting_config_does_not_type_another_stop_rule, Moved, logs=logs))
print("   keys REMOVED, constant unchanged:",
      with_root(root, T.test_a_waiting_config_does_not_type_another_stop_rule, rr, logs=logs)); shutil.rmtree(root)

print("\n5. DOES IT DEPEND ON THE ARCHIVE? (bench/logs is ignored by git)")
empty = pathlib.Path(tempfile.mkdtemp(prefix="forkA_nologs_"))
root = scratch_tree(lambda r: None)
for name in ("test_a_waiting_config_does_not_type_another_stop_rule", "test_no_unrun_config_converges_sooner_than_the_measurement_allows"):
    print(f"   archive EMPTY (a fresh clone with an empty bench/logs): {name}: {with_root(root, getattr(T, name), rr, logs=empty)}")
print("   archive EMPTY: test_an_already_run_config_is_left_as_the_record:", with_root(root, T.test_an_already_run_config_is_left_as_the_record, logs=empty))
gone = empty / "not_there"
print("   bench/logs ABSENT:", with_root(root, T.test_a_waiting_config_does_not_type_another_stop_rule, rr, logs=gone))
# a stand-in folder whose name only BEGINS like a waiting experiment (a rehearsal, a draft review)
(empty / "exp50_physics_exam_live_rehearsal_SIM_20270101T000000Z").mkdir()
for d in (REPO / "bench" / "logs").iterdir():
    if d.is_dir() and d.name.startswith(("exp4", "exp53", "exp55")): (empty / d.name).mkdir(exist_ok=True)
bad = scratch_tree(set_key("exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json", "hardened_gate_enabled", False))
print("   a folder exp50_physics_exam_live_rehearsal_SIM_... in the archive, and exp50's file typed hardened false:",
      with_root(bad, T.test_a_waiting_config_does_not_type_another_stop_rule, rr, logs=empty))
shutil.rmtree(root); shutil.rmtree(bad); shutil.rmtree(empty); shutil.rmtree(logs)
