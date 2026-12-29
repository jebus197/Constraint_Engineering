# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e9aa4327ef94b69470ebc37da51a5817415da0f0ec1b1eada7af5563d94284c4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The stored answers that the reader now drops whole ('files nothing'): what do they say?"""
import os, sys, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_scratch_shadow")
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import experiment_11_orchestrator as orch
names = ["exp41c_first_principles_20260522T194836Z/r0_cc2", "experiment_12/round2_gemini",
         "falsifier_matrix_2026-06-06_run1/r0_geminidecomposedr3", "falsifier_matrix_2026-06-06_run2/r0_geminidecomposedr1",
         "sim45_canary_20260901T145630Z_20260901T145632Z/r0_fable-sim"]
for n in names:
    hits = sorted((ROOT / "bench/logs").glob(n + "*"))
    for h in hits[:1]:
        raw = h.read_text(encoding="utf-8", errors="replace")
        try:
            d = json.loads(raw); text = d.get("response") or d.get("text") or d.get("content") or raw
        except ValueError:
            text = raw
        text = text if isinstance(text, str) else json.dumps(text)
        ms = [m.group() for m in orch._NOTHING_TO_FILE.finditer(text)]
        print("==", h.relative_to(ROOT), len(text), "chars | phrases:", ms[:4])
        print("   HEAD:", " ".join(text.split())[:420])
        print("   TAIL:", " ".join(text.split())[-300:])
