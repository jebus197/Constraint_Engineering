# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 65a73ff2a2217080cf1c03ecfd1868f30b4e05046e009f92a77fce16c09e5097
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question B: a checkpoint written by the tree I had stores `sk_credited` as 1 hash (a string).

`[*entry.get("sk_credited", ()), _text]` then takes that string apart letter by letter, so the
repair it named is credited again when it comes back. Played: repair A is credited, the entry
is turned into what the tree I had wrote (1 string), then repair B, then A again, each CURES.
Prints the risk after each step; FALSIFIED where A is credited a 2nd time. No run is started.
    python3 <this file>
"""
import contextlib, importlib.util, io, os, pathlib, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/opus_last/shadow")
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
spec = importlib.util.spec_from_file_location("t_rk", ROOT / "bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py")
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
from bench.reference_runner_v3 import _evaluate_sk_for_findings, clear_stale_resolution_stamps  # noqa: E402

for as_had in (False, True):
    reg, carry = T._mk_registry([1]), {}
    [entry] = reg.entries.values()
    entry["status"], first = "CONFIRMED", entry["proposed_fix"]
    risk = []
    for step, fix in enumerate((first, first + "\n", first)):
        clear_stale_resolution_stamps(entry)
        entry["proposed_fix"], entry["fix_efficacy"] = fix, {"outcome": T.CURED}
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            _evaluate_sk_for_findings(reg, T.TARGET_SRC, "toy_target.py", baseline=T._BASELINE,
                                      round_idx=step, rk_carry=carry)
        risk.append(round(carry[1], 3))
        if as_had and step == 0:
            entry["sk_credited"] = entry["sk_credited"][0]       # what the tree I had wrote
    print(("checkpoint of the tree I had" if as_had else "written by this tree     "),
          "risk after A, B, A:", risk, "| sk_credited holds", len(entry["sk_credited"]), "items")
    if as_had and risk[2] < risk[1]:
        print("FALSIFIED: repair A is credited a 2nd time after a resume from such a checkpoint")
