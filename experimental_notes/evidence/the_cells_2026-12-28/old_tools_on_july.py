"""Could the specialist tools of July tell a faulty sentence from its correction? (exams 48 and 49)

Every tool that the domain names is given the accused sentence and the sentence the repair puts in its place, for each
finding that carries both. A sound tool turns down the 1st and accepts the 2nd. usage: old_tools_on_july.py"""
import collections
import glob
import json
import os
import re
import sys
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_FALSIFIER_SECONDARY", "0")
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import bench.immune_agents as cells  # noqa: E402
from scipy.stats import binomtest  # noqa: E402
from statsmodels.stats.proportion import proportion_confint  # noqa: E402

RUNS = {"exp48_chemistry_exam_live_20260729T044134Z": "chemistry", "exp49_engineering_exam_live_20260729T062320Z": "engineering"}
PAIR = re.compile(r"<{3,}\s*SEARCH(.*?)\n\s*={3,}\s*(?:REPLACE)?\s*\n?(.*?)(?:\n?\s*>{3,}|\Z)", re.S)
manifest = cells._load_tool_manifest()


def clean(text):
    return re.sub(r"^\s*(?:/\S+\.md)\s*\n", "", re.sub(r"^\s*SEARCH\s*\n", "", text)).strip()


jobs = []
for run, domain in RUNS.items():
    report = json.loads(Path(glob.glob(f"{ROOT}/bench/logs/{run}/*_report.json")[0]).read_text())
    config = tomllib.loads((ROOT / f"bench/cdsfl_registry/domains/immune/{domain}.toml").read_text())
    named = dict.fromkeys(tool for tools in config["immune"]["verification_tools"].values() for tool in tools)
    tools = [t for t in named if t not in ("wolfram", "deepseek_formal") and not manifest[t].get("delegate")
             and not manifest[t].get("needs_file")]
    for cid, entry in report["registry"]["entries"].items():
        if pair := PAIR.search(entry.get("proposed_fix") or ""):
            jobs += [((run, cid), tool, clean(pair[1]), clean(pair[2])) for tool in tools]


def ask(job):
    finding, tool, faulty, right = job
    verify = getattr(cells, manifest[tool]["verifier"])
    return finding, tool, verify(faulty).verdict, verify(right).verdict


with ThreadPoolExecutor(3) as pool:
    rows = list(pool.map(ask, jobs))
findings = {f for f, *_ in rows}
sound = {f for f, _, a, b in rows if (a, b) == ("REJECTED", "CONFIRMED")}
turned = {f for f, _, a, b in rows if (a, b) == ("CONFIRMED", "REJECTED")}
print(len(findings), "findings carry the faulty sentence and its correction;", len(rows), "questions to", len({t for _, t, *_ in rows}), "tools")
for said, some in (("told apart by some tool", sound), ("judged the wrong way round by some tool", turned)):
    k, n = len(some), len(findings)
    a, b = binomtest(k, n).proportion_ci(method="exact"), proportion_confint(k, n, method="beta")
    print(f"{said}: {k} of {n}, exact 95 % interval [{a.low:.3f}, {a.high:.3f}] by scipy, [{b[0]:.3f}, {b[1]:.3f}] by statsmodels")
print(collections.Counter((t, a, b) for _, t, a, b in rows if a != b or a != "UNCERTAIN"))
