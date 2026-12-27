# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b4ac1fc4d8dc0b1a5cdee951f9fcc6f3d90f45adcc3880f8d4954af26f45f73f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question B(c): which stop rule reads the risk R_k? Scans the code (comments left out) of the 2
stop gates and their shared condition evaluator for any name that carries the risk or the S_k
result. Prints FALSIFIED if one does (then a held repair could keep a run from ending)."""
import inspect, os, re, sys, tempfile, pathlib
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="cc2_shadow_"))
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import reference_runner_v3 as rr
hit = False
for f in (rr._evaluate_gate_conditions, rr._check_state_convergence, rr._check_gamma_alt_convergence,
          rr.both_gates_agree):
    code = "\n".join(l.split("#")[0] for l in inspect.getsource(f).splitlines())
    names = sorted(set(re.findall(r"\b(?:R_k\w*|rk_\w+|R_new|R_old|sk_result|sk_\w+|residual_risk\w*)\b", code)))
    print(f"{f.__name__}: names that carry the risk: {names or 'none'}")
    hit |= bool(names)
if hit:
    print("FALSIFIED: a stop gate reads the risk")
