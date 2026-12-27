# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 99eb2eec2f2943b6a57b36aad281024d2a14668f93828ce540f629a36065fd3f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question B: 1 finding, its repair A credited, then another repair B, then A sent again with the
same answer of its trial. Prints the tristate and the risk of the class after each pass, and
FALSIFIED when A, once credited, lowers the risk a 2nd time. Uses the helpers of the test file."""
import contextlib, importlib.util, io, os, pathlib, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/opus_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
spec = importlib.util.spec_from_file_location(
    "rk_tests", ROOT / "bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
reg, carry = T._mk_registry([1]), {}
[entry] = reg.entries.values()
entry["status"] = "CONFIRMED"
A = entry["proposed_fix"]
B = A.replace("==== REPLACE", "==== REPLACE\n# the 2nd repair")
said = []
for text in (A, B, A):
    entry["proposed_fix"] = text
    T.clear_stale_resolution_stamps(entry)
    entry["fix_efficacy"] = {"outcome": T.CURED}
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        T._evaluate_sk_for_findings(reg, T.TARGET_SRC, "toy_target.py", baseline=T._BASELINE,
                                    round_idx=len(said), rk_carry=carry)
    said.append((entry["sk_result"]["tristate"], round(carry[1], 3)))
print("A, B, A:", said)
if said[2][1] < said[1][1]:
    print("FALSIFIED: repair A, credited in pass 1, lowers the risk again in pass 3")
