"""The instructions each reviewer is given, for 5 subjects: their length, and whether their end was cut off.
compose_sizes_before.txt holds what this printed before 28 December 2026: 18 of 30 were cut. usage: compose_sizes.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import bench.reference_runner_v3 as runner  # noqa: E402

for who in ("CC2", "Fable", "Codex", "Gemini", "DeepSeek", "ChatGPT"):
    for domain in ("cs_software", "physics", "biology", "engineering", "chemistry"):
        text = runner._compose_for_model(who, "four_layer", domain).rendered_text
        print(f"{who:9} {domain:12} {len(text):6} characters  " + (f"CUT: ...{text[-190:-84]!r}" if "truncated" in text[-400:] else "whole"))
