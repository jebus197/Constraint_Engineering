# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9db06168212d73467aa15d4514fa74426a2c3f960254d18f915eafc4665540c1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question B. Every sentence of the composed instructions (6 reviewers x the 3 settings) that holds a word of an exam, a control or a key."""
import collections, os, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow_joint")
import bench.reference_runner_v3 as rr
WORDS = re.compile(r"\b(?:exams?|planted|seeded|plants?|controls?\s+(?:run|exam|text)|zero-plant|answer (?:key|file)s?|scoring key|ground[- ]truth|marked|"
                   r"detection (?:rate|figure)|recall|score[sd]?|twin|[A-Z]{2}-\d\d|\d+ ?/ ?\d+ (?:found|detect\w+|planted)|six|exp(?:eriment)? ?\d\d)\b", re.I)
found, texts = collections.defaultdict(set), 0
for f in ("exp53_configs/53_control_zero_restart_2026-12-27.json", "exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json",
          "exp51_configs/51_biology_exam_live_redesigned_2026-09-10.json"):
    cfg = rr.RunnerConfig.from_json(str(ROOT / "bench" / f)); rr.wire_module_mirrors(cfg)
    for who in ("CC2", "Fable", "Codex", "Gemini", "DeepSeek", "ChatGPT"):
        said = rr._compose_for_model(who, "four_layer", cfg.domain).rendered_text; texts += 1
        for line in said.splitlines():
            for m in WORDS.finditer(line):
                found[" ".join(line[max(0, m.start() - 70):m.end() + 70].split())].add(who)
print(f"{texts} composed instructions, {len(found)} different places")
for place, who in sorted(found.items(), key=lambda kv: kv[0]): print(f"  [{len(who)}] {place}")
