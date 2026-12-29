# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 89881d18fce1cf3b64b6af0e3033b81202a9eadd5946f4b32e27bc1b3a3986a2
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A (b): sums of the remaining risk R_k, right and wrong, in forms that test_severity_proof_2026-09-07.py does not hold.
A right sum called FAIL or WARN matters most, then a wrong sum that passes. The right value is worked out by exact fractions."""
import collections, os, pathlib, sys
from fractions import Fraction as F
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow_joint")
import reference_runner_v3 as rr


def values(R="0.50", e="0.90", d="0.85", p="0.80", S="0.90", nb="0.02", nf="0.10"):
    R_, e_, d_, p_, S_, nb_, nf_ = map(F, (R, e, d, p, S, nb, nf))
    q = e_ * d_ * p_
    det = R_ * (1 - q) / (1 - q * R_)
    base, nu = S_ * det + (1 - S_) * R_, 1 - (1 - nb_) * (1 - (1 - S_) * nf_)
    rk = base * (1 - nu) + nu
    f = lambda x, n=3: f"{float(x):.{n}f}"
    return dict(R=R, e=e, d=d, p=p, S=S, nb=nb, nf=nf, q=f(q), det=f(det), base=f(base), nu=f(nu, 4), nu3=f(nu), rk=f(rk), oneq=f(1 - q),
                onenu=f(1 - nu, 4), oneS=f(1 - S_, 2), qR=f(q * R_), den=f(1 - q * R_), num=f(R_ * (1 - q)), pc=f(100 * rk, 1), dR=f(R_ - rk),
                rk2=f(rk, 2), rk4=f(rk, 4), a=f(S_ * det, 4), b=f((1 - S_) * R_, 4)), float(rk)


WAYS = {
 # as I write them
 "cc2, 1 line of prose": "R_old = {R} (prior), η = {e}, d = {d}, p = {p}, so q = {q}; S_k = {S}, ν_eff = {nu}. R_det = {det}, R_base = {base}, R_k = {rk}.",
 "cc2, a chain by arrows": "R_old {R} → q = {e}·{d}·{p} = {q} → R_det = {num}/{den} = {det} → R_base = {S}·{det} + {oneS}·{R} = {base} → R_k = {rk}\nR_old={R}; S_k={S}; ν_eff={nu}",
 "cc2, a code block": "```\nR_old  = {R}\neta    = {e}\nd      = {d}\np      = {p}\nq      = {q}\nR_det  = {R}*(1-{q})/(1-{q}*{R}) = {det}\nS_k    = {S}\nnu_b   = {nb}\nnu_f   = {nf}\nnu_eff = 1-(1-{nb})*(1-{oneS}*{nf}) = {nu}\nR_base = {S}*{det}+{oneS}*{R} = {base}\nR_k    = {base}*(1-{nu})+{nu} = {rk}\n```",
 "cc2, printed by its program": "R_old=0.5 eta=0.9 d=0.85 p=0.8 q=0.612 S_k=0.9 nu_b=0.02 nu_f=0.1 nu_eff={nu}\nR_det={det} R_base={base} R_k={rk}",
 "a remark behind the result": "R_old = {R}, η = {e}, d = {d}, p = {p}, S_k = {S}, ν_eff = {nu}\nR_k = {rk} (below the 0.50 I began with; 3 more passes would bring 0.12)",
 "result in words": "R_old = {R}, η = {e}, d = {d}, p = {p}, S_k = {S}, ν_eff = {nu}. The remaining risk is R_k = {base}·{onenu} + {nu} = {rk}, so the fix is worth making.",
 "defined, then given": "η (novelty) = {e}; d (domain factor) = {d}; p (detection) = {p}; R_old (prior risk) = {R}; S_k (fix success) = {S}; ν_eff (re-injection) = {nu}; R_k (remaining risk) = {rk}",
 "approx sign": "R_old ≈ {R}, η ≈ {e}, d ≈ {d}, p ≈ {p}, S_k ≈ {S}, ν_eff ≈ {nu}, R_k ≈ {rk}",
 "a tilde": "R_old ~ {R}, η ~ {e}, d ~ {d}, p ~ {p}, S_k ~ {S}, ν_eff ~ {nu}, R_k ~ {rk}",
 "percent result": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}\nR_k = {base}×{onenu} + {nu} = {rk} = {pc} %",
 "p for the test, q in front": "q = η·d·p = {q} (η={e}, d={d}, p={p})\nR_old={R}\nS_k={S}\nν_eff={nu}\nR_k={rk}",
 "q defined with its value first": "R_old={R}. q={q} from η={e}, d={d}, p={p}. S_k={S}. ν_eff={nu}. R_k={rk}.",
 # the others
 "Gemini, bullets with stars": "*   **R_old**: {R}\n*   **η**: {e}\n*   **d**: {d}\n*   **p**: {p}\n*   **q** = η·d·p = {q}\n*   **S_k**: {S}\n*   **ν_eff**: {nu}\n*   **R_k** = {rk}",
 "Gemini, TeX with text": "$R_{{\\text{{old}}}} = {R}$, $\\eta = {e}$, $d = {d}$, $p = {p}$, $S_k = {S}$, $\\nu_{{\\text{{eff}}}} = {nu}$, $R_k = {rk}$",
 "ChatGPT, steps by number": "1. R_old = {R}\n2. η = {e}, d = {d}, p = {p}\n3. q = {q}\n4. R_det = {det}\n5. S_k = {S}\n6. R_base = {base}\n7. ν_eff = {nu}\n8. R_k = {rk}",
 "Codex, terse": "R_old={R}; eta={e}; d={d}; p={p}; q={q}; R_det={det}; S_k={S}; R_base={base}; nu_eff={nu}; R_k={rk}",
 "DeepSeek, words round it": "Prior R_old = {R}. Novelty η = {e} since nothing in the registry matches; domain d = {d}; detection p = {p}. Thus q = {e} × {d} × {p} = {q}. Detection: R_det = {R}×(1−{q})/(1−{q}×{R}) = {num}/{den} = {det}. With S_k = {S}: R_base = {S}×{det} + {oneS}×{R} = {a} + {b} = {base}. With ν_eff = {nu}: R_k = {base}×(1−{nu}) + {nu} = {rk}.",
 "a break inside the sum": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}\nR_k = {base} × (1 − {nu})\n    + {nu}\n    = {rk}",
 "break-even beside S_k": "R_old={R}, η={e}, d={d}, p={p}, ν_eff={nu}\nS_k = {S} (S* = 0.08; S_k > S*, so the fix pays)\nR_k = {rk}",
 "S_k with a comparison first": "Is S_k > S* = 0.08? Yes, S_k = {S}. R_old={R}, η={e}, d={d}, p={p}, ν_eff={nu}, R_k={rk}",
 "R_k below R_old": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}; R_k = {rk} < R_old = {R}",
 "R_old - R_k": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}; R_k={rk}; R_old − R_k = {dR}",
 "ratio": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}; R_k={rk}; R_k/R_old = 0.63",
 "2 decimals": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}; R_k={rk2}",
 "k as a number": "R_0={R}, η={e}, d={d}, p={p}, S_1={S}, ν_eff={nu}; R_1={rk}",
 "R_{k-1}": "R_{{k-1}} = {R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}; R_k={rk}",
 "R_{k−1}, TeX": "$R_{{k-1}} = {R}$, $\\eta={e}$, $d={d}$, $p={p}$, $S_k={S}$, $\\nu_{{eff}}={nu}$; $R_k={rk}$",
 "comma as point": "R_old=0,50, η=0,90, d=0,85, p=0,80, S_k=0,90, ν_eff=0,0298; R_k=0,321",
 "a leading point": "R_old=.50, η=.90, d=.85, p=.80, S_k=.90, ν_eff=.0298; R_k=.3213",
 "eta with its reason": "R_old={R}, η=1−0.10={e} (closest filed: C0003 at 0.10), d={d}, p={p}, S_k={S}, ν_eff={nu}, R_k={rk}",
 "eta after max": "R_old={R}, η = 1 − max(0.05, 0.10) = {e}, d={d}, p={p}, S_k={S}, ν_eff={nu}, R_k={rk}",
 "p of the text": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}, R_k={rk}. The text gives p = 0.029 for its test.",
 "p of the text in front": "The text gives p = 0.029 for its test. R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}, R_k={rk}",
 "d of the text in front": "With d = 0.25 mm the window is right. R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}, R_k={rk}",
 "q as a charge in front": "Its charge q = 0.62 C is right. R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}, R_k={rk}",
 "verdict before": "VERDICT: CONFIRM. R_old={R} → R_k={rk}: η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}",
 "R_k first, worked behind": "R_k = {rk}\nfrom R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}",
 "a table across": "| R_old | η | d | p | q | S_k | ν_eff | R_k |\n|---|---|---|---|---|---|---|---|\n| {R} | {e} | {d} | {p} | {q} | {S} | {nu} | {rk} |",
 "a table with 3 columns": "| Quantity | Value | Why |\n|---|---|---|\n| R_old | {R} | prior |\n| η | {e} | 0.10 like C0003 |\n| d | {d} | maths |\n| p | {p} | 1 test |\n| S_k | {S} | 9 of 10 |\n| ν_eff | {nu} | small |\n| R_k | {rk} | down from 0.50 |",
 "old value crossed out": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}, R_k = ~~0.150~~ {rk}",
 "bound": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}, R_k = {rk} ≥ ν_b = {nb}",
 "floor": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}, R_k = {rk} (floor ν_eff = {nu})",
 "S_k = A x E": "R_old={R}, η={e}, d={d}, p={p}, A = 1, E = {S}, S_k = A·E = {S}, ν_eff={nu}, R_k={rk}",
 "without a fix": "R_old={R}, η={e}, d={d}, p={p}, q={q}. No fix, so R_k = R_det = {det}",
 "nu_eff worked with Sk": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}\nν_eff = ν_b + (1−ν_b)(1−S_k)ν_f = {nb} + 0.98·{oneS}·{nf} = {nu}\nR_k={rk}",
 "R_k as max": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}, R_k = max({nu}, {rk}) = {rk}",
 "R_k = 1 - ...": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}, R_k = 1 − (1 − {base})(1 − {nu}) = {rk}",
}

if __name__ == "__main__":
    count = collections.Counter()
    v, right = values()
    for name, way in WAYS.items():
        s = way.format(**v)
        ok = rr._validate_rk_computation(s)
        wrongs = []
        for off in (0.03, 0.10, -0.10):
            w = {**v, "rk": f"{right + off:.3f}", "rk2": f"{right + off:.2f}", "det": v["det"] if "R_det = {det}" not in way[-20:] else f"{float(v['det']) + off:.3f}"}
            t = way.format(**w)
            wrongs.append(rr._validate_rk_computation(t)[0] if t != s else "-")
        count[ok[0]] += 1
        flag = "" if ok[0] == "PASS" else "  <<< RIGHT SUM" if ok[0] in ("FAIL", "WARN") else "  (not judged)"
        flag += "  <<< WRONG SUM PASSES" if "PASS" in wrongs else ""
        print(f"{ok[0]:4} {str(ok[1]):7} {ok[2] if ok[2] is None else round(ok[2], 4)!s:8} wrong by .03/.10/-.10: {'/'.join(wrongs):16} {name}{flag}")
        if ok[0] in ("FAIL", "WARN"):
            print("       read:", {k: (None if x is None else round(x, 4)) for k, x in rr._rk_sum(s).items()})
    print(dict(count), "right value", round(right, 4))
