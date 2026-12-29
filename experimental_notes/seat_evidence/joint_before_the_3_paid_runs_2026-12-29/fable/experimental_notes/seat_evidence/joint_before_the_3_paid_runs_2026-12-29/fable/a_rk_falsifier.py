# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: fedfe3aa26a73348cf70eeabf0f071533693363cdf0ff903372908d0b218a2c8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER for the reader of the stated R_k. It imports the real runner and the real test module, and calls the 2 tests of
test_severity_proof_2026-09-07.py that hold the sums, case by case (no pytest runner). With `--dispatched` the reader of the dispatched
runner is put in its place (the copy named as 2nd argument), with `--fault N` the deliberate fault N of the list of breaks."""
import importlib.util, json, math, os, pathlib, re, sys, typing
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT), str(ROOT / "bench/tests")]
spec = importlib.util.spec_from_file_location("t", ROOT / "bench/tests/test_severity_proof_2026-09-07.py")
t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
R = t.R


def put(text):
    ns = {"re": re, "math": math, **{n: getattr(typing, n) for n in ("Dict", "List", "Optional", "Tuple")}}
    exec(text[text.index("def _rk_label("):text.index("def _extract_corroboration_sections(")], ns)
    for name in ("_validate_rk_computation", "_rk_sum"):
        setattr(R, name, ns[name])


what = "the repaired reader"
if "--dispatched" in sys.argv:
    put(pathlib.Path(sys.argv[sys.argv.index("--dispatched") + 1]).read_text()); what = "the dispatched reader"
if "--fault" in sys.argv:
    n = int(sys.argv[sys.argv.index("--fault") + 1])
    case = json.loads((ROOT / "experimental_notes/data/deliberate_breaks_2026-12-23.json").read_text())[
        "a sum is right where 1 result that its author asserts reproduces"]["cases"][n]
    src = (ROOT / case[0]).read_text(); assert src.count(case[2]) == 1
    put(src.replace(case[2], case[3])); what = f"the deliberate fault '{case[1]}'"
red = []
for f in (t.test_a_right_sum_passes_however_it_is_written, t.test_a_wrong_sum_is_still_called_wrong_and_an_unstated_input_is_not_held_against_it):
    cases = next(m for m in f.pytestmark if m.name == "parametrize").args[1]
    for c in cases:
        try:
            f(*c)
        except AssertionError as e:
            red.append((f.__name__[:40], str(c[0])[:60].replace("\n", " / "), str(e)[:110]))
    print(f"{f.__name__}: {len(cases)} cases")
print(what, "-", "all green" if not red else f"{len(red)} RED")
for r in red:
    print("   ", r)
assert not red, "FALSIFIED"
