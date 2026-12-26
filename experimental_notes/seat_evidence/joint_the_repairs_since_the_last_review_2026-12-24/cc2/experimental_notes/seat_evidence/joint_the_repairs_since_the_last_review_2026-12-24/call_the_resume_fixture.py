# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 42caf4e12e5f715bd70fd21fa6e6b1bc27ee2dd8113248e70e68a6050640f821
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Run the `played` fixture of the resume test module and call every method of
`TestACarriedOnRunIsTheSameRun` on its result, WITHOUT a pytest session.
    python3 -B <this file>
"""
import importlib.util, inspect, sys, tempfile, time, traceback
from pathlib import Path
REPO = Path.cwd()
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "bench" / "tests")]
path = REPO / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py"
spec = importlib.util.spec_from_file_location("resume_t", path)
t = importlib.util.module_from_spec(spec); sys.modules["resume_t"] = t; spec.loader.exec_module(t)
fx = t.played
fn = getattr(fx, "_get_wrapped_function", None)
fn = fn() if fn else getattr(fx, "__wrapped__", fx)
class Factory:
    def mktemp(self, name):
        return Path(tempfile.mkdtemp(prefix=f"cc2_{name}_"))
t0 = time.monotonic()
played = fn(Factory())
print(f"fixture played in {time.monotonic() - t0:.0f} s")
K = t.TestACarriedOnRunIsTheSameRun
ok = bad = 0
for name, m in vars(K).items():
    if not name.startswith("test"):
        continue
    marks = [mk for mk in getattr(m, "pytestmark", []) if mk.name == "parametrize"]
    calls = ([{marks[0].args[0]: v} for v in marks[0].args[1]] if marks else [{}])
    for kw in calls:
        params = inspect.signature(m).parameters
        args = {k: v for k, v in kw.items()}
        if "played" in params:
            args["played"] = played
        try:
            m(K(), **args); ok += 1
        except BaseException as e:  # noqa: BLE001
            bad += 1; print(f"FAIL {name}{kw}: {type(e).__name__}: {str(e)[:400]}")
print(f"{ok} passed, {bad} failed")
