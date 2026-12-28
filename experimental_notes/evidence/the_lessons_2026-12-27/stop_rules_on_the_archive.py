"""When would the stop rules have ended the archived runs? The settings as the waiting files had typed them until
2026-12-27, the values the founder ruled in October, and 4 ways to count the quiet rounds of the stricter check.

python3 stop_rules_on_the_archive.py     about 15 s, reads only

Each run counts once (registers.py). A register is taken as it stood at the end of its run, so what is asked at round
N is what the run would have been told with all its findings settled. The 3 settings choose only 1 side of the
decision. The state rule has to agree in the same round (ruling of 2026-11-08); the last part asks for both, the state
rule by what the run itself recorded per round (new faults, open serious ones). Contested findings are not recorded per
round, so that part gives the earliest round at which both COULD have agreed. An archived run was stopped by the rules
of its day: how it would have gone on is not known. The names of places in the exam texts of exp48, exp49 and exp53,
which are no longer in the project, come from its history.

V1 to V3 need the runner's part of this change, `runner_waiting.patch` beside this file: it waits for the board that
precedes the paid experiments. Without it the program prints the other rows and says so. The output kept beside this
file, stop_rules_on_the_archive.txt, was printed with the patch applied.
"""
import contextlib
import dataclasses
import hashlib
import importlib.util
import inspect
import io
import json
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
import numpy as np                                                         # noqa: E402
from scipy.stats import binomtest                                          # noqa: E402
from statsmodels.stats.proportion import proportion_confint                # noqa: E402
import bench.reference_runner_v3 as rr                                     # noqa: E402
from bench.convergence_location import hierarchical_novelty_series, target_symbols   # noqa: E402

rr._log = lambda *a, **k: None
TYPED = {"hardened_gate_enabled": False, "gamma_alt_threshold": 0.3, "gamma_alt_consecutive_zero_crit": 7}
PATCHED = "quiet_series" in inspect.signature(rr._check_hardened_convergence).parameters
DEFAULT = {f.name: f.default for f in dataclasses.fields(rr.RunnerConfig)}
FILE = rr.RunnerConfig.from_json(str(ROOT / "bench/exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json"))
typed = dataclasses.replace(FILE, **TYPED)
ruled = dataclasses.replace(FILE, **{k: DEFAULT[k] for k in TYPED})


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def share(k, n):
    w, c = proportion_confint(k, n, method="wilson"), binomtest(k, n).proportion_ci(method="exact")
    w2 = binomtest(k, n).proportion_ci(method="wilson")
    assert abs(w[0] - w2.low) < 1e-9 and abs(w[1] - w2.high) < 1e-9
    return f"{k:2d} of {n}, Wilson [{w2.low:.4f}, {w2.high:.4f}], Clopper-Pearson [{c.low:.4f}, {c.high:.4f}]"


def older_check():
    seen, runs = set(), []
    for r in load("w", "bench/what_should_the_quiet_run_be_2026-10-25.py").collect(0.7):
        key = hashlib.sha256(json.dumps([r["rounds"], sorted(r["finding_freqs"])]).encode()).hexdigest()
        if key not in seen:
            seen.add(key)
            runs.append([h for _, _, h, _ in r["rounds"]])
    print(f"THE OLDER CHECK (_check_gamma_alt_convergence), {len(runs)} runs")
    for name, cfg in (("as the files had typed it", typed), ("as he ruled", ruled)):
        hit = 0
        for series in runs:
            for i in range(len(series)):
                h = series[:i + 1]
                g = rr._estimate_gamma(h)
                with contextlib.redirect_stdout(io.StringIO()):
                    if rr._check_gamma_alt_convergence(i, g, h, cfg, gamma_critical=g, total_findings=1)[0]:
                        hit += 1
                        break
        k = cfg.gamma_alt_consecutive_zero_crit
        plain = sum(bool((np.convolve(np.array(s) == 0, np.ones(k, int), "valid") == k).any()) for s in runs if len(s) >= k)
        print(f"  {name:26s} ends {share(hit, len(runs))}; {k} quiet rounds in a row, by NumPy alone: {plain}")


def places(name, report):
    """The names a finding can point at, taken from the target of the run."""
    for head, text in (("exp48", "exp48_chemistry"), ("exp49", "exp49_engineering"), ("exp53", "exp53_zone_controller")):
        if name.startswith(head):
            old = subprocess.run(["git", "show", f"ddd74bde^:bench/cdsfl_registry/targets/{text}.md"], cwd=ROOT,
                                 capture_output=True, text=True).stdout
            if not old:
                raise SystemExit(f"NOT ASKED: the text of {head} stands only in the project's history, and there is none "
                                 "here. Without it the counts by place come out otherwise.")
            return target_symbols(old)
    file = next((a for n, a in ARTICLES if name.startswith(n)), "") or (report.get("_declared_config") or {}).get("test_article")
    path = ROOT / str(file or "")
    try:
        return target_symbols(path.read_text(encoding="utf-8")) if file and path.is_file() else frozenset()
    except (OSError, SyntaxError, ValueError):
        return frozenset()


ARTICLES = sorted(((d["experiment_name"], d["test_article"]) for d in (json.loads(p.read_text(encoding="utf-8"))
                   for p in (ROOT / "bench").glob("exp*_configs/*.json")) if d.get("experiment_name") and d.get("test_article")),
                  key=lambda x: -len(x[0]))


def stricter_check():
    own = rr._settled_novelty_series
    rows = []
    for f, report, _ in load("reg", "experimental_notes/evidence/the_10_repairs_2026-12-26/registers.py").registers():
        n, name = len(report.get("rounds") or []), f.parent.name
        if n < 4:
            continue
        reg, sym = rr.FindingRegistry.from_dict(report["registry"]), places(name, report)
        quiet_state = [i >= ruled.earliest_stop_round and r["novel_this_round"] <= ruled.max_novel_findings
                       and (r.get("open_crit_high") or 0) <= ruled.max_open_crit_high for i, r in enumerate(report["rounds"])]
        k = ruled.consecutive_rounds_required
        state = [i + 1 >= k and all(quiet_state[i + 1 - k:i + 1]) for i in range(n)]
        by_place = lambda i: rr._location_keyed_critical_series(reg, i, sym)                          # noqa: E731
        finer = lambda i: hierarchical_novelty_series(reg.entries, i, sym or [], within_threshold=0.20)   # noqa: E731

        def ends(cfg, quiet=None, curve_by_place=False, both=False):
            for i in range(n):
                if both and not state[i]:
                    continue
                if curve_by_place:
                    rr._settled_novelty_series = lambda r, m, *a, **k: (own(r, m, *a, **k)[0], by_place(m))
                try:
                    with contextlib.redirect_stdout(io.StringIO()):
                        if cfg.hardened_gate_enabled:
                            yes = rr._check_hardened_convergence(i, reg, cfg, None, *([quiet(i)] if quiet else []))[0]
                        else:
                            c = own(reg, i)[1]
                            g = rr._estimate_gamma(c)
                            yes = rr._check_gamma_alt_convergence(
                                i, g, c, cfg, gamma_critical=g, total_findings=len(reg.entries),
                                unresolved_critical=reg.unverified_critical_count(),
                                contested=reg.contested_count(i, subcritical_exclusion=True))[0]
                finally:
                    rr._settled_novelty_series = own
                if yes:
                    return i + 1
            return None
        ways = ((typed, None, False), (ruled, None, False), (ruled, by_place, False), (ruled, by_place, True), (ruled, finer, False))
        ways = ways if PATCHED else ways[:2]
        rows.append((name, n, by_place(n - 1), finer(n - 1), [ends(*w) for w in ways], [ends(*w, both=True) for w in ways],
                     report["rounds"][-1]["round"] + 1, "CONVERGED" in str(report.get("convergence_reason"))))
    real = [r for r in rows if r[0].startswith("exp")]
    for part, title in ((4, "THE STRICTER CHECK (_check_hardened_convergence)"), (5, "BOTH STOP RULES TOGETHER")):
        print(f"{title}, {len(rows)} runs of 4 rounds or more, {len(real)} of them real experiments")
        show(rows, part)
    print(f"HOW THE {len(real)} REAL EXPERIMENTS ENDED IN THEIR DAY: {sum(r[6] < 16 for r in real)} were over before round 16; "
          f"{sum(r[7] for r in real)} had converged by the rules of that day: {[(r[0][:14], r[6]) for r in real if r[7]]}")
    if not PATCHED:
        print("V1 to V3 were not asked: runner_waiting.patch is not in the runner yet.")


def show(rows, part):
    for v, name in enumerate(("as the files had typed it (the older check)", "V0 quiet rounds and curve by entry", "V1 quiet rounds by place, curve by entry",
                              "V2 both by place", "V3 quiet rounds by the finer form, curve by entry")[:len(rows[0][part])]):
        hit = [r for r in rows if r[part][v]]
        late = [(r[0][:34], r[part][v], sum(r[2][r[part][v]:]), sum(r[3][r[part][v]:])) for r in hit]
        print(f"  {name:49s} ends {share(len(hit), len(rows))}; of the real ones "
              f"{[(r[0][:30], r[part][v]) for r in hit if r[0].startswith('exp')]}")
        print(f"      a critical at a new place came afterwards in {sum(x[2] > 0 for x in late)}, a new one by the finer form in "
              f"{sum(x[3] > 0 for x in late)}: {[x for x in late if x[2] or x[3]]}")
        real = [r for r in rows if r[0].startswith("exp")]        # what `_stop_rule_note` in the waiting files says to expect
        print("      of the real experiments " + "; ".join(
            f"within {n} rounds {share(sum(0 < (r[part][v] or 0) <= n for r in real), len(real))}" for n in (8, 16)))


if __name__ == "__main__":
    older_check()
    stricter_check()
