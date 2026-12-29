"""The calculations of the specialist, done again without a model (`bench/checked_calculation.py`).

`comparisons.json` holds what the free Claude model wrote down for 75 findings of the exams of July and for 56 findings on
2 made-up texts, 28 right and 28 wrong; the harness's half, which decides, is played here once more. On 28 December 2026 the
model was Opus 5.5 at its normal level, on 29 December Opus 5.6 at its normal and at its highest level. Of the last form,
which the runner uses, 1 question more belongs to it: before a finding is turned down its comparisons are looked at again.
C0033 of exam 49 stays turned down: it calls the 13.09 of the text wrong because the bound is 13.091, which rounds to it.
The made-up texts lie in made_up_physics/ and made_up_biology/, each with its findings, its key and a program that proves
the key. Whoever wrote a text did not see the calculator, and the model did not see the key.
usage: comparisons_again.py   (July's texts are looked for in the folder CDSFL_TARGETS by their fingerprints)"""
import collections
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT, HERE = Path(__file__).resolve().parents[3], Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from bench import checked_calculation  # noqa: E402
from scipy.stats import binomtest  # noqa: E402
from statsmodels.stats.proportion import proportion_confint  # noqa: E402

data = json.loads((HERE / "comparisons.json").read_text(encoding="utf-8"))
store = Path(os.environ.get("CDSFL_TARGETS", "/nowhere"))
store = store if store.is_dir() else Path(f"{store}.away")
texts = {hashlib.sha256(p.read_bytes()).hexdigest()[:8]: p for p in store.glob("*.md")} if store.is_dir() else {}


def share(k, n):
    a, b = binomtest(k, n).proportion_ci(method="wilson"), proportion_confint(k, n, method="wilson")
    assert abs(a.low - b[0]) + abs(a.high - b[1]) < 1e-9, "scipy and statsmodels differ"
    return f"{k} of {n} [{a.low:.3f}, {a.high:.3f}]"


words = {(part["text"], finding): check["finding_text"] for part in data.values()
         for finding, check in zip(part["findings"], part["checks"], strict=True) if "finding_text" in check}
for name, part in data.items():
    part["checks"] = [{"finding_text": words[part["text"], f], **c} for f, c in zip(part["findings"], part["checks"], strict=True)]
    path = HERE / part["text"] if "/" in part["text"] else texts.get(part["text"])
    if path:
        verdicts = [v["verdict"] for v in checked_calculation.judge_all(part["checks"], path.read_text(encoding="utf-8"))]
        moved = sum(a != b for a, b in zip(verdicts, part["verdicts"], strict=True))
        print(f"{name}: calculated again, {moved} of {len(verdicts)} verdicts differ from those of {part['date']}")
    else:
        verdicts = part["verdicts"]
        print(f"{name}: the text is not on this machine, so these are the verdicts of {part['date']}")
    rows = collections.Counter(zip(part["truth"], verdicts, strict=True))
    for truth in dict.fromkeys(part["truth"]):
        n = sum(v for (t, _), v in rows.items() if t == truth)
        print(f"   {truth}: " + "; ".join(f"{word} {share(rows[truth, word], n)}" for word in ("CONFIRMED", "REJECTED", "UNCERTAIN")))
