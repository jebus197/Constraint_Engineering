# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c97f93ab555d111e6c09736bdbab18de604e42604f1439adbee3148ddc961e15
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# Calls the no-argument test functions of reader test files with `runner_core` replaced by a copy.
# usage: python3 -B <this file> <runner_core copy or -> <test file> [...]     (no pytest is run)
import contextlib, importlib.machinery, importlib.util, inspect, io, pathlib, sys, traceback
REPO = pathlib.Path.cwd()
sys.path[:0] = [str(REPO), str(REPO / "bench")]
if sys.argv[1] != "-":
    lo = importlib.machinery.SourceFileLoader("runner_core", str(pathlib.Path(sys.argv[1]).resolve()))
    m = importlib.util.module_from_spec(importlib.util.spec_from_loader("runner_core", lo))
    sys.modules["runner_core"] = sys.modules["bench.runner_core"] = m
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        lo.exec_module(m)
for tf in sys.argv[2:]:
    lo = importlib.machinery.SourceFileLoader("t_" + pathlib.Path(tf).stem.replace("-", "_"), tf)
    T = importlib.util.module_from_spec(importlib.util.spec_from_loader(lo.name, lo))
    lo.exec_module(T)
    res = {"PASS": 0, "FAIL": 0, "SKIP(args)": 0}
    items = [(n, f) for n, f in vars(T).items() if n.startswith("test") and callable(f)]
    for n, c in vars(T).items():
        if n.startswith("Test") and isinstance(c, type):
            items += [(f"{n}.{k}", getattr(c(), k)) for k in vars(c) if k.startswith("test")]
    for n, f in items:
        if inspect.signature(f).parameters:
            res["SKIP(args)"] += 1; continue
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                f()
            res["PASS"] += 1
        except Exception as e:      # noqa: BLE001
            res["FAIL"] += 1; print("  FAIL", n, type(e).__name__, str(e)[:160])
    print(pathlib.Path(tf).name, res)
