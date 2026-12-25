# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 94a39c1b2f0c56b663fd0ff5df505e012d46695bc3d8d9dc0d452bc044ef42b8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION F, seat `fable` (fork), 2026-12-24: the sentences of the 2 settings files as they stand
now, each held to what the project itself gives. Plays no run, runs no test, no launcher and no
start script; asks no model.

usage: python3 -B <this file>       from the project folder
"""
import dataclasses
import importlib.util
import itertools
import json
import pathlib
import subprocess
import sys
import tempfile

REPO = pathlib.Path.cwd()
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "scripts")]
DATA = REPO / "experimental_notes/data"
FILES = {n: json.loads((DATA / f"b20_settings_proposal_{n}.json").read_text()) for n in ("memory", "runner_core")}
COUNTS = REPO / "experimental_notes/evidence/archive_counts_2026-12-24/archive_counts.py"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


AC = load("archive_counts", COUNTS)

print("== 1. _why_this_target_first: the earlier stand-in runs on bench/dm/_memory.py")
seen = {}
for p, d in AC.reports():
    if not str(d.get("target_file", "")).endswith("bench/dm/_memory.py"):
        continue
    seats = d.get("models") or []
    rounds = d.get("rounds") if isinstance(d.get("rounds"), list) else []
    took = tuple(round(r.get("elapsed_s") or 0) for r in rounds if isinstance(r, dict))
    seen.setdefault((took, d.get("start_time")),
                    (p.parent.name[:44], len(rounds), d.get("converged_at"), bool(d.get("halted")), len(seats),
                     any(str(s).endswith("-SIM") for s in seats)))
sim = sorted(r for r in seen.values() if r[5] and r[1])
for r in sim:
    print("   ", r)
print(f"    stand-in runs on this target, each once: {len(sim)}; converged: {sum(r[2] is not None for r in sim)} "
      f"after rounds {sorted(r[2] + 1 for r in sim if r[2] is not None)}; halted: {sum(r[3] for r in sim)}; "
      f"seats: {sorted({r[4] for r in sim})}")

print("== 2. lines of the 2 targets, as dispatched")
lines = {t: sum(1 for _ in (REPO / t).open(encoding="utf-8")) for t in ("bench/dm/_memory.py", "bench/runner_core.py")}
print(f"    {lines}; ratio {lines['bench/runner_core.py'] / lines['bench/dm/_memory.py']:.2f}")
for n, s in FILES.items():
    for k, v in s.items():
        if k.startswith("_why") and "It has" in v:
            print(f"    {n}.{k} says: {v[v.index('It has'):]!r}")

print("== 3. _rounds: the author's count, part ends (the rule is asked WITHOUT the 2 new fields)")
said = subprocess.run([sys.executable, "-B", str(COUNTS), "ends"], capture_output=True, text=True, cwd=REPO).stdout
for ln in said.splitlines():
    if ln.startswith(("with ", "  converged", "  halted by", "  out of", "  never paused")) or "each counted once" in ln:
        print("    " + ln[:96])

print("== 3b. can the 2 new fields ADD a pause? every case of a grid, old telling against new")
import hil_review_trigger as T  # noqa: E402
added = removed = asked = 0
for rnd, mx, g, hist_kind, total, mech in itertools.product(
        range(0, 8), (4, 6), (0.0, 0.1, 0.3, 0.409, 0.41, 0.6), range(5), (0, 5, 6, 10), (0, 3, 6, 10)):
    if mech > total or rnd >= mx:
        continue
    hist = {0: (), 1: (g,), 2: (g,) * (rnd + 1), 3: tuple(max(0.0, g - 0.05 * k) for k in range(rnd, -1, -1)),
            4: tuple(g + 0.05 * k for k in range(rnd, -1, -1))}[hist_kind]
    base = dict(round_idx=rnd, max_rounds=mx, gamma_critical=g, gamma_critical_threshold=0.41,
                gamma_critical_history=hist, total_findings=total, mechanical_faults=mech)
    old = T.assess(T.RunEvidence(**base)).should_pause
    for conv, side in ((False, True), (True, False), (True, True)):
        new = T.assess(T.RunEvidence(**base, converged=conv, gamma_side_met=side)).should_pause
        asked += 1
        added += new and not old
        removed += old and not new
print(f"    {asked} cases: a pause ADDED by telling the rule more: {added}; a pause taken away: {removed}")

print("== 4. _time_limit")
took = {}
for p, d in AC.reports():
    rows = [r for r in (d.get("rounds") if isinstance(d.get("rounds"), list) else []) if isinstance(r, dict)]
    for r in rows:
        if isinstance(r.get("elapsed_s"), (int, float)):
            took.setdefault(round(r["elapsed_s"]), (p.parent.name[:44], any(str(m).endswith("-SIM") for m in d.get("models") or [])))
top = sorted(took, reverse=True)[:4]
print(f"    the 4 slowest rounds on record, s: {[(t, *took[t]) for t in top]}")
print(f"    10800 + 4327 = {10800 + 4327} s = {(10800 + 4327) / 3600:.4f} h; 10800 + 5400 + 5400 = {21600 / 3600:.1f} h")
start = (REPO / "scripts/launch_the_orchestrator_run_v2_2026-11-24.sh").read_text()
for needle in ("TIMEOUT=5400", '--timeout "$TIMEOUT"', "--max-hours 9", 'SETTINGS="experimental_notes/data/b20_run_settings.json"',
               "git status --porcelain -- . ':(exclude)bench/logs'", 'DIR="bench/logs/$(basename "$1")"'):
    print(f"    start script holds {needle!r}: {needle in start}")
wrapper = (REPO / "bench/tools/run_simulated_experiment_sandboxed.sh").read_text()
resume_line = 'set -- "$@" --resume'
print(f"    wrapper adds --resume when the folder holds a checkpoint: {resume_line in wrapper}")
runner = (REPO / "bench/reference_runner_v3.py").read_text(encoding="utf-8")
readers = [i + 1 for i, ln in enumerate(runner.splitlines()) if "wall_clock_cap_s" in ln and not ln.lstrip().startswith("#")]
print(f"    lines of the runner that name wall_clock_cap_s: {readers}")
n_start = runner.count("experiment_start = time.monotonic()")
saved = '"experiment_start"' in runner
print(f"    `experiment_start = time.monotonic()` is set {n_start} time(s); a saved state holds it: {saved}")
changed = 0
for rnd, g, el in itertools.product(range(0, 6), (0.0, 0.2, 0.41), (0.0, 5400.0, 10800.0, 20000.0)):
    base = dict(round_idx=rnd, max_rounds=6, gamma_critical=g, gamma_critical_threshold=0.41,
                gamma_critical_history=(g,) * (rnd + 1))
    changed += (T.assess(T.RunEvidence(**base)).should_pause
                != T.assess(T.RunEvidence(**base, elapsed_s=el, wall_clock_cap_s=10800.0)).should_pause)
print(f"    decisions of the pause rule that the time limit changes, of 72: {changed}")

print("== 5. _gate, _splitting and the keys of the 2 files")
import bench.reference_runner_v3 as R  # noqa: E402
fields = {f.name: f for f in dataclasses.fields(R.RunnerConfig)}
for k in ("gamma_alt_threshold", "gamma_alt_earliest_round", "gamma_alt_consecutive_zero_crit", "burst_mode",
          "wall_clock_cap_s", "max_irreducible_queue", "stall_gamma_termination_enabled", "stall_earliest_round",
          "consecutive_rounds_required", "hardened_gate_enabled"):
    print(f"    RunnerConfig.{k} = {fields[k].default!r}")
for name, s in FILES.items():
    plain = {k: v for k, v in s.items() if not k.startswith("_")}
    print(f"    {name}: {len(plain)} settings; keys the runner does not have: {sorted(set(plain) - set(fields))}; "
          f"check fits its time: {R.apply_back_command_fits_timeout(plain['test_cmd'])[0]}; target there: "
          f"{(REPO / plain['test_article']).is_file()}; context there: {[(REPO / c).is_file() for c in plain['context_files']]}; "
          f"seats: {len(plain['models'])}; extension_cap == max_rounds: {plain['extension_cap'] == plain['max_rounds']}")
from bench.burst_planner import should_burst  # noqa: E402
for name, s in FILES.items():
    text = (REPO / s["test_article"]).read_text(encoding="utf-8")
    ctx = sum(len((REPO / c).read_text(encoding="utf-8")) + 120 for c in s["context_files"])
    seats = [f"{m}-SIM" for m in s["models"]]
    print(f"    {name}: the planner splits: {should_burst(len(text), ctx, R.MODEL_SPECS, R.INITIAL_FINGERPRINTS, sorted(seats))}")

print("== 6. 'needs more quiet rounds': required_quiet_run(K, declared, answered)")
K = fields["gamma_alt_consecutive_zero_crit"].default
for declared in (6, 5):
    print(f"    {declared} seats, K={K}: " + ", ".join(
        f"{live} answer -> {R.required_quiet_run(K, declared, live)}" for live in range(declared, 0, -1)))

print("== 7. _what_counts_as_success: what the watch and the watching program write for each end")
W = load("cy_watchdog", REPO / "scripts/cy_watchdog_2026-10-02.py")
A = load("cy_actuator", REPO / "bench/tools/cy_actuator_2026-11-03.py")
ENDS = {
    "(1) converged": (0, {"status": "CONVERGED", "reason": "HARDENED_CONVERGED: g_crit 0.52 >= 0.41"}),
    "(3) ROUNDS_USED_UP": (0, {"status": "INCOMPLETE", "reason": "ROUNDS_USED_UP: all 6 rounds allowed were played and the 2 stop gates never agreed"}),
    "(3) WALL_CLOCK_CAP": (0, {"status": "INCOMPLETE", "reason": "WALL_CLOCK_CAP: 10900 s had passed, of 10800 s allowed, before round 4 could start"}),
    "(3) HALTED alarm": (0, {"status": "INCOMPLETE", "reason": "HALTED_IRREDUCIBLE_QUEUE_ALARM"}),
    "(4) all_models_failed": (0, {"status": "INCOMPLETE", "reason": "all_models_failed"}),
    "(2) paused": (A.PAUSED, None),
}
with tempfile.TemporaryDirectory() as tmp:
    for name, (code, signal) in ENDS.items():
        d = pathlib.Path(tmp) / "".join(c if c.isalnum() else "_" for c in name)
        d.mkdir()
        (d / "console.log").write_text("")
        if signal is not None:
            (d / "completion_signal.json").write_text(json.dumps(signal))
        verdict, detail = W.read_outcome(d / "console.log", d)
        row = A.classify(code, {"written_at": 1e9, "pid": 2 ** 22 + 7, "ended": True, "verdict": verdict, "detail": detail})
        named = signal is None or signal["reason"].split(":")[0] in row["reason"] or row["decision"] == "DONE"
        print(f"    {name:22s} exit {code:2d} | watch {verdict:9s} | row {row['decision']:6s} | names the end: {named}")
        print(f"        {row['reason'][:230]}")

print("== 8. no setting moved since the copies of the round before")
for name in FILES:
    for old in sorted((REPO / "bench/logs/joint_the_late_repairs_2026-12-24/sandbox_harvest").glob(
            f"*/attempt-*/files/experimental_notes/data/b20_settings_proposal_{name}.json")):
        was = {k: v for k, v in json.loads(old.read_text()).items() if not k.startswith("_")}
        now = {k: v for k, v in FILES[name].items() if not k.startswith("_")}
        part = old.relative_to(REPO).parts
        print(f"    {name} against the copy of {part[4]}/{part[5]}: settings equal: {was == now}; "
              f"order of keys equal: {list(was) == list(now)}")
