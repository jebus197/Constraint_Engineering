# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6041a8a7d59e45f1363e8c5da5e643b4195915c89b7f26218e452eade3b39c42
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Over every archived answer: (1) which honest answers the substance test refuses today, (2) how many
late answers without a finding it refuses, (3) how often the stall markers, old and proposed, stand
in an answer that is no broken stream.     usage: python3 -B qa_c_archive_counts.py   (project folder)"""
import collections, json, pathlib, re, sys
ROOT = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from experiment_11_orchestrator import verdict_is_substantive, stalled_mid_stream, _STALL_MARKERS
from statsmodels.stats.proportion import proportion_confint
NEW = ("the response above may be incomplete", "response was produced. try again")
def wilson(k, n):
    if not n:
        return f"{k} of {n}"
    lo, hi = proportion_confint(k, n, method="wilson")
    return f"{k} of {n} = {k / n:.4f}, Wilson [{lo:.4f}, {hi:.4f}]"
n = collections.Counter()
refused, marked = [], []
for f in sorted((ROOT / "bench/logs").glob("*/r[0-9]*_*.json")):
    try:
        j = json.loads(f.read_text(encoding="utf-8"))
    except ValueError:
        continue
    if not isinstance(j, dict) or not isinstance(j.get("response"), str):
        continue
    text, meta = j["response"], (j.get("metadata") or {})
    who = "stand-in" if str(j.get("model_label", "")).endswith("-SIM") else "real"
    rnd = meta.get("round", j.get("round"))
    if not isinstance(rnd, int):
        m = re.match(r"r(\d+)_", f.name)
        rnd = int(m.group(1)) if m else -1
    count = meta.get("findings_count", j.get("findings_count"))
    route = "backup" if (j.get("decomposed") or meta.get("decomposed")) else "first"
    n[who, "answers"] += 1
    why = verdict_is_substantive(text)
    low = text.lower()
    for mk in (*_STALL_MARKERS, *NEW):
        if mk in low:
            n[who, "marker", mk] += 1
            marked.append((who, mk, f.parent.name[:44], f.name, len(text), low.rfind(mk) - len(low)))
    if why:
        n[who, "refused"] += 1
        if who == "stand-in":
            refused.append((route, rnd, f.parent.name[:44], f.name, why, text.strip()[:260].replace("\n", " | ")))
    if rnd >= 3 and count == 0:
        n[who, "late, no finding"] += 1
        n[who, "late, no finding, refused"] += bool(why)
        n[who, "late, no finding, under 800 chars"] += len(text.strip()) < 800
print("answers:", {w: n[w, "answers"] for w in ("stand-in", "real")})
print("\n== the stand-in answers the substance test refuses today")
for r in refused:
    print(f"  {r[0]:6s} route, round {r[1]}, {r[2]}/{r[3]}: {r[4]}\n      {r[5]!r}")
print("\n== answers of round index 3 or later in which the reader found nothing (findings_count 0)")
for w in ("stand-in", "real"):
    print(f"  {w}: refused today {wilson(n[w, 'late, no finding, refused'], n[w, 'late, no finding'])}; "
          f"under 800 chars: {n[w, 'late, no finding, under 800 chars']}")
print("\n== stall markers standing in an archived answer (old 6, then the 2 proposed)")
for mk in (*_STALL_MARKERS, *NEW):
    print(f"  {mk!r:46s} stand-in {n['stand-in', 'marker', mk]:3d}   real {n['real', 'marker', mk]:3d}")
for m in marked[:30]:
    print("    ", m)
