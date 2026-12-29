# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f95c61ee5985f06d4f0d1091baae6a0766067544e14f2267d0cfc55d6ab88b97
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""H(b): load the 3 settings through RunnerConfig and hold their statements against the tree."""
import os, sys, json, dataclasses
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_scratch_shadow")
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import bench.reference_runner_v3 as rr
names = {f.name for f in dataclasses.fields(rr.RunnerConfig)}
for p in ("bench/exp53_configs/53_control_zero_restart_2026-12-27.json",
          "bench/exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json",
          "bench/exp51_configs/51_biology_exam_live_redesigned_2026-09-10.json"):
    raw = json.loads((ROOT / p).read_text())
    unknown = sorted(k for k in raw if not k.startswith("_") and k not in names)
    print("==", p)
    print("  keys RunnerConfig does not declare:", unknown)
    try:
        cfg = rr.RunnerConfig.from_json(str(ROOT / p))
    except Exception as e:
        print("  from_json RAISED", type(e).__name__, str(e)[:300]); continue
    typed = {k: v for k, v in raw.items() if not k.startswith("_")}
    lost = {k: (v, getattr(cfg, k, "<<none>>")) for k, v in typed.items()
            if k in names and json.dumps(getattr(cfg, k), default=str, sort_keys=True) != json.dumps(v, default=str, sort_keys=True)}
    print("  typed keys whose value in cfg differs:", {k: (str(a)[:60], str(b)[:60]) for k, (a, b) in lost.items()})
    m = rr.wire_module_mirrors(cfg)
    print("  mirrors:", {k: (str(v)[:90]) for k, v in m.items()})
    print("  scale:", rr._SEVERITY_SCALE, "| threshold", rr.CRITICAL_SEVERITY_THRESHOLD)
    print("  head:", rr._severity_head())
    print("  severity_lines:", rr._severity_lines(True)[:400])
