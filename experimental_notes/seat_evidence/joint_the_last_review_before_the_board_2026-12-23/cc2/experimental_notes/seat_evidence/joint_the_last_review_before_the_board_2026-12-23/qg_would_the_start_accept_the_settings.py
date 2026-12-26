# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3480bb7bd6ed37b0d6dcb68d793bf2a84b97667677410ea5f53dc8605d468d3d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Would the start route accept each B20 settings file? (question G)

Runs, on each file named in argv, the checks the start route itself makes, using
the route's OWN code wherever it is importable:
  1. the launcher's key check -- the Python heredoc is cut out of
     scripts/launch_the_orchestrator_run_v2_2026-11-24.sh and executed as written;
  2. run_simulated_experiment.main()'s unknown-key refusal, against the real
     RunnerConfig fields;
  3. R.apply_back_command_fits_timeout(test_cmd), which main() calls before start;
  4. resolve_seats on the models;
  5. setattr of every key onto a real RunnerConfig, read back;
plus static checks on test_cmd: shlex.split == str.split (the fix verifier uses
str.split), every named file and ::Class exists, and no named test file reads a
path the sandbox does not have (bench/logs, bench/results, experimental_notes,
.git). No pytest is run. Prints FALSIFIED for any file a check refuses.

Usage: python3 -B <this> SETTINGS.json [SETTINGS.json ...]   (from the repo root)
"""
import dataclasses
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

REPO = Path.cwd()
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "bench" / "tools")]
import reference_runner_v3 as R  # noqa: E402
import run_simulated_experiment as S  # noqa: E402

launcher = (REPO / "scripts/launch_the_orchestrator_run_v2_2026-11-24.sh").read_text()
snippet = re.search(r"<<'PY'\n(.*?)\nPY\n", launcher, re.S).group(1)
FIELDS = {f.name for f in dataclasses.fields(R.RunnerConfig)}
HAZARD = re.compile(r"bench/logs|\"logs\"|bench/results|experimental_notes|\.git\b|\"git\"")

for arg in sys.argv[1:]:
    bad = []
    r = subprocess.run([sys.executable, "-", arg], input=snippet, capture_output=True,
                       text=True)
    print(f"== {arg}\n   launcher key check: rc={r.returncode} "
          f"{(r.stderr or 'accepted').strip()[:160]}")
    if r.returncode:
        bad.append("launcher key check")
        print("FALSIFIED:", arg, bad)
        continue
    s = json.loads(r.stdout)                     # what the launcher passes on
    unknown = sorted(set(s) - FIELDS)
    print(f"   unknown keys (main() returns 2 on any): {unknown}")
    if unknown:
        bad.append("unknown keys")
    fits, why = R.apply_back_command_fits_timeout(s["test_cmd"])
    print(f"   apply_back_command_fits_timeout: {fits} -- {why[:110]}")
    if not fits:
        bad.append("test_cmd cannot fit")
    print(f"   seats: {S.resolve_seats(','.join(s['models']), None)}")
    cfg = R.RunnerConfig()
    for k, v in s.items():
        if k != "models":
            setattr(cfg, k, v)
    print(f"   RunnerConfig reads: max_rounds={cfg.max_rounds} extension_cap="
          f"{cfg.extension_cap} wall_clock_cap_s={cfg.wall_clock_cap_s} burst_mode="
          f"{cfg.burst_mode} gamma_alt_threshold={cfg.gamma_alt_threshold} "
          f"gamma_alt_earliest_round={cfg.gamma_alt_earliest_round} "
          f"hil_interaction keys={sorted(cfg.hil_interaction)}")
    toks = shlex.split(s["test_cmd"])
    if toks != s["test_cmd"].split():
        bad.append("shlex.split differs from str.split")
    for t in toks:
        if not t.startswith("bench/tests/"):
            continue
        path, _, cls = t.partition("::")
        p = REPO / path
        if not p.is_file():
            bad.append(f"missing {path}")
            continue
        src = p.read_text(encoding="utf-8")
        if cls and not re.search(rf"^class {re.escape(cls)}\b", src, re.M):
            bad.append(f"missing class {t}")
        hz = [f"{i}:{ln.strip()[:70]}" for i, ln in enumerate(src.splitlines(), 1)
              if HAZARD.search(ln)]
        print(f"   {t}: exists, sandbox-absent paths named on {len(hz)} line(s)"
              + (f" {hz}" if hz else ""))
    print("FALSIFIED:" if bad else "accepted:", arg, bad if bad else "")
