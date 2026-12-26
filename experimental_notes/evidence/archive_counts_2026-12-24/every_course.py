# MATERIAL-IMPACT: DIRECTED
"""Does the pause rule stop a run that would have converged by itself? Every course a run can take.

usage: every_course.py [--rounds N]      from the project folder; no model, no network, about 2 s

A course says how many critical findings settle in each round: 0, 1 or 2, so with 6 rounds there are
729. For each, the real stop gate for gamma (`_check_hardened_convergence`) and the real pause rule
(`bench/hil_review_trigger.py:assess`) are asked after every round, as a run with 6 seats and 0.41
asks them. The state gate, which must agree before a run converges, is left out: so a pause counted
here as needless may be 1 the run could not have avoided anyway.

`before` is the rule as it was until 2026-12-24, when it was not told that a run without a critical
finding has no curve and read its 0.0 as "no progress".
"""
import argparse
import collections
import contextlib
import io
import itertools
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]


class Settled:
    """A registry in which nothing waits for a verdict."""
    entries = {"C0001": {}}

    def unverified_critical_count(self, *_a, **_k):
        return 0

    def contested_count(self, *_a, **_k):
        return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rounds", type=int, default=6)
    n = ap.parse_args().rounds
    for k in [k for k in os.environ if k.endswith(("_API_KEY", "_TOKEN"))]:
        del os.environ[k]
    sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
    from scipy.stats import binomtest
    from statsmodels.stats.proportion import proportion_confint
    import reference_runner_v3 as runner
    trigger = runner._hil_trigger
    cfg = runner.RunnerConfig(models=list("abcdef"), max_rounds=n, extension_cap=n, earliest_stop_round=2,
                              consecutive_rounds_required=2, hardened_gate_enabled=True)
    course = ()
    runner._settled_novelty_series = lambda _r, i, *_a, **_k: ([1] * (i + 1), list(course[:i + 1]))
    seen = {"before": collections.Counter(), "now": collections.Counter()}
    needless = {"before": [], "now": []}
    for course in itertools.product((0, 1, 2), repeat=n):
        gammas, closes, paused = [], None, {}
        for i in range(n):
            gammas.append(runner._estimate_gamma(list(course[:i + 1])))
            with contextlib.redirect_stderr(io.StringIO()):         # it logs a projection each time
                met, _why, state = runner._check_hardened_convergence(i, Settled(), cfg, n_live=6)
            if met and closes is None:
                closes = i
            for rule in seen:
                told = rule == "now" and (met or state.get("mode") == "vacuous_curve_window_unmet")
                if rule not in paused and trigger.assess(trigger.RunEvidence(
                        round_idx=i, max_rounds=n, gamma_critical=gammas[i],
                        gamma_critical_threshold=cfg.gamma_alt_threshold,
                        gamma_critical_history=tuple(gammas), gamma_side_met=told)).should_pause:
                    paused[rule] = i
        for rule in seen:
            at = paused.get(rule)
            seen[rule][("gamma closes" if closes is not None else "gamma never closes",
                        "never paused" if at is None else "paused")] += 1
            if at is not None and closes is not None and at <= closes:
                needless[rule].append(f"{course} paused after round {at + 1}, gamma closes in round {closes + 1}")
    for rule in seen:
        print(f"{rule}: {3 ** n} courses of {n} rounds, threshold {cfg.gamma_alt_threshold}")
        for (end, did), k in sorted(seen[rule].items()):
            print(f"  {k:4d}  {end}, {did}")
        every = sum(k for (end, _d), k in seen[rule].items() if end == "gamma closes")
        k = len(needless[rule])
        w, v = binomtest(k, every).proportion_ci(method="wilson"), proportion_confint(k, every, method="wilson")
        assert max(abs(w.low - v[0]), abs(w.high - v[1])) < 1e-9
        print(f"  paused before, or in, the round in which gamma closes: {k} of the {every} that close "
              f"= {k / every:.4f}, Wilson [{w.low:.4f}, {w.high:.4f}]")
        for line in needless[rule]:
            print("     ", line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
