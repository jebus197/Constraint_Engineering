# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8535fd536fc9a235d1181e269ac2dc0db1dc83215a0be74e28691ddd4cd54ae7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls, without pytest, the test functions that cover `wait_for_the_orchestrator` and the line
numbers the actuator cites: each function is taken from the test module and called with the same
arguments pytest would hand it. Run: CDSFL_SHADOW_LOG_DIR=/tmp/fable_shadow python3 <this file>"""
import importlib.util, io, os, pathlib, sys, tempfile, traceback
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_shadow")
import pytest
spec = importlib.util.spec_from_file_location(
    "t_actuator", ROOT / "bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)

def raw(fixture):
    """The function behind a pytest fixture."""
    for name in ("__wrapped__", "_fixture_function"):
        if hasattr(fixture, name):
            return getattr(fixture, name)
    return getattr(fixture, "__pytest_wrapped__").obj

class Capsys:
    def __init__(self):
        self.real = sys.stdout, sys.stderr
        sys.stdout = sys.stderr = self.buf = io.StringIO()
    def readouterr(self):
        got = self.buf.getvalue(); self.buf.seek(0); self.buf.truncate()
        return (got, "")
    def close(self):
        sys.stdout, sys.stderr = self.real

A, sim = raw(T.A)(), raw(T.sim)()
ok = bad = 0
def call(name, fn):
    global ok, bad
    cap = None
    try:
        fn()
        ok += 1; line = f"passed  {name}"
    except BaseException as exc:                      # noqa: BLE001
        bad += 1; line = f"FAILED  {name}: {type(exc).__name__}: {str(exc)[:300]}"
    finally:
        sys.stdout, sys.stderr = sys.__stdout__, sys.__stderr__
    print(line, flush=True)

G6 = T.TestG6TheOrchestratorDecidesWithinItsBounds
def tmp():
    return pathlib.Path(tempfile.mkdtemp(prefix="fable_t_"))

def wait_without():
    inst, c = G6(), Capsys()
    try:
        inst.test_a_run_without_a_waking_orchestrator_does_not_wait(sim, tmp(), c)
    finally:
        c.close()
call("test_a_run_without_a_waking_orchestrator_does_not_wait", wait_without)

new = G6.test_a_round_that_never_came_to_its_file_is_not_waited_for
for mark in new.pytestmark:
    for args in mark.args[1]:
        def one(args=args):
            inst, c = G6(), Capsys()
            try:
                new(inst, sim, tmp(), c, *args)
            finally:
                c.close()
        call(f"test_a_round_that_never_came_to_its_file_is_not_waited_for{list(args)}", one)

def the_close_waits():
    inst, here, mp = G6(), tmp(), pytest.MonkeyPatch()
    try:
        play = raw(G6.play)(inst, A, sim, here)
        inst.test_the_close_waits_for_its_word_on_the_last_round(play, here, mp)
    finally:
        mp.undo()
call("test_the_close_waits_for_its_word_on_the_last_round (conduct, a made-up orchestrator)", the_close_waits)

C = T.TestTheDeclaredCitationsStillPointAtWhatTheyName()
for name in [n for n in dir(C) if n.startswith("test_")]:
    call(f"citations.{name}", lambda name=name: getattr(C, name)(A))
call("test_the_assumed_line_citations_resolve",
     lambda: T.TestTheContractIsReachable().test_the_assumed_line_citations_resolve(A))
print(f"{ok} passed, {bad} failed")
