# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e9a24b93c89b6e96778c941f671c29e564e1b53aac7c268dca69b17d51f61670
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A (b): the stored passages that hold a sum, by the forms that my made-up sums showed to be misread or not judged."""
import collections, json, multiprocessing, os, pathlib, pickle, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow_joint")
sys.path[:0] = [str(ROOT), str(ROOT / "bench"), str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26")]
import reference_runner_v3 as rr
from registers import answers

def judged(path):
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    return [(d["model_label"], pathlib.Path(path).name, rr._validate_rk_computation(s), rr._rk_sum(s), s)
            for s in rr._extract_corroboration_sections(d["response"] or "")]

if __name__ == "__main__":
    with multiprocessing.Pool(3) as pool:
        rows = [r for some in pool.imap_unordered(judged, answers(), 40) for r in some]
    pickle.dump(rows, open("/tmp/cc2_shadow_joint/rows.pkl", "wb"))
    print(len(rows), collections.Counter(r[2][0] for r in rows))
    forms = {
        "a word behind 1 minus": r"=\s*1(?:\.0+)?\s*[-−–]\s*[^\W\d_][^\W\d_]+",
        "= 0.xx = yy %": r"=\s*0?\.\d+\s*=\s*\d+(?:\.\d+)?\s*\\?%",
        r"\text{old}": r"R_\{?\\(?:text|mathrm|rm)",
        "R_{k-1}": r"R_\{?\(?k\s*[-−–]\s*1",
        "a tilde for equals": r"R_?k\s*~\s*0?\.\d",
        "crossed out": r"~~",
        "R_0 or R_1": r"\bR_?[01]\s*[=:]",
        "a table across": r"\|\s*R_\{?old\}?\s*\|\s*(?:η|eta)",
    }
    for name, pat in forms.items():
        hit = [r for r in rows if re.search(pat, r[4])]
        print(f"{name:28} {len(hit):4}", dict(collections.Counter(r[2][0] for r in hit)))
        for r in [h for h in hit if h[2][0] in ("FAIL", "WARN")][:4]:
            m = re.search(pat, r[4]); print("      ", r[0], r[2], repr(r[4][max(0, m.start() - 60):m.end() + 60]))
