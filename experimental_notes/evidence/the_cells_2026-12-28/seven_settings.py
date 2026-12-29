"""3 measurements behind the settings that simulated runs type and the 3 paid runs of 2026-12-28 did not have.

quiet    How early 3 rounds in a row bring no new serious finding, counted by place alone (the paid runs) and by place
         and content together (`hierarchical_novelty_convergence`, the simulated runs). The runner's own 2 functions,
         on the last state of the registers. And, in the 2 exams on texts, which findings only the 2nd count calls new.
         The runs of July were ended by the count by place, so the figure of the other 1 is a floor.
rare     How many archived findings the marking of rare triggers takes for such a one (`latent_tagger_enabled`; with
         `severity_calibration_enabled` it lowers a proven finding below critical), on texts and on code.
control  What the control on a corrected text answered (`discrimination_control_ask`), and the largest share of a
         run's findings that ended with a mechanical fault, which a pause for a person needs to reach a half.

usage: seven_settings.py ARCHIVE_ROOT [CODE_ROOT]    (ARCHIVE_ROOT holds bench/logs; each run is counted once)
"""
import collections
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARCHIVE = Path(sys.argv[1]).resolve()
CODE = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE.parents[2]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())       # or the import writes into a tracked log
sys.path[:0] = [str(CODE), str(CODE / "bench"),
                str(ARCHIVE / "experimental_notes/evidence/the_10_repairs_2026-12-26")]

import registers                                                                    # noqa: E402
from scipy.stats import binomtest                                                   # noqa: E402
from statsmodels.stats.proportion import proportion_confint                         # noqa: E402

import bench.reference_runner_v3 as runner                                          # noqa: E402
from bench.convergence_location import finding_locations, hierarchical_novelty_series, target_symbols  # noqa: E402
from bench.latent_tagger import tag_entry                                           # noqa: E402
from bench.score_exam import load_run, reviewed_text                                # noqa: E402


def share(k: int, n: int) -> str:
    """`k of n` with the exact 95 % interval, worked out by scipy and by statsmodels."""
    a = binomtest(k, n).proportion_ci(0.95, "exact")
    b = proportion_confint(k, n, 0.05, "beta")
    b = (0.0 if k == 0 else b[0], 1.0 if k == n else b[1])
    assert abs(a.low - b[0]) < 1e-9 and abs(a.high - b[1]) < 1e-9, (a, b)
    return f"{k} of {n} = {k / n:.4f} [{a.low:.4f}, {a.high:.4f}]"


def quiet() -> None:
    first = collections.defaultdict(list)
    for run in sorted((ARCHIVE / "bench/logs").glob("exp4[4-9]_*_live_2026*Z")) + sorted(
            (ARCHIVE / "bench/logs").glob("orchestrator_sim_20261225T234012Z")):
        report, _ = load_run(run)
        entries = report["registry"]["entries"]
        text = reviewed_text(run, report) or ""
        source = ARCHIVE / str(report.get("target_file", ""))
        text = text or (source.read_text(encoding="utf-8") if source.is_file() else "")
        names = target_symbols(text) if text else frozenset()
        last = max([e.get("open_since_round") or 0 for e in entries.values()]
                   + [len(report.get("location_crit_shadow_history") or []) - 1])

        def count(some: dict) -> dict:
            return {"by place": runner._location_keyed_critical_series(
                        type("Register", (), {"entries": some})(), last, names),
                    "by place and content": hierarchical_novelty_series(
                        some, last, names, critical_threshold=0.7, within_threshold=0.20)}

        counted = count(entries)
        print(f"  {run.name}: {len(names)} names in the text or code")
        for how, series in counted.items():
            end = next((r for r in range(2, len(series)) if series[r - 2:r + 1] == [0, 0, 0]), None)
            first[how].append(end)
            print(f"     {how:21} {series}  3 quiet rounds after round {end}")
        so_far, before = {}, count({})
        for cid in sorted(entries, key=lambda c: (entries[c].get("open_since_round") or 0, c)) if "exam" in run.name else ():
            so_far[cid], here = entries[cid], finding_locations(entries[cid].get("description") or "", names)
            now = count(so_far)
            if sum(now["by place"]) == sum(before["by place"]) and now != before:
                print(f"     only the 2nd count calls {cid} new, on {sorted(here)}. Before it, there:", *(
                    c for c, e in so_far.items()
                    if c != cid and here & finding_locations(e.get("description") or "", names)))
            before = now
    for how, ends in first.items():
        print(f"  {how}: 3 quiet rounds in {share(sum(e is not None for e in ends), len(ends))} runs")


def rare() -> None:
    n = collections.Counter()
    for _, report, entries in registers.registers():
        kind = "text" if str(report.get("target_file") or "").endswith((".md", ".txt")) else "code"
        for entry in entries.values():
            e = {k: v for k, v in entry.items() if k not in ("latent", "latent_source", "finding_category")}
            tag_entry(e)
            n[kind, (e.get("severity") or 0) >= 0.7, bool(e.get("latent"))] += 1
    for kind in ("text", "code"):
        for serious in (True, False):
            k = n[kind, serious, True]
            print(f"  on {kind}, severity {'0.7 or more' if serious else 'below 0.7'}: marked "
                  f"{share(k, k + n[kind, serious, False])}")


def control() -> None:
    n, faults = collections.Counter(), []
    for path, report, entries in registers.registers():
        said = [(e.get("discrimination") or {}).get("outcome") for e in entries.values()]
        n.update(s for s in said if s)
        marked = sum(bool(e.get("mechanical_fault")) for e in entries.values())
        if marked:
            faults.append((marked / len(entries), marked, len(entries), path.parent.name))
    print("  answers:", dict(n))
    decided = n["DISCRIMINATES"] + n["NO_DISCRIMINATION"]
    print("  of the decided ones the test fired on the corrected text as well:", share(n["NO_DISCRIMINATION"], decided))
    print("  largest shares of a run's findings that ended with a mechanical fault:")
    for part, marked, of, name in sorted(faults, reverse=True)[:3]:
        print(f"     {marked} of {of} = {part:.4f}  {name}")


if __name__ == "__main__":
    for measure in (quiet, rare, control):
        print(measure.__name__.upper())
        measure()
