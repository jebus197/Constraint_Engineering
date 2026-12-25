# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ecb7635700dc04d73830283ff60ad30b77eed73fd0265bc64cc5f2453696e225
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Run tests of TestG6TheOrchestratorDecidesWithinItsBounds without pytest, on the SHIPPED or
REPAIRED actuator. Test module: the repaired copy (it holds the new test).
python3 c_run_g6_tests.py shipped|repaired test_name[param-id] ..."""
import importlib.util, inspect, pathlib, sys, tempfile
import pytest
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
which, names = sys.argv[1], sys.argv[2:]
rel_t = "bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py"
T = type(sys)("the_tests"); T.__file__ = str(REPO / rel_t)
exec(compile((HERE / "repaired" / rel_t).read_text(), str(REPO / rel_t), "exec"), T.__dict__)
rel = "bench/tools/cy_actuator_2026-11-03.py"
T.ACT = HERE / "repaired" / rel if which == "repaired" else REPO / rel
raw = lambda fx: getattr(fx, "__wrapped__", None) or fx._get_wrapped_function()
print("actuator:", T.ACT.relative_to(REPO))
C = T.TestG6TheOrchestratorDecidesWithinItsBounds
failed = 0
for name in names:
    base, _, pid = name.partition("[")
    fn = getattr(C, base)
    params = {}
    marks = getattr(fn, "pytestmark", [])
    for m in marks:          # 1 parametrize mark: pick the case whose id matches
        if m.name == "parametrize":
            argnames = [a.strip() for a in m.args[0].split(",")]
            ids = m.kwargs.get("ids")
            for i, vals in enumerate(m.args[1]):
                vals = vals if len(argnames) > 1 else (vals,)
                case = ids[i] if ids else "-".join(map(str, vals))
                if not pid or case == pid.rstrip("]") or str(i) == pid.rstrip("]"):
                    params = dict(zip(argnames, vals)); break
    mp = pytest.MonkeyPatch()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        try:
            A = raw(T.A)(); sim = raw(T.sim)(); inst = C()
            play = raw(C.play)(inst, A, sim, tmp)
            kw = {"A": A, "sim": sim, "play": play, "monkeypatch": mp, "tmp_path": tmp, **params}
            fn(inst, **{k: kw[k] for k in list(inspect.signature(fn).parameters)[1:]})
            print("PASSED", name)
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print("FAILED", name, type(exc).__name__, str(exc)[:200])
        finally:
            mp.undo()
print(f"{len(names) - failed} passed, {failed} failed")
