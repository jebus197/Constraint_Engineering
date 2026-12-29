# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b6b66ab57b31cc7df905dc86551917415028c8450f7780c6e1ff9f4ed6fbcade
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 21e1ebfbc1e4ca941aae726c0d7bad88919b32f134e0fe2f34f9dffd089649fb
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""H(a): what the instruction text of a reviewer says about exams, planted faults and their number."""
import os, sys, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import bench.reference_runner_v3 as rr
cfg = rr.RunnerConfig.from_json(str(ROOT / "bench/exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json"))
rr.wire_module_mirrors(cfg)
hints = r"(?i)\b(?:\d+\s*/\s*\d+ detection|planted[- ](?:set|defects?|false)|planted_false|answer key|scoring key|exam\b|seeded|zero-plant|control run|ground[- ]truth)"
total = 0
for who in ("CC2", "Fable", "Codex", "Gemini", "DeepSeek", "ChatGPT"):
    for domain in ("cs_software", "physics", "biology"):
        text = rr._compose_for_model(who, "four_layer", domain).rendered_text
        found = [m.group() for m in re.finditer(hints, text)]
        n66 = [text[max(0, m.start() - 110):m.end() + 60].replace("\n", " ") for m in re.finditer(r"\d+\s*/\s*\d+ detection", text)]
        total += bool(n66)
        if who == "CC2":
            print(f"{who} {domain}: {len(text)} chars | words that speak of an exam: {len(found)} | {sorted(set(f.lower() for f in found))}")
            for q in n66:
                print("    THE NUMBER:", q)
print(f"\ninstruction texts that name the number of planted faults of an earlier exam: {total} of 18")
for name in ("_what_to_file", ):
    print(name, "->", getattr(rr, name)("prose")[:600].replace("\n", " | "))
assert not total, "FALSIFIED: the instruction of every reviewer names how many faults an earlier exam had planted, and how many were found"
