# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 22d8e5f298d762d2f11762b2e7a68e72af6cd8644c9e3d0b592edb446334708c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QF8b. The tests of the growth sentence that need no git history, CALLED 1 BY 1 (no pytest
run) against the repaired `scripts/task_list_burndown_2026-09-11.py`, and the 3 recorded
breaks of the group "the list's growth, said in words" replayed on a copy: each must still
fail the test the record names."""
import importlib.util
import json
import pathlib
import shutil
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qf_common as Q

before = Q.real_digests()
T = Q.REPO / "bench" / "tests" / "test_task_list_burndown_2026-09-11.py"
spec = importlib.util.spec_from_file_location("qf_t_burndown", T)
tm = importlib.util.module_from_spec(spec); sys.modules["qf_t_burndown"] = tm
spec.loader.exec_module(tm)
cls = next(c for n, c in vars(tm).items() if isinstance(c, type)
           and hasattr(c, "test_a_growing_list_is_told_from_a_shrinking_one"))
fn = cls.test_a_growing_list_is_told_from_a_shrinking_one
cases = [m.args[1] for m in fn.pytestmark if m.name == "parametrize"][0]


def run(tool_path, name):
    mod = Q.load_closer(tool_path, name)
    out = []
    for c in cases:
        try:
            fn(cls(), mod, *c)
            out.append("passed")
        except AssertionError:
            out.append("FAILED")
        except Exception as exc:                               # noqa: BLE001
            out.append(f"ERROR {type(exc).__name__}")
    return out


real = Q.REPO / "scripts" / "task_list_burndown_2026-09-11.py"
got = run(real, "qf_bd_real")
print(f"1. test_a_growing_list_is_told_from_a_shrinking_one, {len(cases)} cases, repaired program: {got}")
bad = got != ["passed"] * len(cases)
group = json.loads((Q.REPO / "experimental_notes" / "data" / "deliberate_breaks_2026-12-23.json")
                   .read_text(encoding="utf-8"))["the list's growth, said in words"]
src = real.read_text(encoding="utf-8")
caught = 0
for n, (_f, what, old, new, _sel) in enumerate(c for c in group["cases"] if "burndown" in c[0]):
    assert src.count(old) == 1, f"anchor {n} found {src.count(old)} times"
    d = pathlib.Path(tempfile.mkdtemp(prefix="qf_fable_bb_"))
    try:
        p = d / "burndown_broken.py"
        p.write_text(src.replace(old, new), encoding="utf-8")
        res = run(p, f"qf_bd_broken_{n}")
    finally:
        shutil.rmtree(d, ignore_errors=True)
    caught += "FAILED" in res
    print(f"   break {n + 1} ({what}): {res}")
n_breaks = sum("burndown" in c[0] for c in group["cases"])
print(f"2. recorded breaks in this program that the test still catches: {caught} of {n_breaks}")
bad = bad or caught != n_breaks
Q.guard(before)
if bad:
    print("FALSIFIED"); raise SystemExit(1)
print("NOT FALSIFIED")
