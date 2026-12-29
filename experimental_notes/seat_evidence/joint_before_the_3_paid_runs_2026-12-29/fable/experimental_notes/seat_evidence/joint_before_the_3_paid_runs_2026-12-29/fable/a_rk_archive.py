# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b1aee6c7f10f44cdbc991d7f6460aae7b63f338aa4474e8e28486a6e2a8c3467
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Over every stored answer: the passages whose sum of R_k the present reader calls wrong or doubtful although ANOTHER statement of R_k in the same
passage reproduces from the inputs as read; and those that hold a difference written as a name that ends in R_k."""
import collections, json, multiprocessing, os, pathlib, re, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT), str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26")]
import reference_runner_v3 as rr
from registers import answers


def recomputed(read):
    R, q, S, nu = read["R_old"], read["q"], read["S_k"], read["nu_eff"]
    if None in (R, q, S, nu):
        return None
    det = R * (1 - q) / (1 - q * R) if abs(1 - q * R) > 1e-12 else R
    base = S * det + (1 - S) * R
    return max(0.0, min(1.0, base * (1 - nu) + nu))


def judged(path):
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    out = []
    for s in rr._extract_corroboration_sections(d["response"] or ""):
        status, stated, again = rr._validate_rk_computation(s)
        text = re.sub(r'[{}$]', '', re.sub(r'\\n(?!u)', '\n', s))
        all_stated = list(rr._rk_stated(rr._RK_RE_R_FINAL_LABEL, text))
        right = recomputed(rr._rk_sum(s))
        other = [(st, val) for st, val in all_stated if right is not None and abs(val - right) <= 0.01]
        delta = bool(re.search(r'[Δ∆δ]\s*R_?k\s*[=≈:]', text))
        out.append((d["model_label"], pathlib.Path(path).parent.name, status, stated, right, len(all_stated), bool(other), delta,
                    [text[max(0, st - 60):st + 30].replace("\n", " / ") for st, _ in all_stated][-3:]))
    return out


if __name__ == "__main__":
    with multiprocessing.Pool(2) as pool:
        rows = [r for some in pool.imap_unordered(judged, answers(), 40) for r in some]
    print("passages:", len(rows), dict(collections.Counter(r[2] for r in rows)))
    called = [r for r in rows if r[2] in ("FAIL", "WARN")]
    with_other = [r for r in called if r[6]]
    print("called wrong or doubtful:", len(called), "- of them with another statement of R_k that reproduces:", len(with_other))
    print("   by reviewer:", dict(collections.Counter(r[0] for r in with_other)))
    for r in with_other[:14]:
        print("   ", r[0], r[1][:44], r[2], "read", r[3], "right", round(r[4], 4), "|", " || ".join(r[8]))
    d = [r for r in rows if r[7]]
    print("passages with a difference written with a name ending in R_k:", len(d), dict(collections.Counter(r[2] for r in d)))
    for r in [x for x in d if x[2] in ("FAIL", "WARN")][:6]:
        print("   ", r[0], r[1][:44], r[2], "read", r[3], "right", r[4], "|", " || ".join(r[8]))
    several = [r for r in rows if r[5] > 1]
    print("passages with more than 1 statement of R_k:", len(several), dict(collections.Counter(r[2] for r in several)))
