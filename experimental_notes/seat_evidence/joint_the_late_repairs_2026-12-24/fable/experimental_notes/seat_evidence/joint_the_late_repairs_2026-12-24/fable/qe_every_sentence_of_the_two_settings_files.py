# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 32e42babbc297d9fd882f76b1413ef1aa080d2f767f0477a595509be64a4cc24
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION E, seat `fable` fork C, 2026-12-24: the sentences of the 2 settings files, each held
to what the project itself gives. Runs no test, no launcher and no start script.

usage: python3 -B <this file>       from the project folder
"""
import ast
import dataclasses
import importlib.util
import json
import pathlib
import re
import sys
import tempfile

REPO = pathlib.Path.cwd()
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "scripts")]
FILES = {n: json.loads((REPO / f"experimental_notes/data/b20_settings_proposal_{n}.json").read_text())
         for n in ("memory", "runner_core")}


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


print("== 1. the earlier stand-in runs on bench/dm/_memory.py")
seen = {}
for base in ("bench/logs", "bench/logs_quarantine"):
    for p in sorted((REPO / base).glob("*/*report*.json")):
        if p.parent.is_symlink():
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if not isinstance(d, dict) or not str(d.get("target_file", "")).endswith("bench/dm/_memory.py"):
            continue
        seats = d.get("models") or d.get("active_models") or []
        rounds = d.get("rounds") if isinstance(d.get("rounds"), list) else []
        labels = sorted({str(r.get("model_label") or r.get("model") or "") for rd in rounds if isinstance(rd, dict)
                         for r in (rd.get("responses") or []) if isinstance(r, dict)}) or seats
        key = (d.get("start_time"), d.get("total_findings"), d.get("end_time"))
        seen.setdefault(key, (base.split("/")[-1], p.parent.name, len(rounds), d.get("converged_at"),
                              d.get("halted"), str(d.get("stop_reason") or d.get("convergence_reason") or "")[:60],
                              len(seats) if isinstance(seats, list) else seats,
                              any("-SIM" in str(s) for s in (seats if isinstance(seats, list) else []))))
rows = sorted(seen.values(), key=lambda r: r[1])
for r in rows:
    print("   ", r)
sim = [r for r in rows if r[7]]
print(f"   distinct reports on this target: {len(rows)}; with stand-in seats: {len(sim)}; "
      f"converged: {sum(r[3] is not None for r in sim)} after rounds {sorted(r[3] + 1 for r in sim if r[3] is not None)}; "
      f"halted: {sum(bool(r[4]) for r in sim)}; seats: {sorted({r[6] for r in sim})}")

print("== 2. lines")
for t in ("bench/dm/_memory.py", "bench/runner_core.py"):
    print(f"    {t}: {sum(1 for _ in (REPO / t).open(encoding='utf-8'))} lines")

print("== 3. the checks on a repair: what each names")


def tests_in(path, cls=None):
    tree = ast.parse((REPO / path).read_text(encoding="utf-8"))
    out = []
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name.startswith("Test") and cls in (None, node.name):
            out += [f"{node.name}.{f.name}" for f in node.body
                    if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.name.startswith("test")]
        elif isinstance(node, ast.FunctionDef) and node.name.startswith("test") and cls is None:
            out.append(node.name)
    return out


for name, s in FILES.items():
    words = s["test_cmd"].split()
    named = [w for w in words if w.startswith("bench/tests/")]
    left_out = words[words.index("--deselect") + 1] if "--deselect" in words else None
    total = 0
    for w in named:
        if w == left_out:
            continue
        path, _, cls = w.partition("::")
        exists = (REPO / path).is_file()
        fns = tests_in(path, cls or None) if exists else []
        if left_out and left_out.startswith(path + "::") and not cls:
            gone = tests_in(path, left_out.split("::")[1])
            fns = [f for f in fns if f not in gone]
        total += len(fns)
        print(f"    {name}: {w}: file {'there' if exists else 'MISSING'}, {len(fns)} test functions"
              + ("" if not cls or fns else "  <-- NO SUCH CLASS"))
    if left_out:
        path, cls = left_out.split("::")
        print(f"    {name}: left out {left_out}: {len(tests_in(path, cls))} test functions")
    print(f"    {name}: {total} test functions named in all (a parametrised one counts once here)")

print("== 4. the intervals and the test of the difference")
from scipy.stats import binomtest, fisher_exact
from statsmodels.stats.proportion import proportion_confint
for k in (11, 8):
    a = binomtest(k, 14).proportion_ci(method="wilson")
    b = proportion_confint(k, 14, method="wilson")
    print(f"    {k} of 14 = {k / 14:.4f}: Wilson SciPy [{a.low:.4f}, {a.high:.4f}], statsmodels [{b[0]:.4f}, {b[1]:.4f}]")
print(f"    Fisher's exact test, 2 sides, 11 of 14 against 8 of 14: p = {fisher_exact([[11, 3], [8, 6]]).pvalue:.4f}")

print("== 5. the runner's own settings and the keys of the 2 files")
import bench.reference_runner_v3 as R  # noqa: E402
fields = {f.name: f for f in dataclasses.fields(R.RunnerConfig)}
for k in ("gamma_alt_threshold", "gamma_alt_earliest_round", "burst_mode", "wall_clock_cap_s", "hil_review"):
    print(f"    RunnerConfig.{k} = {fields[k].default!r}")
for name, s in FILES.items():
    plain = {k: v for k, v in s.items() if not k.startswith("_")}
    print(f"    {name}: keys the runner does not have: {sorted(set(plain) - set(fields))}; "
          f"the check on a repair fits its time: {R.apply_back_command_fits_timeout(plain['test_cmd'])}; "
          f"target there: {(REPO / plain['test_article']).is_file()}; "
          f"context there: {[(REPO / c).is_file() for c in plain['context_files']]}; first seat (the manager): {plain['models'][0]}")

print("== 6. does the planner split either target, asked today")
from bench.burst_planner import should_burst  # noqa: E402
for name, s in FILES.items():
    text = (REPO / s["test_article"]).read_text(encoding="utf-8")
    ctx = sum(len((REPO / c).read_text(encoding="utf-8")) + 120 for c in s["context_files"])
    for seats in (s["models"], [f"{m}-SIM" for m in s["models"]]):
        known = [m for m in seats if m in R.MODEL_SPECS]
        print(f"    {name}: seats {seats[0]}..: {should_burst(len(text), ctx, R.MODEL_SPECS, R.INITIAL_FINGERPRINTS, sorted(seats))} "
              f"({len(known)} of {len(seats)} have a context limit on record)")

print("== 7. what the watching program logs for each end a run can have")
W = load("cy_watchdog", REPO / "scripts/cy_watchdog_2026-10-02.py")
A = load("cy_actuator", REPO / "bench/tools/cy_actuator_2026-11-03.py")
ENDS = {
    "converged": {"status": "CONVERGED", "reason": "CRITICAL_QUIESCENCE_CONVERGED"},
    "the last round, no verdict": {"status": "INCOMPLETE", "reason": "UNRECORDED_STOP (the round loop exited by a path that names no reason; see the run log)"},
    "halted by the alarm": {"status": "INCOMPLETE", "reason": "HALTED_IRREDUCIBLE_QUEUE_ALARM: 3 > 2"},
    "stopped by the clock": {"status": "INCOMPLETE", "reason": "WALL_CLOCK_CAP: 10900 s had passed, of 10800 s allowed, before round 4 could start"},
}
with tempfile.TemporaryDirectory() as tmp:
    for name, signal in ENDS.items():
        d = pathlib.Path(tmp) / name.replace(" ", "_").replace(",", "")
        d.mkdir()
        (d / "completion_signal.json").write_text(json.dumps(signal))
        (d / "console.log").write_text("")
        verdict, detail = W.read_outcome(d / "console.log", d)
        row = A.classify(0, {"written_at": 1e9, "pid": 999999, "ended": True, "verdict": verdict, "detail": detail})
        print(f"    {name:28s} exit 0 | the watch: {verdict:5s} | the watching program: {row['decision']}")
    row = A.classify(A.PAUSED, {"written_at": 1e9, "pid": 999999})
    print(f"    {'paused for a person':28s} exit {A.PAUSED} | the watching program: {row['decision']}")
