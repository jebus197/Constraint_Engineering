# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 64e8559c132674516de73569a4cf4409ef0807605885fa7e00b4aaa917469949
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D(a): with `install` in force, which words of CC2's composed text does each other
stand-in NOT receive? Word multisets, so joining lines (presentation) costs nothing and only lost
or changed words count. Runs the real shim and composer; dispatches nothing."""
import collections, os, pathlib, re, sys
os.environ.setdefault("CDSFL_UNDER_PYTEST", "1")
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
from bench.tools import sim_dispatch_shim as S
R = S.R
orig = S.install(timeout=5)
try:
    t = {s: R._compose_for_model(s, "cdsfl", "statistics").rendered_text
         for s in ("CC2", "ChatGPT", "Gemini", "Codex", "DeepSeek")}
finally:
    S.restore(orig)
words = lambda x: collections.Counter(re.findall(r"[A-Za-z0-9_§'-]+", x))
ref = words(t["CC2"])
for s in ("ChatGPT", "Gemini", "Codex", "DeepSeek"):
    w = words(t[s])
    lost, extra = ref - w, w - ref
    print(f"{s}: words of CC2's text it lacks {sum(lost.values())} (of {sum(ref.values())}); "
          f"words it has that CC2 lacks {sum(extra.values())}")
    print("   lacks, most common:", lost.most_common(12))
    print("   has extra:", extra.most_common(8))
# Where in the text are the lost words? Show 3 sentences of CC2's text that DeepSeek lacks verbatim.
flat = lambda x: re.sub(r"\s+", " ", x)
ds = flat(t["DeepSeek"])
gone = [s for s in re.split(r"(?<=[.!?])\s+", flat(t["CC2"])) if len(s) > 40 and s not in ds]
print(f"sentences of CC2's text (>40 chars) not found verbatim in DeepSeek's: {len(gone)}")
for s in gone[:6]:
    print("   -", s[:200])
