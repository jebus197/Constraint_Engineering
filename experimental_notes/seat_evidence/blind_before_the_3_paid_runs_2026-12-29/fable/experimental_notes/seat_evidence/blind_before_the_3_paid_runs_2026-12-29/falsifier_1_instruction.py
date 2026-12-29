# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ff40e0df0872730d1628f25fcb017d663a6681b29e1170f06dac1eddc1e04aa0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# FALSIFIER: the instruction of a reviewer names the size of an earlier exam's planted set. Run from the root of the project.
import os, re, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_scratch_shadow")
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "bench")]
import bench.reference_runner_v3 as rr
rr.wire_module_mirrors(rr.RunnerConfig.from_json("bench/exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json"))
told = {(who, domain): re.findall(r"[^.\n]{0,40}\d+\s*/\s*\d+ detection", rr._compose_for_model(who, "four_layer", domain).rendered_text)
        for who in ("CC2", "Fable", "Codex", "Gemini", "DeepSeek", "ChatGPT") for domain in ("cs_software", "physics", "biology")}
n = sum(map(bool, told.values()))
print(f"{n} of {len(told)} instruction texts name it:", next((v[0] for v in told.values() if v), "none"))
assert n == 0, "FALSIFIED"
