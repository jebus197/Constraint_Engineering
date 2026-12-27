"""How often the feedback asked a reviewer to take back a finding whose own test confirms it.

Reads the prompts that the archived runs stored and the register at the end of each run; runs no
model. "proven" is judged at the end of the run, so a finding that got its test after the request
counts as proven too (in the orchestrator run 2 of 19, both declarations of convergence).
"""
import collections
import json
import pathlib
import re
import subprocess

L = pathlib.Path(__file__).resolve().parents[3] / "bench/logs"
SECTION = re.compile(r"=== SCHEMA FEEDBACK ON YOUR ROUND (\d+) OUTPUT ===(.*?)=== END SCHEMA FEEDBACK", re.S)
REQUEST = re.compile(r"(\S+) \(your severity (?:[\d.]+|N/A), pipeline verdict: [^)]+\) . action: (\w+)")


def verdicts(run):
    """What the test of each finding said at the end of the run, by the reviewer's own name for it."""
    by_name = collections.defaultdict(set)
    for report in (L / run).glob("*_report.json"):
        try:
            entries = json.loads(report.read_text(errors="replace"))["registry"]["entries"]
        except (ValueError, KeyError, TypeError):
            continue
        for entry in entries.values():
            for name in entry.get("source_aliases") or []:
                by_name[name].add(entry.get("falsifier_verdict"))
    return by_name


def requests(files):
    """Every request of the stored prompts once: (round, finding, action)."""
    found = set()
    for f in files:
        text = pathlib.Path(f).read_text(errors="replace")
        text = text.replace("\\n", "\n").replace("\\u2014", "-")
        for section in SECTION.finditer(text):
            found |= {(int(section[1]), r[1], r[2]) for r in REQUEST.finditer(section[2])}
    return found


if __name__ == "__main__":
    names = ["--include=*.json", "--include=*.jsonl", "--include=*.txt", "--include=*.log"]
    hits = subprocess.run(["grep", "-rlE", "SCHEMA FEEDBACK ON YOUR ROUND", str(L), *names],
                          capture_output=True, text=True).stdout.split("\n")
    by_run = collections.defaultdict(list)
    for f in filter(None, hits):
        by_run[pathlib.Path(f).relative_to(L).parts[0]].append(f)
    total, runs = collections.Counter(), 0
    for run, files in sorted(by_run.items()):
        by_name, table = verdicts(run), collections.Counter()
        for _round, name, action in requests(files):
            said = by_name.get(name)
            table[action, "not in the register" if not said else
                  "proven" if "CONFIRMED" in said else "not proven"] += 1
        total.update(table)
        runs += any(kind == "proven" and action != "RECALIBRATE_RK" for action, kind in table)
        print(f"{run[:52]:52}", {f"{a}: {k}": n for (a, k), n in sorted(table.items())})
    print(f"requests that offer a withdrawal, to a proven finding, in {runs} runs:",
          sum(n for (a, k), n in total.items() if k == "proven" and a != "RECALIBRATE_RK"))
    for (action, kind), n in sorted(total.items()):
        print(f"  {action:30} {kind:20} {n}")
