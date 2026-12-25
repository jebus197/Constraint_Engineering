# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1125027c75f662c0a97d5b14609aa10b0b075e0e989b9b27156965bc2fa4bcd0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION D: the system text of each of the 6 stand-ins under `install`, compared line by line
with CC2's. Is anything still cut, reduced or replaced for a seat?  Nothing is dispatched.
"""
import difflib, hashlib, os, sys, pathlib
os.environ.setdefault("CDSFL_UNDER_PYTEST", "1")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
from bench.tools import sim_dispatch_shim as S
R, composer = S.R, S.composer
SEATS = ("CC2", "Fable", "ChatGPT", "Gemini", "Codex", "DeepSeek")

def texts(pattern="cdsfl", domain="statistics"):
    return {s: R._compose_for_model(s, pattern, domain) for s in SEATS}

before = texts()
originals = S.install(timeout=5)
try:
    during = texts()
    styles = {s: (composer.COMPOSER_MODEL_MAP.get(s), ) for s in SEATS}
    for s in SEATS:
        key = composer.COMPOSER_MODEL_MAP.get(s) or composer.COMPOSER_MODEL_MAP.get(s.lower())
        form = composer.PHENOTYPE_TRANSFORMS.get(key)
        print(f"{s:9s} map->{key!s:14s} style={getattr(form,'format_style',None)!s:10s} "
              f"spec_chars={getattr(form,'spec_chars',None)} bound={getattr(form,'max_directive_chars',None)}")
finally:
    S.restore(originals)
after = texts()
ref = during["CC2"].rendered_text.splitlines()
for s in SEATS:
    t = during[s].rendered_text
    d = [l for l in difflib.unified_diff(ref, t.splitlines(), lineterm="", n=0) if l[:1] in "+-" and l[:3] not in ("+++", "---")]
    gone = [l for l in d if l.startswith("-")]
    new = [l for l in d if l.startswith("+")]
    print(f"{s:9s} before {len(before[s].rendered_text):6d} | under install {len(t):6d} | after restore {len(after[s].rendered_text):6d}"
          f" | 'truncated' in it: {'truncated for model capacity' in t} | lines of CC2's text not in it: {len(gone)}, lines only in it: {len(new)}"
          f" | sha {hashlib.sha256(t.encode()).hexdigest()[:12]}")
    for l in (gone[:3] + new[:3]):
        print("      ", l[:150])
