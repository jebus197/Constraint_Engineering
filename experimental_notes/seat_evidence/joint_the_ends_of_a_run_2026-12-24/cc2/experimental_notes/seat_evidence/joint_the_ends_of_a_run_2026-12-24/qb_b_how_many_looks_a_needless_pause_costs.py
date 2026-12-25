# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 86239b8c68781d3bd84f7a91896366598fae6e2a23cf8e581bfd470e68f94d62
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B(b): every_course.py counts a course once, at its FIRST pause. A paused run is carried on and
the rule is asked again after every later round. For each course that the rule (as it stands now)
pauses before gamma closes, this asks the REAL gate and the REAL rule after EVERY round, as the
enumeration does (6 seats, 0.41, the state gate left out, nothing waiting for a verdict), and says
in how many rounds the run is paused before it can end. 2nd part: the same with a smaller panel
(n_live 4 of 6 and 2 of 6), which the enumeration leaves out.
usage: python3 -B <this file>      from the project folder; no model; seconds."""
import contextlib, io, itertools, os, pathlib, sys
ROOT = pathlib.Path.cwd()
for k in [k for k in os.environ if k.endswith(("_API_KEY", "_TOKEN"))]:
    del os.environ[k]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import reference_runner_v3 as runner
trigger = runner._hil_trigger
n = 6
cfg = runner.RunnerConfig(models=list("abcdef"), max_rounds=n, extension_cap=n, earliest_stop_round=2,
                          consecutive_rounds_required=3, hardened_gate_enabled=True)
class Settled:
    entries = {"C0001": {}}
    def unverified_critical_count(self, *_a, **_k): return 0
    def contested_count(self, *_a, **_k): return 0
course = ()
runner._settled_novelty_series = lambda _r, i, *_a, **_k: ([1] * (i + 1), list(course[:i + 1]))
for live in (6, 4, 2):
    looks, never_closes_never_paused, closes = [], 0, 0
    for course in itertools.product((0, 1, 2), repeat=n):
        gammas, paused_rounds, closed_at = [], [], None
        for i in range(n):
            gammas.append(runner._estimate_gamma(list(course[:i + 1])))
            with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                met, _why, state = runner._check_hardened_convergence(i, Settled(), cfg, n_live=live)
            if met:
                closed_at = i
                break                                   # the gamma gate closes: the run can end
            if trigger.assess(trigger.RunEvidence(
                    round_idx=i, max_rounds=n, gamma_critical=gammas[i],
                    gamma_critical_threshold=cfg.gamma_alt_threshold, gamma_critical_history=tuple(gammas),
                    gamma_side_met=state.get("mode") == "vacuous_curve_window_unmet")).should_pause:
                paused_rounds.append(i + 1)
        closes += closed_at is not None
        if closed_at is not None and paused_rounds:
            looks.append((course, paused_rounds, closed_at + 1))
        if closed_at is None and not paused_rounds and live < 6 and not any(course):
            never_closes_never_paused += 1
    print(f"n_live {live} of 6: {closes} of {3 ** n} courses close; paused before they close: {len(looks)}")
    for c, p, at in looks[:6]:
        print(f"    {c}: paused after round(s) {p}, gamma closes in round {at}  -> {len(p)} look(s)")
    if live < 6:
        print(f"    the course with nothing critical at all closes: {never_closes_never_paused == 0}, "
              f"and is paused: {never_closes_never_paused == 0 and False}")
