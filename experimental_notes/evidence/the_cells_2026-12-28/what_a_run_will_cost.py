"""What 1 paid run of this batch will cost, estimated before the first of them.   python3 what_a_run_will_cost.py

A run costs more than the text that one can see: a tool loop sends the question again, and hidden reasoning is billed as answer.
So the visible text is priced from the archive, and the factor to the real cost comes from the 2 runs of July whose cost is on
record. KNOWN: that cost, the visible text then and now, and what GPT-5.5 costs at 2 levels, measured by others (Artificial
Analysis, 23 April 2026: the whole Index about $1,200 at medium; at xhigh 30 % less than Claude Opus 4.7 at max, about $4,800).
ASSUMED: that the services' default level of July was medium for both GPT models, that Codex 5.3 grows by the same factor, that
DeepSeek doubles, and that Gemini stays (it was asked at its highest level in July too). 4 characters are taken for 1 token."""
import collections
import glob
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PRICE = {"Codex": (1.75, 14), "ChatGPT": (5, 30), "Gemini": (2, 12), "DeepSeek": (0.66, 1.98)}  # $ a million tokens, 28 December 2026
RUNS = {"exp43_macrophage_locationkey_live_20260719T014326Z": (14, 35.30), "exp46_stage6_locationkey_live_20260728T103151Z": (6, 19.0)}


def visible(model, asked, answered):
    return (asked * PRICE[model][0] + answered * PRICE[model][1]) / 4e6


factors = []
for folder, (rounds, cost) in RUNS.items():
    seen, calls = 0.0, collections.Counter()
    for path in glob.glob(f"{ROOT}/bench/logs/{folder}/**/*.json", recursive=True):
        try:
            d = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(d, dict) and "total_chars_delivered" in d and d.get("model") in PRICE:
            seen += visible(d["model"], d["total_chars_delivered"] or 0, d.get("response_chars") or 0)
            calls[d["model"]] += 1
    factors.append(round(cost / rounds / (seen / max(calls.values())), 1))
    print(f"{folder[:5]}: ${cost:.2f} for {rounds} rounds, {factors[-1]} times its visible text")

grow = 4800 * 0.7 / 1200
GROW = {"Codex": grow, "ChatGPT": grow, "Gemini": 1.0, "DeepSeek": 2.0 * 1.5}  # over OpenRouter it is about half as dear again
print(f"GPT-5.5 at xhigh against medium: {grow:.2f} times the cost")
rounds_now = []
for (asked, answered), factor in itertools.product(((119000, 9000), (126000, 13000), (133000, 20000)), (min(factors), max(factors))):
    seen = sum(visible(m, asked, answered) for m in PRICE)
    # What grows with the level is the hidden part; it is split among the 4 by the price of an answer.
    hidden = {m: seen * (factor - 1) * PRICE[m][1] / sum(p[1] for p in PRICE.values()) for m in PRICE}
    rounds_now.append(seen + sum(hidden[m] * GROW[m] for m in PRICE))
    print(f"a question of {asked:,} characters, an answer of {answered:,}, factor {factor}: ${seen * factor:.2f} a round before, ${rounds_now[-1]:.2f} now")
low, high = min(rounds_now), max(rounds_now)
print(f"a round ${low:.1f} to ${high:.1f}; a run of 6 rounds ${6 * low:.0f} to ${6 * high:.0f}; of 16 rounds and 2 closing sweeps "
      f"${18 * low:.0f} to ${18 * high:.0f}; 3 runs ${18 * low:.0f} to ${54 * high:.0f}")
