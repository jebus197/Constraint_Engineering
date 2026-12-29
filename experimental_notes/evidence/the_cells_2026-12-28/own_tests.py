"""How many findings came with a runnable test of their author's own, for each reviewer, in the paid runs since exp43 and in
the orchestrator run. The stored first answers are read with today's reader. usage: own_tests.py"""
import collections
import contextlib
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from bench.runner_core import parse_findings  # noqa: E402
from scipy.stats import binomtest  # noqa: E402
from statsmodels.stats.proportion import proportion_confint  # noqa: E402

RUNS = ("exp43_macrophage_locationkey_live_20260719T014326Z", "exp44_evidence_locationkey_live_20260727T002705Z",
        "exp45_memory_statistics_live_20260727T225640Z", "exp46_stage6_locationkey_live_20260728T103151Z",
        "exp47_divergence_locationkey_live_20260728T230026Z", "exp48_chemistry_exam_live_20260729T044134Z",
        "exp49_engineering_exam_live_20260729T062320Z", "exp53_control_zero_live_20260729T222431Z",
        "exp53_control_zero_live_20260801T005649Z", "orchestrator_sim_20261225T234012Z")
count = collections.Counter()
for run in RUNS:
    kind = "a prose text" if run.startswith(("exp48", "exp49", "exp53")) else "code"
    for path in sorted((ROOT / "bench/logs" / run).glob("r[0-9]*_*.json")):
        try:
            answer = json.loads(path.read_text())
        except ValueError:
            continue
        if isinstance(answer, dict) and isinstance(answer.get("response"), str) and answer.get("model_label"):
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                found = parse_findings(answer["model_label"], 0, answer["response"])
            for f in found:
                count[kind, answer["model_label"], bool((f.falsifier_code or "").strip())] += 1
for kind in ("a prose text", "code"):
    for who in sorted({k[1] for k in count if k[0] == kind}):
        k = count[kind, who, True]
        n = k + count[kind, who, False]
        a, b = binomtest(k, n).proportion_ci(method="wilson"), proportion_confint(k, n, method="wilson")
        assert abs(a.low - b[0]) + abs(a.high - b[1]) < 1e-9
        print(f"{kind:13} {who:14} {k:4} of {n:4} findings with a runnable test of their own, {k / n:.3f} [{a.low:.3f}, {a.high:.3f}]")
