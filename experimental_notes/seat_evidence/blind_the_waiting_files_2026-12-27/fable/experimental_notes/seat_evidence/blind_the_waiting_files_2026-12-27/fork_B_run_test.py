# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: edf5f8b620479a8604a9c43fec1f7d00a6a2559d5c9b75bc366981af3ee6b7a0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls the tests of `TestTheStricterGateCountsPlacesToo` one by one, without pytest's runner.
Exit code 1 and the word FALSIFIED when one fails."""
import importlib.util
import os
import pathlib
import sys
import tempfile
import traceback

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "bench"))
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
spec = importlib.util.spec_from_file_location(
    "t", ROOT / "bench/tests/test_the_hierarchical_mode_has_an_effect_path_2026-10-29.py")
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
import bench.reference_runner_v3 as R                                      # noqa: E402
R._log = lambda *a, **k: None
failed = 0
for cls in (t.TestTheStricterGateCountsPlacesToo, t.TestTheSeriesTheGateWouldNowRead):
    for name in sorted(n for n in dir(cls) if n.startswith("test_")):
        try:
            getattr(cls(), name)()
            print("PASS", cls.__name__, name)
        except Exception:                                                  # noqa: BLE001
            failed += 1
            print("FAIL", cls.__name__, name, "::", traceback.format_exc().strip().splitlines()[-1][:300])
print("FALSIFIED: the close does not name what the count by place passed over" if failed else "all green")
sys.exit(1 if failed else 0)
