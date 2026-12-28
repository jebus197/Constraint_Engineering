"""The counts that the closing note and the tickets of 27 December 2026 cite, each made again here.
Reads only, asks no model, opens no exam text.  python3 counts.py [> counts.txt]
The counts about the stop rules stand in stop_rules_on_the_archive.py beside this file."""
import ast
import collections
import contextlib
import datetime
import importlib.util
import io
import json
import os
import pathlib
import re
import statistics
import subprocess
import sys
import tempfile
from fractions import Fraction as F
from math import comb
from types import SimpleNamespace as NS

HERE = pathlib.Path(__file__).resolve()
ROOT = HERE.parents[3]
LOGS = ROOT / "bench/logs"
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())      # the runner's modules open a log when they are read in
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.chdir(ROOT)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def answers(folders):
    """(folder, file, answer, notes of the run) once per folder, however many names it has."""
    seen = set()
    for d in folders:
        if not d.is_dir() or d.name.endswith(".errata") or d.resolve() in seen:
            continue
        seen.add(d.resolve())
        for f in sorted(d.glob("r[0-9]*_*.json")):
            if not re.match(r"r\d+_[a-z0-9-]+_\d{8}T", f.name):
                continue
            try:
                j = json.loads(f.read_text(errors="replace"))
            except ValueError:
                continue
            text = (j.get("response") or "").strip()
            if text:
                yield d, f, text, j.get("metadata") or {}


def protections():
    rows = [line.split("|") for line in (HERE.parent / "paid_against_simulated.md").read_text().splitlines()
            if re.match(r"\| \d+ \|", line)]
    kinds = collections.Counter(r[5].strip() for r in rows)
    print(f"1. protections of a simulated start looked for on the paid way: {len(rows)}; {dict(kinds)}")


def refused_targets(rr):
    files = sorted(p for n in (50, 51, 52, 53, 55, 56) for p in (ROOT / f"bench/exp{n}_configs").glob("*.json"))
    out = []
    for p in files:
        try:
            rr.repo_relative_target(json.loads(p.read_text())["test_article"])
        except (ValueError, FileNotFoundError):
            out.append(p.name)
    old = [n for n in out if "restart_2026-12-27" not in n]
    print(f"2. settings files of the experiments 50 to 56 without the restart file of 2026-12-27: {len(files) - 1}; the runner as it "
          f"stands refuses the text of {len(old)}{' and of the restart file' if len(out) > len(old) else ''}: {old}")


def report_settings():
    tree = ast.parse((ROOT / "bench/reference_runner_v3.py").read_text())
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "RunnerConfig")
    fields = {n.target.id for n in cls.body if isinstance(n, ast.AnnAssign)}
    run = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "run_experiment")

    def named(node):
        got = {m.attr for m in ast.walk(node) if isinstance(m, ast.Attribute) and isinstance(m.value, ast.Name) and m.value.id == "cfg"}
        got |= {m.args[1].value for m in ast.walk(node) if isinstance(m, ast.Call) and getattr(m.func, "id", "") == "getattr"
                and len(m.args) > 1 and getattr(m.args[0], "id", "") == "cfg" and isinstance(m.args[1], ast.Constant)}
        return got & fields

    got = set()
    for n in ast.walk(run):
        for t in (n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AnnAssign) else []):
            into = t.value if isinstance(t, ast.Subscript) else t
            if getattr(into, "id", "") == "result" and n.value is not None and (isinstance(t, ast.Subscript) or isinstance(n.value, ast.Dict)):
                got |= named(n.value)
    for n in tree.body:
        if isinstance(n, (ast.Assign, ast.AnnAssign)) and "DIRECTIVE_FACTOR_FIELDS" in ast.dump(n):
            got |= {c.value for c in ast.walk(n) if isinstance(c, ast.Constant) and c.value in fields}
    print(f"3. settings of a run that its report names: {len(got)} of {len(fields)}")


def lengths_of_answers():
    real = [d for d in sorted(LOGS.iterdir()) if d.name.startswith("exp")]
    whole = [len(t.encode()) for _, _, t, m in answers(real) if not (m.get("multiturn") or m.get("decomposed"))]
    print(f"4. kept answers of the experiments to a question asked whole: {len(whole):,}; the longest has {max(whole):,} bytes; over 65,536: {sum(x > 65536 for x in whole)}")
    late = [d for d in real if re.match(r"exp[45]\d_", d.name)]
    texts = [(d, f, t) for d, f, t, _ in answers(late)]
    cut = [(d, f, t) for d, f, t in texts if len(re.findall(r"^\s*```", t, re.M)) % 2]
    print(f"5. kept answers of the experiments 40 to 59: {len(texts):,}; ending inside an open code block: {len(cut)}")


def last_rounds():
    reg = load("reg", "experimental_notes/evidence/the_10_repairs_2026-12-26/registers.py")
    known = by_list = reached = before = after = fresh = 0
    for path, report, entries in reg.registers():
        limit = (report.get("config") or {}).get("max_rounds") or report.get("max_rounds")
        rows = report.get("rounds") or []
        if not limit or not rows:
            continue
        known += 1
        by_list += len(rows) > limit - 3
        kept = {int(m.group(1)) for f in path.parent.glob("r*_*.json") if (m := re.match(r"(?:r|round)(\d+)_", f.name))}
        played = max(len(rows), int(report.get("total_rounds") or 0), max(kept, default=-1) + 1)
        if played <= limit - 3:
            continue
        reached += 1
        day = re.search(r"_(\d{8})T", path.parent.name)
        if day and day.group(1) < "20260417":                          # the text entered with commit 834e65cb of that day
            before += 1
            continue
        after += 1
        fresh += any(e.get("open_since_round") in range(limit - 3, played) for e in entries.values())
    print(f"6. runs with a known round limit: {known}; {reached} played 1 of the last 3 rounds allowed ({by_list} by the report's own list, "
          f"which begins anew when a run is carried on); {before} of them before reviewers were told there to file less; "
          f"of the other {after}, {fresh} have an entry filed in such a round")


def severity_lines(rc):
    run = LOGS / "orchestrator_sim_20261225T234012Z"
    lines, wrong = 0, []
    for _, f, text, _ in answers([run]):
        for line in text.splitlines():
            if not re.match(r"^\W*SEVERITY\W", line):
                continue
            lines += 1
            said = re.search(r"\d+(?:\.\d+)?", line)
            block = f"FINDING_ID: F001\n{line.strip()}\nFLAW_CLASS: 1\nDESCRIPTION: load() drops the last row.\n"
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                read = [x.severity for x in rc.parse_findings("X", 1, block)]
            if not said or read != [float(said.group())]:
                wrong.append((f.name, line.strip()[:60], read))
    print(f"7. severity lines in the answers of the orchestrator run: {lines}; read as another number: {len(wrong)} {wrong or ''}")


def claude_questions():
    seen, got = set(), collections.Counter()
    for f in sorted(LOGS.glob("*/specialist_verdicts_r*.json")):
        if f.resolve() in seen:
            continue
        seen.add(f.resolve())
        try:
            rows = json.loads(f.read_text()).get("verdicts", [])
        except ValueError:
            continue
        got.update(v["verdict"] for v in rows if v.get("tool_used") in ("ct_v2_falsifier", "ct_mechanical"))
    print(f"8. verdicts kept from the runner's own 2 questions with file tools: {sum(got.values())}; {dict(got)}")


def folder_rule():
    budget = load("budget", "bench/board_budget.py")
    names = budget.board_files(ROOT)
    counted = [n for n in names if budget.derives_subjects_at_runtime(ROOT, n)]

    def lists_a_folder(name):
        calls = [n for n in ast.walk(budget._ast_of(ROOT, name)) if isinstance(n, ast.Call) and budget._call_name(n) in budget._GLOBBERS]
        return any(not (isinstance(n.func, ast.Attribute) and getattr(n.func.value, "id", "").endswith("ast")) for n in calls)

    print(f"9. test files of the commit board: {len(names)}; counted as listing folders: {len(counted)}; "
          f"only because of `ast.walk`: {sum(not lists_a_folder(n) for n in counted)}")


def experiment_52(rr):
    rr.set_fingerprint_scope("experiment")
    asks = NS(config=NS(pre_decompose_models=set()))
    for cell in "ABCD":
        cfg = rr.RunnerConfig.from_dict(json.loads((ROOT / f"bench/exp52_configs/52_factorial_cell_{cell}.json").read_text()))
        rr._DIRECTIVE_OMISSION["factors"] = rr._suppressed_directive_factors(cfg)
        rr._FALSIFIER_GATE["on"] = bool(cfg.falsifier_gate_enabled)
        rr._ASK_CORRECTED_COPY["on"] = bool(getattr(cfg, "discrimination_control_ask", False))
        out = {}
        for m in cfg.models:
            text = rr._compose_for_model(rr.base_model_label(m), cfg.pattern, cfg.domain).rendered_text
            if rr._OPERATIONAL_DIRECTIVE_TEXT:
                text += "\n\n" + rr._OPERATIONAL_DIRECTIVE_TEXT
            if cfg.falsifier_gate_enabled:
                text = rr._gate_falsifier_directive(text, rr._ASK_CORRECTED_COPY["on"])
            n = len(rr._apply_directive_omission(text))
            first = next((q for q in range(0, 80_050, 50) if rr.should_decompose_v2(
                m, asks, payload_chars=n + q, decomposable_chars=q, fixed_chars=n)), None)
            out[m] = f"{n:,} -> {'whole' if first is None else 'in parts from a question of ' + format(first, ',')}"
        print(f"10. experiment 52, cell {cell}, characters of the instructions: {out}")


def power():
    import numpy as np
    from scipy.stats import binomtest

    def p2(k, n):
        return min(F(1), 2 * sum(F(comb(n, i), 2 ** n) for i in range(min(k, n - k) + 1))) if n else F(1)

    def exact(n, a, b):
        up, down = (1 - a) * b, a * (1 - b)
        return float(sum(F(comb(n, u) * comb(n - u, d)) * up ** u * down ** d * (1 - up - down) ** (n - u - d)
                         for u in range(n + 1) for d in range(n + 1 - u) if p2(u, u + d) <= F(1, 20)))

    rng, runs = np.random.default_rng(1), 50_000
    print(f"11. experiment 52, smallest 2-sided p with 4 pairs: {float(p2(0, 4))}")
    for pairs, what in ((24, "all 12 planted faults, 2 cells against 2"), (18, "the 9 harder ones, 2 cells against 2")):
        for b in (F(3, 4), F(1, 2)):
            x, y = rng.random((runs, pairs)) < 0.25, rng.random((runs, pairs)) < float(b)
            seen, hit = {}, 0
            for u, d in zip((~x & y).sum(1).tolist(), (x & ~y).sum(1).tolist()):
                if (u, d) not in seen:
                    seen[u, d] = bool(u + d) and binomtest(u, u + d).pvalue <= 0.05
                hit += seen[u, d]
            print(f"    {what}: found 0.25 -> {float(b)}: shown in {exact(pairs, F(1, 4), b):.3f} (exact), {hit / runs:.3f} (drawn {runs:,} times)")



def open_tickets():
    """The store as it was committed on 2026-12-08 against the one of 2026-12-27, before this check began."""
    def store(commit):
        rows = subprocess.run(["git", "show", f"{commit}:bench/tickets/tickets.jsonl"], capture_output=True, text=True, check=True).stdout
        return {r["tid"]: r for r in map(json.loads, rows.splitlines())}
    old, now = store("3b74d49d"), store("ffa0f57d")
    new = [r for t, r in now.items() if t not in old]
    print(f"12. tickets raised after 2026-12-08: {len(new)}; still open on 2026-12-27 before this check: {sum(r['status'] == 'OPEN' for r in new)}")


def clock():
    """Which archived starts the time limit of a run ended, and what 16 rounds take at the pace of each archived run."""
    ended = []
    for f in sorted([*LOGS.glob("*.log"), *LOGS.glob("*/*.log")]):
        text = f.read_text(errors="replace")
        if hit := re.search(r"WALL CLOCK CAP reached \((\d+)s\)", text):
            at = re.findall(r"Round (\d+)/(\d+) \(", text)
            ended.append(f"{f.name if f.parent == LOGS else f.parent.name + '/' + f.name}: after {int(hit.group(1)) / 3600:.1f} h"
                         + (f", {int(at[-1][0]) + 1} of {int(at[-1][1]) + 1} rounds" if at else ""))
    print(f"13. archived starts that ended by the clock: {len(ended)}; {ended}")
    twins = load("reg", "experimental_notes/evidence/the_10_repairs_2026-12-26/registers.py").other_names()
    hours = {}
    for d in sorted({p.resolve() for p in LOGS.glob("exp*") if p.is_dir() and p.name not in twins and not p.is_symlink()}):
        first = {}
        for f in d.glob("r[0-9]*_*.json"):
            if (m := re.match(r"r(\d+)_([a-z0-9-]+)_(\d{8}T\d{6})", f.name)) and not m[2].endswith("-sim"):
                first[int(m[1])] = min(first.get(int(m[1]), "9"), m[3])
        at = [datetime.datetime.strptime(first[r], "%Y%m%dT%H%M%S") for r in sorted(first)]
        if len(at) >= 4:
            hours[d.name] = statistics.median((b - a).total_seconds() for a, b in zip(at, at[1:])) * 16 / 3600
    slow = max(hours, key=hours.get)
    print(f"    16 rounds at the middle pace of each of {len(hours)} real runs of 4 rounds or more: over 6 hours in {sum(h > 6 for h in hours.values())}, "
          f"over 8 in {sum(h > 8 for h in hours.values())}, over 24 in {sum(h > 24 for h in hours.values())}; the longest {hours[slow]:.1f} h ({slow})")


if __name__ == "__main__":
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    print(f"made at commit {head}, with what was changed beside it")
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        import runner_core as rc
        rc.install_paid_tripwire()
        import reference_runner_v3 as rr
    rr._log = rc._log = lambda *a, **k: None
    protections()
    refused_targets(rr)
    report_settings()
    lengths_of_answers()
    last_rounds()
    severity_lines(rc)
    claude_questions()
    folder_rule()
    experiment_52(rr)
    power()
    open_tickets()
    clock()
