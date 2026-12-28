# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c13b88d739b50d3168f1902f4bab8f0ae2e5c83c666dae5f937847d4d9d63261
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable` (fork C_E), question E(b). A reviewer asked whole (`ask_whole`) whose call fails:
what the runner makes of it. Stand-ins for every call; nothing leaves the machine, nothing is started.

    python3 -B E_a_failed_whole_call.py
"""
import os, sys, tempfile, types, pathlib
os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.mkdtemp(prefix="fable_CE_shadow_")
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "bench"))
from bench import reference_runner_v3 as rr

def play(whole, backup_answers, has_backup=True):
    asked, parts = [], []
    def answers(mc, prompt, system, **_):
        asked.append(mc.api)
        if mc.api == "claude_cli" or not backup_answers:
            raise TimeoutError("900 s used")
        return "NO FINDINGS: read from the first line to the last, and nothing in it is wrong.", 0.1
    rr.dispatch_to_model = answers
    rr._multiturn_fallback = lambda mc, *a, **k: parts.append(mc.label) or None
    rr._ASK_WHOLE["enabled"] = whole
    rr._secondary_route_usage.clear(); rr._persistent_empty_flags.clear()
    cc2 = rr.ModelConfig(label="CC2", model_id="opus", api="claude_cli", role="player_manager",
                         system_prompt_path="",
                         secondary_api="openrouter" if has_backup else None,
                         secondary_model_id="anthropic/claude-opus-4.7" if has_backup else None)
    mgr = types.SimpleNamespace(config=types.SimpleNamespace(pre_decompose_models=set()))
    found, text = rr._dispatch_single_model(cc2, mgr, "Q" * 50_000, "", "", 3, "cdsfl", "cs_software",
                                            pathlib.Path(tempfile.mkdtemp()))
    return asked, parts, found, text

print("1. ask_whole, the whole call fails, the backup answers")
asked, parts, found, text = play(True, True)
print(f"   routes asked {asked} | asked in parts {parts} | reply is a failure mark: {text.startswith('__DISPATCH_FAILED__:')}"
      f" | backup use recorded {len(rr._secondary_route_usage)} | no-answer flags {len(rr._persistent_empty_flags)}")

print("2. ask_whole, the whole call fails, the backup fails too")
asked, parts, found, text = play(True, False)
flags = [dict(round=f["round"], model=f["model"], secondary_attempted=f["secondary_attempted"]) for f in rr._persistent_empty_flags]
print(f"   routes asked {asked} | asked in parts {parts} | findings {len(found)} | reply {text[:60]!r}")
print(f"   no-answer flags {flags}")
failed_text = text

print("3. ask_whole, the whole call fails, the reviewer has no backup")
asked, parts, found, text = play(True, False, has_backup=False)
print(f"   routes asked {asked} | asked in parts {parts} | reply {text[:45]!r} | no-answer flags {len(rr._persistent_empty_flags)}")

print("4. without ask_whole, the same failure: the retry in parts comes first")
asked, parts, found, text = play(False, False)
print(f"   routes asked {asked} | asked in parts {parts}")

print("5. the round: what _dispatch_round_star keeps of such a reply, and whether the run goes on")
good = "FINDING 1 ... " + "x" * 80
for name, replies in (("4 of 5 answered", {"Codex": good, "Gemini": good, "DeepSeek": good, "ChatGPT": good, "CC2": failed_text}),
                      ("1 of 5 answered", {"Codex": good, **{m: failed_text for m in ("Gemini", "DeepSeek", "ChatGPT", "CC2")}}),
                      ("0 of 5 answered", {m: failed_text for m in ("Codex", "Gemini", "DeepSeek", "ChatGPT", "CC2")})):
    responses = {l: t for l, t in replies.items() if t and not t.startswith("__DISPATCH_FAILED__:")}   # line 14906-14907
    print(f"   {name}: _safety_check -> {rr._safety_check(dict(responses))!r} (None = the round goes on; anything else ends the run)")

print("6. the quiet window of the stricter gate when a reviewer is missing in the round (K = 3, 5 declared)")
for live in (5, 4, 3, 1, 0, None):
    print(f"   live {live}: rounds without a new critical finding needed = {rr.required_quiet_run(3, 5, live)}")
counts = {"Codex": [2, 1, 0, 0], "Gemini": [1, 0, 0, 0], "DeepSeek": [0, 0, 0, 0], "ChatGPT": [1, 1, 0, 0], "CC2": [3, 0, 0, 0]}
answered = {"Codex", "Gemini", "DeepSeek", "ChatGPT"}
print("   live_seat_count over the seats that answered round index 3:",
      rr.live_seat_count(3, {m: c for m, c in counts.items() if m in answered}))
