# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9ffbef33ee1ac777e6d889443fad70ce5fd3d17b16146cd0005ae61ee104a378
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION D, 2nd look: with line breaks and runs of blanks set aside, does a seat's text under
`install` hold other WORDS than CC2's?  Prints every stretch of words that differs."""
import difflib, os, sys, pathlib
os.environ.setdefault("CDSFL_UNDER_PYTEST", "1")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
from bench.tools import sim_dispatch_shim as S
R = S.R
originals = S.install(timeout=5)
try:
    t = {s: R._compose_for_model(s, "cdsfl", "statistics").rendered_text.split()
         for s in ("CC2", "ChatGPT", "Codex", "DeepSeek")}
finally:
    S.restore(originals)
for s in ("ChatGPT", "Codex", "DeepSeek"):
    sm = difflib.SequenceMatcher(None, t["CC2"], t[s], autojunk=False)
    ops = [o for o in sm.get_opcodes() if o[0] != "equal"]
    print(f"{s}: {len(t['CC2'])} words in CC2's, {len(t[s])} in its own, {len(ops)} stretch(es) differ")
    for tag, a, b, c, d in ops[:12]:
        print(f"   {tag:8s} CC2: {' '.join(t['CC2'][a:b])[:110]!r}  ->  {s}: {' '.join(t[s][c:d])[:150]!r}")
