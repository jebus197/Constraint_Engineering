# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b21064df3765e445a344a50296a85cca5f63e535f506ae055022c9a312964156
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable: call the new roster test directly, against the runner as delivered and as it was.
`bench.launcher_core` is replaced by a stand-in BEFORE the test file is imported: importing the real one loads the paid keys."""
import importlib.util, os, pathlib, sys, tempfile, types
REPO = pathlib.Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="fable_shadow_"))
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
import bench
stand_in = types.ModuleType("bench.launcher_core"); stand_in.build_runner_config_from_dict = lambda *a, **k: None
sys.modules["bench.launcher_core"] = stand_in; bench.launcher_core = stand_in
spec = importlib.util.spec_from_file_location("roster_tests", REPO / "bench/tests/test_declared_models_roster_2026-09-09.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def call():
    try:
        m.test_a_merge_arbitration_asks_only_the_declared_seats(); return "passed"
    except AssertionError as e:
        return f"FAILED: {str(e)[:120]}"
print("runner as delivered:", call())
scratch = pathlib.Path(tempfile.mkdtemp(prefix="fable_before_")); (scratch / "bench").mkdir()
(scratch / "bench" / "reference_runner_v3.py").write_text(
    (pathlib.Path(__file__).with_name("before") / "reference_runner_v3.after_fork_B.py").read_text(encoding="utf-8"), encoding="utf-8")
m.REPO = scratch
print("runner before the 1 line:", call())
for name in ("test_a_declared_subset_is_honoured", "test_no_declaration_returns_the_whole_roster",
             "test_the_SIM_suffix_is_normalised_in_both_directions", "test_a_declaration_matching_nothing_falls_back_to_the_roster"):
    try: getattr(m, name)(); print("passed ", name)
    except Exception as e: print("FAILED ", name, type(e).__name__, str(e)[:80])
