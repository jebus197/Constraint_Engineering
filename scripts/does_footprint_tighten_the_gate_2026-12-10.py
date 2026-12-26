#!/usr/bin/env python3
"""Does deciding on `ri_phys_footprint` rather than `ps rss` TIGHTEN the gate?

WHY THIS SCRIPT EXISTS. Fix 3 of the 2026-12-10 batch wired `group_demand_mib`
into the watchdog's poll loop, so the KILL DECISION now reads the summed
`ri_phys_footprint` of the process group and falls back to the summed `ps rss`
only where libproc cannot be reached. The `cc2` seat had declined to make that
switch and gave a reason: footprint reads HIGHER than rss, so deciding on it
under the then-current ceiling would cause MORE kills, and the ceiling had to be
re-derived on the new instrument first.

THE PRECONDITION IS NOW IN PLACE -- `GATE_CEILING_FLOOR_MIB` floors the ceiling
at 2.0 x the heaviest measured healthy group footprint -- but the seat's PREMISE
was never measured on the workload the gate actually kills. 2 observations
disagree about its direction:

  * a 2-process group measured during fix 3: footprint 15.64 MiB against
    rss 29.34 MiB, so footprint read LOWER by a factor of 1.875;
  * the decision-source reversion run on 2026-12-10: a child holding 300 MiB of
    anonymous memory read 182.6 MiB on summed rss and over 270 MiB on summed
    footprint, so footprint read HIGHER.

Both are credible and they are not in conflict: `phys_footprint` COUNTS
compressed pages and excludes clean file-backed pages that rss counts. On an
8 GiB machine under memory pressure the compressor is active, so rss
systematically UNDER-reads commitment for anonymous memory while OVER-reading it
for a process mapping large shared libraries. The direction is therefore a
property of the WORKLOAD, and the workload that matters is a pytest tree.

WHAT IS MEASURED: both instruments sampled on the SAME pgid in the SAME loop
iteration, so the pairing is genuine rather than reconstructed across runs.

THE SAFETY QUESTION, and it is the one that decides whether the switch stands:
would any file be killed at the floored ceiling under footprint that survives
under rss? That is a question about MAXIMA against a fixed bound, not about the
average gap.

THE SAMPLE IS DECLARED AND SYSTEMATIC, NOT RANDOM, so a re-run gives the same
answer -- `set_iteration_order_can_make_a_measurement_nondeterministic`. The
heaviest known gate file is FORCED IN, which biases the observed MAXIMUM upward;
that is the conservative direction for a safety bound and it is stated rather
than hidden.

THE HONEST DENOMINATOR IS FILES, NOT POLLS. Successive polls of one run are not
independent draws, so a proportion over polls carries a spuriously narrow
interval -- the error the `fable` seat caught on 2026-12-10 over 20 of 50
failure lines. Every interval here is over FILES.

Producer for the F2' half of the 2026-12-10 gate batch.
Usage: python3 scripts/does_footprint_tighten_the_gate_2026-12-10.py [--files N]
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import pathlib
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

REPO = pathlib.Path(__file__).resolve().parents[1]
RUNNER = REPO / "scripts" / "chunked_suite_2026-11-30.py"
HOOK = REPO / "hooks" / "pre-commit"

#: Forced in: the heaviest gate file known to this project, the one the ceiling
#: floor is derived from (5 processes, 17 passed, 1037.5 MiB group footprint).
HEAVIEST = "bench/tests/test_the_two_decision_surfaces_cannot_diverge_2026-11-01.py"

#: Every STRIDE-th board file, so the spread is reproducible.
STRIDE = 53

POLL_S = 0.25


def load_runner():
    spec = importlib.util.spec_from_file_location("chunked_suite_probe", RUNNER)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def board_files() -> list:
    """The board, read from the hook's own GUARDS block -- never re-derived."""
    m = re.search(r'GUARDS="([^"]+)"', HOOK.read_text(encoding="utf-8"))
    if not m:
        raise SystemExit("GUARDS block not found in hooks/pre-commit")
    return [x for x in m.group(1).split() if x.strip()]


def sample(n: int) -> list:
    board = board_files()
    picked = [HEAVIEST] if HEAVIEST in board else []
    for i in range(0, len(board), STRIDE):
        f = board[i]
        if f not in picked:
            picked.append(f)
        if len(picked) >= n:
            break
    return picked[:n]


def paired_max(mod, path: str, cap_s: float = 180.0) -> dict:
    """Run one file, sampling BOTH instruments on the same pgid per iteration."""
    out_path = pathlib.Path(tempfile.mkdtemp(prefix="cdsfl_fp_")) / "out.txt"
    cmd = [sys.executable, "-m", "pytest", "-q", "--no-header",
           "-p", "no:cacheprovider", path]
    fp_max = rss_max = 0.0
    polls = fp_above = 0
    started = time.time()
    with out_path.open("w", encoding="utf-8", errors="replace") as fh:
        p = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT,
                             cwd=str(REPO), start_new_session=True)
        pgid = os.getpgid(p.pid)
        while p.poll() is None:
            fp = mod.group_footprint_mib(pgid)
            rss = mod.group_rss_mib(pgid)
            if fp is not None and (fp > 0.0 or rss > 0.0):
                polls += 1
                fp_max = max(fp_max, fp)
                rss_max = max(rss_max, rss)
                if fp > rss:
                    fp_above += 1
            if (time.time() - started) > cap_s:
                try:
                    os.killpg(pgid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                break
            time.sleep(POLL_S)
        p.wait()
    wall = time.time() - started
    try:
        shutil.rmtree(out_path.parent)
    except OSError:
        pass
    return {"file": path, "rc": p.returncode, "fp_max": fp_max,
            "rss_max": rss_max, "polls": polls, "fp_above_polls": fp_above,
            "wall_s": wall}


def wilson(k: int, n: int) -> tuple:
    import numpy as np
    from scipy.stats import norm
    if n == 0:
        return (0.0, 1.0)
    z = float(norm.ppf(0.975))
    ph = k / n
    d = 1.0 + z * z / n
    c = ph + z * z / (2 * n)
    h = z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--files", type=int, default=8)
    a = ap.parse_args()

    import numpy as np
    from scipy import stats
    from statsmodels.stats.proportion import proportion_confint

    mod = load_runner()
    files = sample(a.files)
    print(f"THE SAMPLE: {len(files)} board file(s), systematic stride {STRIDE}, "
          f"heaviest forced in\n")

    rows = []
    for i, f in enumerate(files, 1):
        r = paired_max(mod, f)
        rows.append(r)
        ratio = (r["fp_max"] / r["rss_max"]) if r["rss_max"] else float("nan")
        print(f"[{i}/{len(files)}] {pathlib.Path(f).name}\n"
              f"        footprint {r['fp_max']:8.1f} MiB   rss {r['rss_max']:8.1f} MiB"
              f"   ratio {ratio:6.4f}   polls {r['polls']:3d}   {r['wall_s']:6.2f} s"
              f"   rc {r['rc']}")

    usable = [r for r in rows if r["rss_max"] > 0.0 and r["polls"] > 0]
    n = len(usable)
    if n == 0:
        print("\n0 usable files: no instrument reading was obtained.")
        return 2

    fp = np.array([r["fp_max"] for r in usable], dtype=float)
    rss = np.array([r["rss_max"] for r in usable], dtype=float)
    ratios = fp / rss
    k = int((fp > rss).sum())

    print(f"\n{'=' * 72}\nDIRECTION: footprint above rss on {k} of {n} files = "
          f"{k / n:.6f}")
    wl, wu = wilson(k, n)
    sl, su = proportion_confint(k, n, method="wilson")
    print(f"  Wilson          [{wl:.6f}, {wu:.6f}]  (closed form)")
    print(f"  Wilson          [{sl:.6f}, {su:.6f}]  (statsmodels)   "
          f"agree to {max(abs(wl - sl), abs(wu - su)):.3e}")
    cl, cu = proportion_confint(k, n, method="beta")
    bl = float(stats.beta.ppf(0.025, k, n - k + 1)) if k else 0.0
    bu = float(stats.beta.ppf(0.975, k + 1, n - k)) if k < n else 1.0
    print(f"  Clopper-Pearson [{cl:.6f}, {cu:.6f}]  (statsmodels)")
    print(f"  Clopper-Pearson [{bl:.6f}, {bu:.6f}]  (scipy beta)    "
          f"agree to {max(abs(cl - bl), abs(cu - bu)):.3e}")

    print(f"\nPAIRED RATIO footprint/rss over {n} files:")
    print(f"  min {ratios.min():.6f}  median {np.median(ratios):.6f}  "
          f"max {ratios.max():.6f}  mean {ratios.mean():.6f}")
    if n >= 6:
        w = stats.wilcoxon(fp, rss)
        print(f"  Wilcoxon signed-rank  W = {w.statistic:.4f}  p = {w.pvalue:.6f}")
    bt = stats.binomtest(k, n, 0.5)
    print(f"  exact sign test       p = {bt.pvalue:.6f}  (scipy binomtest)")
    try:
        import mpmath as mp
        mp.mp.dps = 40
        tail = sum(mp.binomial(n, j) for j in range(0, min(k, n - k) + 1))
        p2 = min(mp.mpf(1), 2 * tail / mp.mpf(2) ** n)
        print(f"  exact sign test       p = {float(p2):.6f}  (mpmath exact)   "
              f"agree to {abs(float(p2) - bt.pvalue):.3e}")
    except ImportError:
        print("  mpmath unavailable: the sign-test p is SINGLE-ROUTE")

    print(f"\nIS THE GAP A PROPERTY OF THE MAGNITUDE? Spearman rho over "
          f"{n} files, (peak footprint, ratio):")
    rho_s, p_s = stats.spearmanr(fp, ratios)
    ranks = lambda v: stats.rankdata(v)
    rho_n = float(np.corrcoef(ranks(fp), ranks(ratios))[0, 1])
    print(f"  rho {rho_s:.6f}  p = {p_s:.6f}   (scipy spearmanr)")
    print(f"  rho {rho_n:.6f}              (numpy rank-Pearson)   "
          f"agree to {abs(rho_s - rho_n):.3e}")

    floor = mod.GATE_CEILING_FLOOR_MIB
    print(f"\n{'=' * 72}\nSAFETY AT THE FLOORED CEILING {floor:.1f} MiB:")
    killed_fp = [r["file"] for r in usable if r["fp_max"] > floor]
    killed_rss = [r["file"] for r in usable if r["rss_max"] > floor]
    print(f"  files over the floor on footprint: {len(killed_fp)} of {n}")
    print(f"  files over the floor on rss      : {len(killed_rss)} of {n}")
    extra = [f for f in killed_fp if f not in killed_rss]
    print(f"  NEWLY killed by the switch       : {len(extra)}")
    for f in extra:
        print(f"      {f}")
    print(f"  worst observed footprint {fp.max():.1f} MiB = "
          f"{fp.max() / floor:.6f} of the floor")
    print(f"  headroom at the floor    {floor - fp.max():.1f} MiB")
    try:
        import z3
        d, f_, r_, fl = z3.Reals("derived footprint rss floor")
        cap = z3.If(d > fl, d, fl)
        sv = z3.Solver()
        sv.add(fl > 0, f_ >= 0, r_ >= 0, f_ <= fl, f_ > cap)
        res = sv.check()
        print(f"\nz3 REDUCTION: a file whose footprint is AT OR BELOW the floor "
              f"being killed is {res}.")
        print("  THIS IS NEAR-TAUTOLOGICAL AND MUST NOT BE QUOTED AS A STRONG")
        print("  PROOF: the kill rule is footprint > max(derived, floor), which")
        print("  already implies footprint > floor. Its CONTENT is the")
        print("  reduction: with the floor in place the switch's whole safety")
        print("  question is the single empirical quantity measured above --")
        print("  the worst real footprint against the floor -- and nothing")
        print("  about the derived snapshot, which is the term that moved by a")
        print("  factor of 1.631 over 90 s and refused a clean commit.")
    except ImportError:
        print("\nz3 unavailable: the reduction is UNCHECKED")

    import json
    art = REPO / "bench" / "logs" / "footprint_vs_rss_2026-12-10.json"
    art.parent.mkdir(parents=True, exist_ok=True)
    art.write_text(json.dumps({"rows": rows, "floor_mib": floor,
                               "k_above": k, "n_files": n}, indent=2),
                   encoding="utf-8")
    print(f"\nrows written to {art.relative_to(REPO)}")

    print(f"\nVERDICT: the switch {'DOES' if extra else 'DOES NOT'} tighten the "
          f"gate on this sample.")
    return 0 if not extra else 1


if __name__ == "__main__":
    raise SystemExit(main())
