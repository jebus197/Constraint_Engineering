# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d9a702d8916dc36d2102449ace395c1a5203900b31394c2481b1c9e80a5d7d1d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Every test function of the 3 repaired files that needs no fixture, called directly (no pytest run). usage: ... TREE"""
import importlib.util, inspect, pathlib, sys
TREE = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(TREE)); sys.dont_write_bytecode = True
import pytest  # noqa: E402
import collections
tally = collections.Counter()
for name in ("test_the_on_path_partition_binds_2026-11-29.py", "test_a_models_word_does_not_close_a_finding_2026-11-03.py",
             "test_a_declared_mode_is_reconciled_2026-10-18.py"):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_").replace(".py", ""), TREE / "bench/tests" / name)
    m = importlib.util.module_from_spec(spec); sys.modules[spec.name] = m; spec.loader.exec_module(m)
    todo = [(n, f) for n, f in vars(m).items() if n.startswith("test_") and inspect.isfunction(f)]
    for cn, c in vars(m).items():
        if cn.startswith("Test") and inspect.isclass(c):
            todo += [(f"{cn}.{n}", getattr(c(), n)) for n in vars(c) if n.startswith("test_")]
    for n, f in todo:
        params = [p for p in inspect.signature(f).parameters if p != "self"]
        if params or getattr(f, "pytestmark", None):
            tally["not called (fixture or parametrised)"] += 1; continue
        try:
            f(); tally["PASS"] += 1
        except AssertionError as e:
            tally["FAIL"] += 1; print(f"FAIL {name[:40]} {n}: {(str(e).splitlines() or [''])[0][:200]}")
        except pytest.skip.Exception as e:
            tally["SKIP"] += 1
        except Exception as e:  # noqa: BLE001
            tally["ERROR"] += 1; print(f"ERROR {name[:40]} {n}: {type(e).__name__}: {str(e)[:160]}")
print(dict(tally))
