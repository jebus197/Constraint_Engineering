# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 341b6d8081c951ef707b662ef36099eb17bf8ce2b1ba9ec8df40fc7090ee5cb6
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""fork_A, A(c): the earliest round at which BOTH stop rules can agree for exp56's typed values, and how late
the last event may fall inside max_rounds 8. The REAL gate functions on a synthetic register; nothing retyped."""
import ast, io, json, os, pathlib, sys, types, contextlib
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
assert os.environ.get("CDSFL_SHADOW_LOG_DIR")
import bench.reference_runner_v3 as rr
src = (REPO / "bench/launcher_core.py").read_text(encoding="utf-8")
cut = next(n for n in ast.parse(src).body if getattr(n, "name", "") == "build_runner_config_from_dict")
ns = {"RunnerConfig": rr.RunnerConfig, "Any": __import__("typing").Any}
exec(compile(ast.Module([cut], []), "launcher_core.py", "exec"), ns)

def play(cfg, crit_rounds, noisy_rounds=(), n_rounds=None, by_place=False, n_crit_first=9):
    """crit_rounds: round indices in which 1 new critical entry (CLOSED, so settled) is filed; round 0 files
    n_crit_first. noisy_rounds: rounds with 3 new findings of low severity (more than max_novel_findings=2)."""
    n_rounds = n_rounds or cfg.max_rounds
    reg = rr.FindingRegistry()
    gate_history, open_ch_history, out = [], [], None
    n = 0
    for r in range(n_rounds):
        new_c = (n_crit_first if r == 0 else 0) + (1 if (r in crit_rounds and r > 0) else 0)
        new_low = 3 if r in noisy_rounds else 0
        for _ in range(new_c):
            n += 1; reg.entries[f"C{n:04d}"] = {"open_since_round": r, "status": "CLOSED", "severity": 0.9,
                                                 "description": "x", "verdicts": [], "source_model": "CC2"}
        for _ in range(new_low):
            n += 1; reg.entries[f"C{n:04d}"] = {"open_since_round": r, "status": "CLOSED", "severity": 0.3,
                                                 "description": "y", "verdicts": [], "source_model": "CC2"}
        all_s, crit_s = rr._settled_novelty_series(reg, r)
        gamma = rr._estimate_gamma(all_s, cfg.min_rounds_for_gamma)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            s_ok, s_why = rr._check_state_convergence(r, reg, new_c + new_low, gamma, gate_history, cfg,
                                                      open_ch_history=open_ch_history)
            g_ok, g_why, telem = rr._check_hardened_convergence(
                r, reg, cfg, n_live=len(cfg.models), quiet_series=(list(crit_s) if by_place else None))
        both, why = rr.both_gates_agree(s_ok, s_why, g_ok, g_why)
        if both:
            return r, telem.get("mode")
    return None, None

rr._log = lambda *a, **k: None
for name in ("d9_multi_model_panel.json", "d9_single_model_with_agents.json", "d11_seat_contrast_diversity_arm.json"):
    cfg = ns["build_runner_config_from_dict"](json.loads((REPO / "bench/exp56_configs" / name).read_text()), types.SimpleNamespace(resume=False))
    print(f"\n{name}: max_rounds={cfg.max_rounds} extension_cap={cfg.extension_cap} earliest_stop_round={cfg.earliest_stop_round} "
          f"consecutive_rounds_required={cfg.consecutive_rounds_required} gamma_alt_earliest_round={cfg.gamma_alt_earliest_round} "
          f"quiet={cfg.gamma_alt_consecutive_zero_crit} thr={cfg.gamma_alt_threshold} max_novel_findings={cfg.max_novel_findings}")
    for label, kw in (("9 criticals in round 0, nothing after (full curve)", {}),
                      ("3 criticals in round 0, nothing after (sparse pool)", {"n_crit_first": 3}),
                      ("0 criticals, 3 low findings in round 0 (vacuous curve)", {"n_crit_first": 0, "noisy_rounds": (0,)})):
        r, mode = play(cfg, (), **kw)
        print(f"   BEST CASE, {label}: both agree at round index {r} = round number {None if r is None else r + 1} of {cfg.max_rounds} [{mode}]")
    print("   the LAST new critical entry falls in round index k -> both agree at index (None = not within max_rounds):")
    print("     ", {k: play(cfg, (k,))[0] for k in range(1, cfg.max_rounds)})
    print("   the LAST round with 3 new findings of low severity (state rule allows 2) falls in round index k ->")
    print("     ", {k: play(cfg, (), noisy_rounds=(k,))[0] for k in range(1, cfg.max_rounds)})
    print("   the same with the quiet rounds given by place (V1), last new critical in index k ->")
    print("     ", {k: play(cfg, (k,), by_place=True)[0] for k in range(1, cfg.max_rounds)})
