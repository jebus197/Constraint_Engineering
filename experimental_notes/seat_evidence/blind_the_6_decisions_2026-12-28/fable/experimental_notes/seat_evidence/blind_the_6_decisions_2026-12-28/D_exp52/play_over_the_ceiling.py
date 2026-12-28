# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 69a89db26126936a546a2358274c87fd61d1b93dc26e3afd678ef3ad3797ec24
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D(a)/(b): a whole question longer than a reviewer's static ceiling L, with ask_whole on.

The REAL dispatch_to_model is called, and it refuses before it starts anything: its 1st statement compares
the size with L. So that nothing can start if that were ever not so, multiprocessing.Process is closed here.
"""
import multiprocessing, os, pathlib, sys, tempfile, types

SCRATCH = pathlib.Path(tempfile.mkdtemp(prefix="D_exp52_L_"))
os.environ["CDSFL_SHADOW_LOG_DIR"] = str(SCRATCH / "shadow")
REPO = pathlib.Path(__file__).resolve().parents[4]
for p in (str(REPO / "bench"), str(REPO)):
    sys.path.insert(0, p)


def closed(*a, **k):
    raise AssertionError("a process was about to start")


multiprocessing.Process = closed
from bench import reference_runner_v3 as rr

parts = []
rr._multiturn_fallback = lambda mc, *a, **k: parts.append(mc.label) or ("in parts", 0.1)
nobody = types.SimpleNamespace(config=types.SimpleNamespace(pre_decompose_models=set()))
who = rr.ModelConfig(label="ChatGPT", model_id="first", api="a", role="participant", system_prompt_path="",
                     secondary_api="b", secondary_model_id="second")
SYSTEM = {"A": 78_210, "D": 90_759}                       # counts.txt line 10, ChatGPT
QUESTION = 250_000                                        # between 245,241 (cell D) and 257,790 (cell A)
for whole in (True, False):
    rr._ASK_WHOLE["enabled"] = whole
    for cell, n in SYSTEM.items():
        rr._persistent_empty_flags.clear()
        parts.clear()
        # the composed instructions are replaced by a text of the cell's measured length
        rr._apply_directive_omission = lambda text, n=n: "S" * n
        try:
            found, text = rr._dispatch_single_model(who, nobody, "Q" * QUESTION, "", "", 5, "cdsfl",
                                                    "cs_software", pathlib.Path(tempfile.mkdtemp(dir=SCRATCH)))
        except AssertionError as e:
            found, text = None, f"NOT REFUSED BY THE CEILING: {e}"
        print(f"ask_whole={whole}, cell {cell}: in parts={parts}, answer={text[:74]!r}, "
              f"persistent_empty_flags={len(rr._persistent_empty_flags)}")
