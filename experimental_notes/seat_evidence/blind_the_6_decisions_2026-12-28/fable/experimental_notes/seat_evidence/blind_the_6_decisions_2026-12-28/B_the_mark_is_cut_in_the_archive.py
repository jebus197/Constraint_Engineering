# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 284e9275df4198fd363613356fbe8ab0815517eb821e817a027df8e2e10ba5fe
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, question B. `bench/immune_agents.py:3353` appends " [specialist:<tool>]" at the END of a
verdict's evidence; `bench/reference_runner_v3.py:22017` writes only evidence[:300] into
specialist_verdicts_r*.json; `bench/score_exam.pass_mark` recognises a specialist by that mark alone.
How many archived rows had the mark cut off? Reads the per-round records only; no answer key, no exam text.
Run: python3 -B experimental_notes/seat_evidence/blind_the_6_decisions_2026-12-28/B_the_mark_is_cut_in_the_archive.py
"""
import collections, json, pathlib
REPO = pathlib.Path(__file__).resolve().parents[3]
MARK = "[specialist:"
rows = []
for f in sorted((REPO / "bench" / "logs").rglob("specialist_verdicts_r*.json")):
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
    except ValueError:
        continue
    for r in d.get("verdicts", []):
        rows.append((f.parent.name.split("_")[0], r.get("tool_used") or "", r.get("verdict") or "",
                     r.get("evidence") or "", str(r.get("cell_type"))))
print(f"{len(rows)} rows of {len({r[0] for r in rows})} experiments")
marked_tools = collections.Counter(t for _, t, _, e, _ in rows if MARK in e)
print("tools that carry the mark somewhere:", dict(marked_tools))
full = [r for r in rows if len(r[3]) >= 300]
print(f"rows whose evidence fills all 300 characters: {len(full)}; of them with the mark still inside: "
      f"{sum(MARK in r[3] for r in full)}")
# a definitive verdict (not UNCERTAIN) of a tool that is marked elsewhere, 300 characters long, mark absent
cut = [r for r in full if MARK not in r[3] and r[1] in marked_tools and r[2] != "UNCERTAIN"]
kept = [r for r in rows if MARK in r[3]]
print(f"definitive verdicts of a specialist tool, 300 characters, NO mark: {len(cut)}")
print(f"verdicts WITH the mark: {len(kept)}")
print("by tool, cut:", dict(collections.Counter(r[1] for r in cut)))
print("by experiment, cut:", dict(collections.Counter(r[0] for r in cut)))
print("by verdict, cut:", dict(collections.Counter(r[2] for r in cut)))
# the other side: definitive, short, unmarked rows of the same tools (so a tool name alone does not tell)
short = [r for r in rows if MARK not in r[3] and len(r[3]) < 300 and r[1] in marked_tools and r[2] != "UNCERTAIN"]
print(f"definitive SHORT rows of those tools without the mark (another cell used the tool): {len(short)}")
part = [r for r in full if MARK not in r[3] and "[spec" in r[3][-14:] or r[3].endswith(("[", "[s", "[sp", "[spe", "[spec", "[speci", "[specia", "[special", "[speciali", "[specialis", "[specialist"))]
print(f"rows that END in a piece of the mark (the cut fell inside it): {len(part)}")
for r in part[:3]:
    print("   ...", repr(r[3][-60:]), "|", r[1], r[2])
n, k = len(cut) + len(kept), len(cut)
if n:
    import math
    z = 1.959964; p = k / n
    lo = (p + z*z/(2*n) - z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))) / (1 + z*z/n)
    hi = (p + z*z/(2*n) + z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))) / (1 + z*z/n)
    print(f"share of specialist verdicts whose mark the record lost: {k} of {n} = {p:.4f}, Wilson 95% [{lo:.4f}, {hi:.4f}]")
