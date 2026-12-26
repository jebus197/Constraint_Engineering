# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1aad186f58238e7f85cb53742ddd0c28e263f9051706075d54389e91e453bd5d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D: what does each of the 6 stand-ins get as its composed text, with `install` in
force, against CC2's? Runs the real shim and runner; dispatches nothing (install only patches)."""
import difflib, os, pathlib, sys
os.environ.setdefault("CDSFL_UNDER_PYTEST", "1")
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
from bench.tools import sim_dispatch_shim as S
R = S.R
seats = ("CC2", "Fable", "ChatGPT", "Gemini", "Codex", "DeepSeek")
def texts():
    return {s: R._compose_for_model(s, "cdsfl", "statistics").rendered_text for s in seats}
before = texts()
orig = S.install(timeout=5)
try:
    during = texts()
finally:
    S.restore(orig)
after = texts()
ref = during["CC2"]
for s in seats:
    t = during[s]
    sm = difflib.SequenceMatcher(None, ref, t, autojunk=False)
    print(f"{s:9s} before {len(before[s]):6d} during {len(t):6d} after {len(after[s]):6d} | "
          f"same as CC2's: {t == ref} | similarity {sm.ratio():.4f} | "
          f"'truncated' in it: {'truncated for model capacity' in t} | "
          f"'## ' headers: {t.count(chr(10) + '## ')} | 'Layer 2': {'Layer 2' in t} 'Layer 3': {'Layer 3' in t} "
          f"'Layer 4': {'Layer 4' in t} | 'Example' lines: {t.count('Example')}")
print("restore gave back the bounds:", after == before)
