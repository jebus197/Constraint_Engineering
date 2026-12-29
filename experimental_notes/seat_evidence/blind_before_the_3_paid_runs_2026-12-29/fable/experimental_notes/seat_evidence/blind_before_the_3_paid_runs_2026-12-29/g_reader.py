# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 901f6912de04138f9b202c5f364f0c30e220374e375b721c047c270894d921e2
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""G / B(a): reviewer-style answers through parse_findings with the scale of the 3 runs wired."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_scratch_shadow")
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import bench.reference_runner_v3 as rr
import bench.runner_core as core
import bench.experiment_11_orchestrator as orch
from bench.ordinal_gate import read_level, counted_severity, worked_out
cfg = rr.RunnerConfig.from_json(str(ROOT / "bench/exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json"))
rr.wire_module_mirrors(cfg)
print("unstated counts as", core._SEVERITY["unstated"], "| cut", rr.CRITICAL_SEVERITY_THRESHOLD)
print("--- read_level / counted_severity on engineering")
for w in ["7", "0.7", "0.7 (7-8 high)", "7-8 high", "high", "HIGH", "8/10", "8 of 10", "1", "1.0", "1 (no effect)", "10", "0.9", "9",
          "critical", "CRITICAL", "medium", "moderate", "low", "minor", "very minor", "safety", "regulatory", "0.4 (4-6 moderate)",
          "4", "5", "6", "3", "2", "0.5", "0.69", "0.3", "0.0", "0", "CVSS 7.5", "Grade 3", "high (0.4)", "moderate (7)", "0.4 - but high if used",
          "0.4, raised from 0.2", "0.2 (2-3 very minor to minor)", "2-3", "7.5", "11", "70%", "0,7", ".7", "seven", "level 4", "4-6", "9-10",
          "0.7/1.0", "0.70", "7 (AIAG-VDA FMEA)", "8 (AIAG-VDA FMEA severity 1-10)", "not critical", "non-critical", "sub-critical", "High-ish", "N/A", ""]:
    print(f"  {w!r:44} read_level={read_level(w,'engineering')!s:38} counted={counted_severity(w,'engineering')}")

print("--- module identity")
print("  rr.parse_findings from", rr.parse_findings.__module__, "| rr.count_severities_by from", rr.count_severities_by.__module__)
print("  in sys.modules:", [m for m in sys.modules if m.endswith("runner_core") or m.endswith("experiment_11_orchestrator") or m.endswith("ordinal_gate") or m.endswith("immune_agents") or m.endswith("falsifier_verify") or m.endswith("cost_ledger")])
rc = sys.modules[rr.parse_findings.__module__]
print("  unstated in the runner's own copy:", rc._SEVERITY["unstated"], "| in bench.runner_core:", core._SEVERITY["unstated"], "| same object:", rc is core)
