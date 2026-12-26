# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8e52ad16ae192895b287e312d9634dbe2721d20c9c479de2fd0551f4fc2715c8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Plays 1 run with the test's own PLAYS driver (bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py),
with a stand-in for the Claude program given as a file. No model is asked. 1 run at a time.

usage: python3 -B play.py <folder> <name> <how> <claude stand-in .py> [--seats N] [--repo PATH] [--sub OLD=>NEW ...]
prints the exit code, then the 4 records: report, end signal, saved state, and the watching program's row.
"""
import ast, importlib.machinery, importlib.util, json, os, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve()
REPO = next(p for p in HERE.parents if (p / "bench/runner_core.py").is_file())


def texts(repo):
    tree = ast.parse((repo / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py").read_text())
    got = {}
    for n in tree.body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("PLAYS", "CLAUDE"):
            got[n.targets[0].id] = ast.literal_eval(n.value)
    return got


SEAT_NAMES = ["CC2-SIM", "Codex-SIM", "Fable-SIM", "Gemini-SIM", "DeepSeek-SIM", "Mistral-SIM"]


def play(folder, name, how, claude_file, seats=2, repo=REPO, subs=(), env=None, timeout=600):
    folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True)
    plays = texts(repo)["PLAYS"]
    if seats != 2:
        names = SEAT_NAMES[:seats]
        old = 'SEATS, TARGET = ["CC2-SIM", "Codex-SIM"], "bench/dm/_types.py"'
        assert old in plays
        plays = plays.replace(old, f'SEATS, TARGET = {names!r}, "bench/dm/_types.py"')
        old = 'for s, role in zip(SEATS, ("player_manager", "participant"))]'
        assert old in plays
        plays = plays.replace(old, 'for s, role in zip(SEATS, ("player_manager",) + ("participant",) * 9)]')
    # every way I play is an ASKED way: real route of the stand-in seats, 6 rounds, B20's settings
    old = 'ASKED = HOW in ("fewer", "none", "again", "steady")'
    assert old in plays
    plays = plays.replace(old, 'ASKED = True')
    old = 'resume=HOW not in ("through", "agree", "cut0", "close", "halt", "clock", "fewer", "none",\n                           "steady"))'
    assert old in plays, "resume line moved"
    plays = plays.replace(old, 'resume=HOW.startswith("again"))')
    for s in subs:
        a, b = s.split("=>", 1)
        assert a in plays, f"not in PLAYS: {a!r}"
        plays = plays.replace(a, b)
    (folder / "driver.py").write_text(plays)
    (folder / "bin").mkdir(exist_ok=True)
    c = folder / "bin" / "claude"
    c.write_text(f"#!{sys.executable}\n{pathlib.Path(claude_file).read_text()}")
    c.chmod(0o755)
    e = {**os.environ, "PATH": f"{folder / 'bin'}{os.pathsep}{os.environ['PATH']}", **(env or {})}
    r = subprocess.run([sys.executable, "-B", str(folder / "driver.py"), str(repo), str(folder / name), how],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=e, timeout=timeout)
    (folder / f"{name}_{how}.log").write_text(r.stdout)
    return r.returncode, r.stdout


def records(folder, name, repo=REPO, exit_code=0):
    run = pathlib.Path(folder) / name
    out = {}
    for f in ("played_report.json", "completion_signal.json", "runner_state.json"):
        p = run / f
        out[f] = json.loads(p.read_text()) if p.is_file() else None
    out["hil"] = sorted(p.name for p in run.glob("played_hil_*.json"))
    return out


def watch_row(folder, name, exit_code, repo=REPO):
    """The row the watching program would write: the real read_outcome and classify."""
    def load(path, nm):
        l = importlib.machinery.SourceFileLoader(nm, str(path))
        m = importlib.util.module_from_spec(importlib.util.spec_from_loader(nm, l)); sys.modules[nm] = m
        l.exec_module(m); return m
    W = load(repo / "scripts/cy_watchdog_2026-10-02.py", "cy_watchdog_played")
    A = load(repo / "bench/tools/cy_actuator_2026-11-03.py", "cy_actuator_played")
    run = pathlib.Path(folder) / name
    verdict = W.read_outcome(run) if "run" in W.read_outcome.__code__.co_varnames[:1] or True else None
    return verdict, A


def summary(folder, name, exit_code):
    rec = records(folder, name)
    rep, sig, st = rec["played_report.json"], rec["completion_signal.json"], rec["runner_state.json"]
    print(f"exit code {exit_code}; pause records {rec['hil']}")
    if rep:
        print("REPORT  rounds", len(rep.get("rounds", [])), "| converged_at", rep.get("converged_at"),
              "| halted", rep.get("halted"), "| terminated", rep.get("terminated"),
              "| carried_on_at", rep.get("carried_on_at"), "| hil_paused_at", rep.get("hil_paused_at"))
        print("        stop_reason:", str(rep.get("stop_reason"))[:230])
        print("        convergence_reason:", str(rep.get("convergence_reason"))[:330])
        print("        stop_reason_recorded:", rep.get("stop_reason_recorded"), "| hil_clause", rep.get("hil_clause"),
              "| hil_should_pause", rep.get("hil_should_pause"))
        for r in rep.get("rounds", []):
            g = r.get("hardened_gate_telemetry") or {}
            print(f"        r{r.get('round')}: responded {len(r.get('models_responded', []))} {r.get('models_responded')}"
                  f" | n_live {g.get('n_live')} roster {g.get('roster')} mode {g.get('mode')} zero_crit_ok {g.get('zero_crit_ok')}"
                  f" | findings {r.get('raw_count', r.get('n_findings'))} novel {r.get('novel_count', r.get('novel'))}"
                  f" | g_crit {r.get('gamma_critical')}")
    else:
        print("REPORT  none")
    if sig:
        print("SIGNAL ", {k: (str(v)[:200]) for k, v in sig.items() if k in ("status", "reason", "converged", "rounds_completed", "stop_reason")})
    else:
        print("SIGNAL  none")
    if st:
        print("STATE   converged", st.get("converged"), "| next_round", st.get("next_round", st.get("round_idx")),
              "| keys", len(st), "| report_so_far.converged_at", (st.get("report_so_far") or {}).get("converged_at"),
              "| stop_reason", str((st.get("report_so_far") or {}).get("stop_reason"))[:80])
    else:
        print("STATE   none")
    return rec


if __name__ == "__main__":
    a = sys.argv[1:]
    seats, subs = 2, []
    if "--seats" in a:
        i = a.index("--seats"); seats = int(a[i + 1]); del a[i:i + 2]
    while "--sub" in a:
        i = a.index("--sub"); subs.append(a[i + 1]); del a[i:i + 2]
    folder, name, how, claude = a[:4]
    code, said = play(folder, name, how, claude, seats=seats, subs=subs)
    summary(folder, name, code)
