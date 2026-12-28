# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c35ea88261a32cbd49f98c9637655b80e0f4b32a5c4036033a53a10b1298da84
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls, without pytest's runner, every test of the 8 files that name `_check_hardened_convergence` and that
needs no fixture. Says how many it called, how many failed, and how many it had to leave (they ask for a fixture)."""
import importlib.util
import inspect
import os
import pathlib
import sys
import tempfile
import traceback

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "bench"))
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
called = failed = left = 0
for path in sorted((ROOT / "bench/tests").glob("*.py")):
    if "_check_hardened_convergence" not in path.read_text(encoding="utf-8", errors="replace"):
        continue
    spec = importlib.util.spec_from_file_location("t_" + path.stem.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception:                                                      # noqa: BLE001
        print("IMPORT FAILED", path.name, traceback.format_exc().strip().splitlines()[-1][:200])
        failed += 1
        continue
    units = [(None, n, f) for n, f in vars(mod).items() if n.startswith("test_") and inspect.isfunction(f)]
    for cn, cls in vars(mod).items():
        if cn.startswith("Test") and inspect.isclass(cls):
            units += [(cls, n, getattr(cls, n)) for n in dir(cls) if n.startswith("test_")]
    for cls, name, fn in units:
        params = [p for p in inspect.signature(fn).parameters if p != "self"]
        marks = [m.name for m in getattr(fn, "pytestmark", [])]
        if params or "parametrize" in marks or "skip" in marks or "skipif" in marks:
            left += 1
            continue
        try:
            (getattr(cls(), name) if cls else fn)()
            called += 1
        except Exception:                                                  # noqa: BLE001
            called += 1
            failed += 1
            print("FAIL", path.name, name, "::", traceback.format_exc().strip().splitlines()[-1][:260])
print(f"called {called}, failed {failed}, left because they ask for a fixture or are parametrised {left}")
sys.exit(1 if failed else 0)
