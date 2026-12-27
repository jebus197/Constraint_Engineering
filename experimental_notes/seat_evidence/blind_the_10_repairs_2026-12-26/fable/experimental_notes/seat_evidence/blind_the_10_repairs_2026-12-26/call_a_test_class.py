# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 21b9c46ea1c476db490878780a6d588921bbba1f36fb234099256c80c5903fb7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls every test function of 1 test class without pytest, each parametrised case on its own.
Only for classes whose tests take no fixture beside their parameters.
Run: CDSFL_SHADOW_LOG_DIR=/tmp/fable_shadow python3 <this file> <test file> <class> [<class> ...]"""
import importlib.util, inspect, os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_shadow")
spec = importlib.util.spec_from_file_location("t_called", ROOT / sys.argv[1])
T = importlib.util.module_from_spec(spec); sys.modules["t_called"] = T; spec.loader.exec_module(T)
ok = bad = 0
for cls_name in sys.argv[2:]:
    cls = getattr(T, cls_name)
    for name in [n for n in vars(cls) if n.startswith("test_")]:
        fn = getattr(cls, name)
        cases = [()]
        for mark in getattr(fn, "pytestmark", []):
            if mark.name == "parametrize":
                names = [x.strip() for x in mark.args[0].split(",")]
                cases = [c if len(names) > 1 else (c,) for c in mark.args[1]]
        for case in cases:
            try:
                fn(cls(), *case); ok += 1
            except BaseException as exc:                      # noqa: BLE001
                bad += 1
                print(f"FAILED  {cls_name}.{name}{list(case)!r:.80}: {type(exc).__name__}: {str(exc)[:240]}")
print(f"{' '.join(sys.argv[2:])}: {ok} passed, {bad} failed")
