# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a544d5e885d2e90c2efd1ada5db73c7fb6ff7d971679c16cc2b6d568c15eb5a2
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Sums of R_k as I write them and as other reviewers do, in forms that neither the test file nor stated_risks.py holds.
Every "right" sum is right by exact fractions; a right sum that is called FAIL or WARN is the grave case, a wrong one that passes the next."""
import os, sys, pathlib
from fractions import Fraction as F
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
import reference_runner_v3 as rr

R, e, d, p, S, nb, nf = F(50, 100), F(80, 100), F(70, 100), F(60, 100), F(75, 100), F(2, 100), F(12, 100)
q = e * d * p
det = R * (1 - q) / (1 - q * R)
base = S * det + (1 - S) * R
nu = 1 - (1 - nb) * (1 - (1 - S) * nf)
rk = base * (1 - nu) + nu
v = dict(R="0.50", e="0.80", d="0.70", p="0.60", S="0.75", nb="0.02", nf="0.12", q=f"{float(q):.4f}", det=f"{float(det):.4f}",
         base=f"{float(base):.4f}", nu=f"{float(nu):.4f}", n1=f"{float(1 - nu):.4f}", rk=f"{float(rk):.4f}", off=f"{float(rk) + 0.10:.4f}",
         dR=f"{float(R - rk):.4f}")
HEAD = "R_old = {R}, η = {e}, d = {d}, p = {p} → q = {q}\nS_k = {S}, ν_eff = {nu}\n"
RIGHT = {
    "the difference named ΔR_k behind it": HEAD + "R_k = {base} × {n1} + {nu} = {rk}\nΔR_k = {dR}",
    "the difference named ΔR_k, signed": HEAD + "R_k = {rk} (ΔR_k = −{dR})",
    "the earlier value after 'previously'": HEAD + "R_k = {rk}. Previously R_k = 0.6100.",
    "the earlier value, 'round 0 gave'": HEAD + "Corrected: R_k = {rk} (round 0 gave R_k = 0.6100 in error).",
    "the earlier value, 'was' in front": "In round 0 I stated R_k = 0.6100; that was my slip.\n" + HEAD + "R_k = {rk}",
    "the earlier value, 'not ... as I wrote'": HEAD + "R_k = {rk}, not R_k = 0.6100 as I wrote.",
    "the earlier value, 'instead of'": HEAD + "R_k = {rk} instead of R_k = 0.6100.",
    "the earlier value, 'formerly'": HEAD + "R_k = {rk} (formerly R_k = 0.6100).",
    "the earlier value, 'corrected from'": HEAD + "R_k = {rk}, corrected from R_k = 0.6100.",
    "eta_int with c_ext above 0, q not written": "R_old = {R}, η_int = 0.95, c_ext = 0.40, ν_k = 0.60 → η_combined = 0.95 × (1 − 0.40 × 0.40) = 0.798\n"
        "d = {d}, p = {p}, S_k = {S}, ν_eff = {nu}\nR_k = {rk3}",
    "a p-value before the inputs, q not written": "The binomial test gives p = 0.0004 for the fault.\nR_old = {R}, η = {e}, d = {d}, p = {p}, S_k = {S}, ν_eff = {nu}\nR_k = {rk}",
    "the formulas first, with a middle dot behind a bracket": "R_base = S_k·R_det + (1 − S_k)·R_old = {S}·{det} + 0.25·{R} = {base}\n" + HEAD + "R_k = {rk}",
    "my own layout, arrows and 3 phases": "R_old = {R} (prior), η = {e}, d = {d}, p = {p} → q = {q}\nR_det = {R} × (1 − {q}) / (1 − {q} × {R}) = {det}\n"
        "S_k = {S} → R_base = {S} × {det} + 0.25 × {R} = {base}\nν_b = {nb}, ν_f = {nf} → ν_eff = 1 − 0.98 × (1 − 0.25 × {nf}) = {nu}\nR_k = {base} × (1 − {nu}) + {nu} = {rk}",
    "nu first in the last line": HEAD + "R_k = ν_eff + (1 − ν_eff)·R_base = {nu} + {n1} × {base} = {rk}",
    "1 minus a product": HEAD + "R_k = 1 − (1 − R_base)(1 − ν_eff) = 1 − (1 − {base}) × {n1} = {rk}",
    "implied product with brackets": HEAD + "R_k = {base}({n1}) + {nu} = {rk}",
    "a tuple of inputs, q written": "(R_old, η, d, p) = ({R}, {e}, {d}, {p}); q = {q}; S_k = {S}; ν_eff = {nu}\nR_k = {rk}",
    "a head, then a rounded result": HEAD + "R_k ≈ 0.45",
    "the result with its comparison": HEAD + "R_k = {rk} < 0.5, so the finding stays open",
    "R_old as the R_k of the round before": "R_old = R_k(round 0) = {R}, η = {e}, d = {d}, p = {p}, S_k = {S}, ν_eff = {nu}\nR_k = {rk}",
    "a sentence": "Starting from R_old = {R}, with η = {e}, d = {d} and p = {p}, I get q = {q}. With S_k = {S} and ν_eff = {nu} the result is R_k = {rk}.",
    "the result first, the inputs after": "R_k = {rk}\nfrom R_old = {R}, η = {e}, d = {d}, p = {p}, S_k = {S}, ν_eff = {nu}",
    "numbered steps": "1. R_old = {R}\n2. q = η·d·p = {e}·{d}·{p} = {q}\n3. R_det = {det}\n4. S_k = {S}, R_base = {base}\n5. ν_eff = {nu}\n6. R_k = {rk}",
    "a code fence with python names": "```\nR_old = {R}\neta = {e}\nd = {d}\np = {p}\nq = eta * d * p  # = {q}\nS_k = {S}\nnu_eff = {nu}\nR_k = R_base * (1 - nu_eff) + nu_eff  # = {rk}\n```",
    "per cent": "R_old = 50%, η = 80%, d = 70%, p = 60%, S_k = 75%, ν_eff = 5.4%\nR_k = 45.5%",
    "the threshold S* in front": "S* = 0.08 < S_k = {S}. R_old = {R}, η = {e}, d = {d}, p = {p}, ν_eff = {nu}\nR_k = {rk}",
    "wrapped over 2 lines at the plus": HEAD + "R_k = {base} × {n1}\n      + {nu} = {rk}",
    "R_k(i) per class": HEAD + "R_k(logic) = {rk}",
}
v["rk3"] = None
e3 = F(798, 1000); q3 = e3 * d * p; det3 = R * (1 - q3) / (1 - q3 * R); base3 = S * det3 + (1 - S) * R
v["rk3"] = f"{float(base3 * (1 - nu) + nu):.4f}"
if __name__ == "__main__":
    bad = []
    print("RIGHT SUMS (wanted: PASS; SKIP costs the release only; FAIL or WARN is a false remark)")
    for name, text in RIGHT.items():
        s = text.format(**v)
        status, stated, again = rr._validate_rk_computation(s)
        flag = "" if status in ("PASS", "SKIP") else "   <-- A RIGHT SUM CALLED " + status
        print(f"  {status:4} stated={stated} recomputed={again}  {name}{flag}")
        if flag:
            bad.append((name, status, rr._rk_sum(s)))
    print("\nWRONG SUMS, 0.10 too high (wanted: FAIL, or SKIP where an input is missing; PASS or WARN lets a wrong sum release its finding)")
    wrong_pass = []
    for name, text in RIGHT.items():
        if "{rk}" not in text:
            continue
        s = text.format(**{**v, "rk": v["off"]})
        status, stated, again = rr._validate_rk_computation(s)
        flag = "   <-- A WRONG SUM PASSES" if status in ("PASS", "WARN") else ""
        print(f"  {status:4} stated={stated} recomputed={again}  {name}{flag}")
        if flag:
            wrong_pass.append((name, status))
    print(f"\nright sums called wrong: {len(bad)} of {len(RIGHT)}")
    for name, status, read in bad:
        print("   ", status, name, {k: (round(x, 4) if x is not None else None) for k, x in read.items()})
    print(f"wrong sums that pass: {len(wrong_pass)}", wrong_pass)
