# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0c8b61f6c43b6deb16b17222558673d02198f053636b763b2525cfdd4e717af8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""fork_A: burst_mode was moved from "off" to "auto" in the waiting files on 2026-12-27. Does "auto" fire for
their targets? If it fires, burst_planner.phase_convergence_overrides REPLACES typed stop settings
(consecutive_rounds_required 3 -> 2, gamma_telemetry_only_until 20 -> 2). Real functions, real tables."""
import json, os, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
assert os.environ.get("CDSFL_SHADOW_LOG_DIR")
import bench.reference_runner_v3 as rr
from bench.burst_planner import should_burst, phase_convergence_overrides, OVERHEAD_CHARS, CHARS_PER_TOKEN, RESPONSE_RESERVE_TOKENS

rosters = {"5 seats (exp50-53, d9_multi_model_panel)": ["CC2", "Codex", "Gemini", "DeepSeek", "ChatGPT"],
           "d9_single_model_with_agents": ["CC2"], "d11_seat_contrast": ["Codex", "ChatGPT"]}
print("MODEL_SPECS L:", {m: rr.MODEL_SPECS.get(m, {}).get("L") for m in rosters["5 seats (exp50-53, d9_multi_model_panel)"]})
print("D_decay:", {m: getattr(rr.INITIAL_FINGERPRINTS.get(m), "D_decay", None) for m in rosters["5 seats (exp50-53, d9_multi_model_panel)"]})
def threshold(models):
    lo, hi = 0, 50_000_000
    if not should_burst(hi, 0, rr.MODEL_SPECS, rr.INITIAL_FINGERPRINTS, sorted(models))[0]:
        return None
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if should_burst(mid, 0, rr.MODEL_SPECS, rr.INITIAL_FINGERPRINTS, sorted(models))[0]: hi = mid
        else: lo = mid
    return hi
for label, models in rosters.items():
    t = threshold(models)
    print(f"{label}: burst fires from {t:,} characters of target on" if t else f"{label}: burst never fires",
          "|", should_burst(t, 0, rr.MODEL_SPECS, rr.INITIAL_FINGERPRINTS, sorted(models))[1][:110] if t else "")
engine = len((REPO / "bench/cdsfl_registry/engine.py").read_text(encoding="utf-8"))
for label, models in rosters.items():
    print(f"exp56 target engine.py, {engine:,} characters, {label}: fires =",
          should_burst(engine, 0, rr.MODEL_SPECS, rr.INITIAL_FINGERPRINTS, sorted(models))[0])
print("what a firing burst would replace:", phase_convergence_overrides(0))
