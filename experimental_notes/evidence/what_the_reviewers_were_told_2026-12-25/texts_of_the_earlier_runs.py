#!/usr/bin/env python3
"""How much of the CDSFL text did the reviewers of earlier simulated runs get?

PART 1. The 7 runs on bench/dm/_memory.py with pattern four_layer and domain statistics (30 August
to 8 September 2026). Their replies do not say, so the text is composed anew, by the composer and
from the directives of the commit each run stood on, taken out of git into a temporary folder.
PART 2. The runs since 28 October 2026, whose replies carry the length (`directive_chars`, which
counts the operational directives too).

It writes nothing into the project. RUN from its root:
python3 experimental_notes/evidence/what_the_reviewers_were_told_2026-12-25/texts_of_the_earlier_runs.py
"""
import collections
import io
import json
import pathlib
import subprocess
import sys
import tarfile
import tempfile

SEATS = ("CC2", "Codex", "ChatGPT", "Gemini", "Fable", "DeepSeek")
RUNS = {"8f04a1a8": "2026-08-30 23:52", "374137df": "2026-09-01 00:39", "23798cf1": "2026-09-01 04:05",
        "058b8bb7": "2026-09-01 14:56", "295c72c3": "2026-09-01 21:42", "c986617d": "2026-09-01 23:18",
        "f011c1ae": "2026-09-08 03:30"}
COMPOSE = r'''
import json, pathlib, sys, warnings
warnings.simplefilter("ignore")
sys.path[:0] = [".", "bench"]
from cdsfl_registry import composer as C
core, operational = (pathlib.Path(f"bench/directives/universal/{n}.md").read_text().strip()
                     for n in ("cdsfl_core_formal", "cdsfl_operational"))
texts = {s: C.compose(task_domain="statistics", model=C.COMPOSER_MODEL_MAP.get(s, s),
                      situation=C.build_interaction_pattern("four_layer")).rendered_text
         for s in sys.argv[1:]}
print(json.dumps({"core": len(core), "operational": len(operational),
                  "composed": {s: len(t) for s, t in texts.items()},
                  "of which the core": sorted({len(t.split("\n\n---\n\n")[0]) for t in texts.values()}),
                  "holds the whole core": sum(core in t for t in texts.values())}))
'''


def main() -> int:
    print("PART 1. Characters: the core, the operational directives, and what the composer made of core, "
          "domain and pattern for each reviewer")
    for commit, when in RUNS.items():
        with tempfile.TemporaryDirectory() as d:
            packed = subprocess.run(["git", "archive", commit, "bench/cdsfl_registry", "bench/directives"],
                                    capture_output=True, check=True).stdout
            tarfile.open(fileobj=io.BytesIO(packed)).extractall(d, filter="data")
            said = subprocess.run([sys.executable, "-B", "-c", COMPOSE, *SEATS], cwd=d, check=True,
                                  capture_output=True, text=True).stdout
            print(when, commit, said.strip().splitlines()[-1])
    print("PART 2. Characters of the whole text, from the replies")
    for run in sorted(p for p in pathlib.Path("bench/logs").iterdir() if p.is_dir() and not p.is_symlink()):
        seen = collections.defaultdict(set)
        for f in run.glob("r[0-9]*_*.json"):
            try:
                row = json.loads(f.read_text(encoding="utf-8"))
                length = row["metadata"]["directive_chars"]
                seen[row["model_label"]].add(length)
            except (ValueError, KeyError, TypeError):
                continue
        if seen:
            print(run.name, {seat: sorted(n) for seat, n in sorted(seen.items())})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
