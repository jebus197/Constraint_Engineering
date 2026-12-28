# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c423de0538b1e4dccbc511a05b62f51a6fcfd7f34a2279af6288cf21e664b3dc
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat cc2, question D(b): what a reviewer's failed whole question turns into, on the runner itself.
Stand-ins for every call; nothing leaves the machine."""
import os, sys, tempfile, types, pathlib
os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.mkdtemp(prefix="cc2_shadow_")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "bench"))
from bench import reference_runner_v3 as rr
for whole in (True, False):
    asked, parts = [], []
    def answers(mc, prompt, system, **_):
        asked.append(mc.api)
        if mc.api == "claude_cli":
            raise TimeoutError("900 s used")
        return "NO FINDINGS: read from the first line to the last.", 0.1
    rr.dispatch_to_model = answers
    rr._multiturn_fallback = lambda mc, *a, **k: parts.append(mc.label) or None
    rr._ASK_WHOLE["enabled"] = whole
    cc2 = rr.ModelConfig(label="CC2", model_id="opus", api="claude_cli", role="player_manager",
                         system_prompt_path="", secondary_api="openrouter",
                         secondary_model_id="anthropic/claude-opus-4.7")
    mgr = types.SimpleNamespace(config=types.SimpleNamespace(pre_decompose_models=set()))
    out = rr._dispatch_single_model(cc2, mgr, "Q" * 50_000, "", "", 0, "cdsfl", "cs_software",
                                    pathlib.Path(tempfile.mkdtemp()))
    print(f"ask_whole={whole}: routes asked {asked}, asked in parts {parts}, "
          f"findings {len(out[0])}, secondary use recorded {len(rr._secondary_route_usage)}")
