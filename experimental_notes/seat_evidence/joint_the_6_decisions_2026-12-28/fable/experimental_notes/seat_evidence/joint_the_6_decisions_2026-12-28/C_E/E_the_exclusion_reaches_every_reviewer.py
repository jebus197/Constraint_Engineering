# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4d0129a908c2c8af641ac85810166b75e81cf2385c4b55afb882c96e60300b1a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable` (fork C_E), question E(a). Does every reviewer's composed system prompt carry, beside the
new order to file every defect, the sentence that keeps remarks naming no defect OUT of the findings?
Composer only; the runner is not imported; nothing is started.

    python3 -B E_the_exclusion_reaches_every_reviewer.py
"""
import os, sys, tempfile, pathlib
os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.mkdtemp(prefix="fable_CE_shadow_")
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from bench.cdsfl_registry.composer import COMPOSER_MODEL_MAP, compose, _render_universal_minimal

FILE_ALL = "Every defect you have seen is filed"
KEEP_OUT = "Observations that name no defect (style, naming, micro-optimisation that does not affect correctness) MUST NOT be emitted as findings"
bad = 0
texts = {"reduced form": _render_universal_minimal()}
for model in sorted(set(COMPOSER_MODEL_MAP.values())):
    for domain in ("software", "physics", "biology"):
        try:
            texts[f"{model} / {domain}"] = compose(task_domain=domain, model=model).rendered_text
        except Exception as exc:                                    # noqa: BLE001
            print(f"   {model} / {domain}: not composed ({type(exc).__name__}: {str(exc)[:80]})")
for name, text in texts.items():
    flat = " ".join(text.split())
    a, b = FILE_ALL in flat, KEEP_OUT in flat
    bad += a and not b
    print(f"   {name}: file every defect {a} | remarks that name no defect kept out {b}")
print(f"prompts that order filing every defect WITHOUT the sentence that keeps remarks out: {bad} of {len(texts)}")
if bad:
    print("FALSIFIED")
