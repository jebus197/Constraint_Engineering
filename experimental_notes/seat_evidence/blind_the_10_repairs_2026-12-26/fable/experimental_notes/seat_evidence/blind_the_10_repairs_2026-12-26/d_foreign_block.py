# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 303827630b1327b40d92688de90cb039594e2d1dbbd37318bd3d8743d90d9cf2
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""D(a): through the reader of the replies itself (`_parse_findings_core`), is a block that
stands under a line naming ANOTHER finding stored as part of a repair? On the archived replies
that my scan of joined blocks pointed at. Run: python3 <this file>"""
import json, re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import runner_core as RC
CASES = [("exp41_convergence_20260522T021030Z", "r11_cc2_"), ("exp41_convergence_20260522T021030Z", "r10_codex_"),
         ("exp40_admissibility_hardened_20260518T190104Z", "r1_deepseek_"),
         ("exp40_slice_records_20260518T160503Z", "r6_codex_")]
hits = 0
for run, start in CASES:
    for f in sorted((ROOT / "bench/logs").glob(f"{run}/{start}*.json")):
        d = json.loads(f.read_text(errors="replace"))
        text = d["response"]
        found = RC._parse_findings_core(d.get("model", start.split("_")[1]), int(start[1:start.index("_")]), text)
        for fd in found:
            fix = fd.proposed_fix or ""
            n = fix.count("<<<< ")
            if n < 2:
                continue
            # where do the stored blocks stand in the reply, and what stands between them
            olds = re.findall(r"<<<< (?:SEARCH [^\n]*|OLD)\n(.*?)\n====", fix, re.S)
            places = [text.find(o) for o in olds]
            for a, b, o in zip(places, places[1:], olds[1:]):
                between = text[a:b]
                tail = between[between.rfind(">>>>") + 4:between.rfind("<<<<")]
                line = " ".join(tail.split())[:170]
                other = [c for c in re.findall(r"C\d{4}", line) if c not in (fd.finding_id or "")]
                if other:
                    hits += 1
                    print(f"{run[-30:]} {f.name[:18]} finding {fd.finding_id!r} ({n} blocks stored)\n"
                          f"    the line before a later block of ITS repair: {line!r}")
print("blocks stored under a line that names another finding:", hits)
