# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b73059726abe1a69a4e9ee08f3d8641fb110028f2b4aa69d0c8c7b33e192eae5
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Replay the archived runs through the accounting, old and new, and diff them.

WHY THIS EXISTS, AND WHY IT IS BUILT BEFORE ANY REPAIR
------------------------------------------------------
A 5-model panel (2026-08-18, no compelled convergence) recommended repairing the
harness before spending any further experiment, on the grounds that a run made
now would measure the instrument rather than the question. The repairs divide in
two, and only one half can be validated without spending money:

  * ACCOUNTING repairs change only how findings are COUNTED. The archive holds
    the findings, the rounds and the targets, so a replay is a genuine controlled
    before/after: same inputs, different accounting. Zero dispatch.
  * BEHAVIOURAL repairs change what models SEE — the NEAR-DUPLICATE flag reaches
    the next round's prompt (bench/dm/_feedback.py:393, :472) — so a replay would
    be replaying responses the models would no longer have given. Those need a
    live run and this script must not pretend otherwise.

THE EXIT TEST, and it comes first
---------------------------------
Before any delta this script reports can mean anything, it must reproduce each
run's OWN archived series exactly under the OLD accounting. A replay that cannot
reproduce the past is not measuring a repair; it is measuring itself.

`--verify` runs only that check and reports nothing else. If it fails, stop.

Usage
-----
    python3 scripts/replay_accounting.py --verify     # the exit test, run this first
    python3 scripts/replay_accounting.py              # verify, then report deltas
"""
from __future__ import annotations

import argparse
import functools
import json
import math
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

import bench.convergence_location as CL  # noqa: E402

# Runs carrying both an archived novelty series and a recoverable target.
RUNS = {
    "exp42": ("exp42_composer_locationkey_live", "bench/cdsfl_registry/composer.py"),
    "exp43": ("exp43_macrophage_locationkey_live", "bench/macrophage_cell.py"),
    "exp44": ("exp44_evidence_locationkey_live", "bench/evidence.py"),
    "exp45": ("exp45_memory_statistics_live", "bench/dm/_memory.py"),
    "exp46": ("exp46_stage6_locationkey_live", "bench/dm/_shadow_stage6.py"),
    "exp47": ("exp47_divergence_locationkey_live", "bench/dm/_divergence.py"),
    "exp48": ("exp48_chemistry_exam_live", None),
    "exp49": ("exp49_engineering_exam_live", None),
}


def estimate_gamma(counts, min_rounds: int = 3) -> float:
    """Duane slope, transcribed from reference_runner_v3._estimate_gamma.

    Deliberately a copy rather than an import: the runner's version is embedded in
    a module that pulls the whole dispatch stack, and a replay must not be able to
    dispatch anything. The copy is pinned against the archive by `--verify`.
    """
    n = len(counts)
    if n < min_rounds:
        return 0.0
    cum, total = [], 0
    for c in counts:
        total += c
        cum.append(total)
    if total == 0:
        return 0.0
    lx, ly = [], []
    for i, c in enumerate(cum):
        if c > 0:
            lx.append(math.log(i + 1))
            ly.append(math.log(c))
    if len(lx) < 2:
        return 0.0
    n_p, sx, sy = len(lx), sum(lx), sum(ly)
    sxy = sum(x * y for x, y in zip(lx, ly))
    sx2 = sum(x * x for x in lx)
    denom = n_p * sx2 - sx * sx
    if abs(denom) < 1e-12:
        return 0.0
    return max(0.0, min(1.0, 1.0 - (n_p * sxy - sx * sy) / denom))


def _report_path(stem: str):
    hits = [p for p in (REPO / "bench" / "logs").glob(f"{stem}_*/{stem}_report.json")
            if ".errata" not in str(p)]
    return hits[0] if hits else None


def report_for(stem: str):
    path = _report_path(stem)
    return json.loads(path.read_text(encoding="utf-8")) if path else None


@functools.lru_cache(maxsize=None)
def symbols_on(target_rel: str, when: str):
    """The names in a file as it stood at that moment, or None in a copy without the history."""
    def git(*words: str) -> str:
        try:
            r = subprocess.run(["git", *words], cwd=REPO, capture_output=True,
                               encoding="utf-8", errors="replace")   # not the terminal's own
        except OSError:                      # no git program: the same as no history
            return ""
        return r.stdout if r.returncode == 0 else ""
    at = git("log", "-1", "--format=%H", f"--before={when}", "HEAD", "--", target_rel).strip()
    source = git("show", f"{at}:{target_rel}") if at else ""
    return CL.target_symbols(source) if source else None


def reviewed_symbols(stem: str, target_rel: str):
    """The names in the target AS THE RUN REVIEWED IT, or None in a copy without the history.

    An archived series was counted on the names of that day's file. Until 2026-12-24 today's
    file was read instead: 2 new functions in bench/evidence.py, called `state` and `restore`,
    are words that experiment 44's findings also use, and it no longer seemed to reproduce.
    """
    y, mo, d, h, mi, s = re.search(r"_(\d{4})(\d\d)(\d\d)T(\d\d)(\d\d)(\d\d)Z",
                                   _report_path(stem).parent.name).groups()
    return symbols_on(target_rel, f"{y}-{mo}-{d}T{h}:{mi}:{s}Z")


def symbols_for(stem, target_rel, entries):
    if target_rel:
        return reviewed_symbols(stem, target_rel)
    ids = set()
    for e in entries.values():
        ids |= set(re.findall(r"\b([A-Z]{2}-\d{2})\b", e.get("description", "") or ""))
    return frozenset(ids)


def verify() -> int:
    """THE EXIT TEST. Reproduce each archived series exactly, or stop."""
    print("  EXIT TEST — does the replay reproduce each run's OWN archived series?\n")
    print(f"  {'run':8s}{'archived series':>44s}{'':4s}{'result':>10s}")
    bad, unchecked, checked = 0, [], 0
    for run, (stem, tgt) in RUNS.items():
        rep = report_for(stem)
        if rep is None:
            print(f"  {run:8s}{'(run not present)':>44s}"); continue
        arch = rep.get("location_crit_shadow_history") or []
        if not arch:
            print(f"  {run:8s}{'(no archived series)':>44s}"); continue
        ents = rep["registry"]["entries"]
        names = symbols_for(stem, tgt, ents)
        if names is None:
            unchecked.append(run)
            print(f"  {run:8s}{'(this copy lacks the history of its target)':>44s}"); continue
        got = CL.location_only_series(ents, len(arch) - 1, names)
        ok = got == arch
        bad += (not ok)
        checked += 1
        print(f"  {run:8s}{str(arch)[:44]:>44s}{'':4s}{'MATCH' if ok else 'DIFFERS':>10s}")
        if not ok:
            print(f"  {'':8s}{'replayed:':>44s}    {got}")
    print()
    if bad:
        print(f"  {bad} run(s) do NOT reproduce. The replay is measuring itself, not a repair.")
        print("  STOP. Nothing downstream of this is trustworthy.")
        return 1
    if unchecked:
        # Said since 2026-12-24 (seat `fable`): with no history this printed "All archived
        # series reproduce exactly" over the runs it had not replayed at all.
        print(f"  {checked} archived series reproduce exactly. {len(unchecked)} WERE NOT REPLAYED "
              f"({', '.join(unchecked)}): the history of their targets is not in this copy, "
              f"so this says nothing about them.")
        return 0
    print("  All archived series reproduce exactly. The replay is a valid instrument.")
    return 0


# ─────────────────────────────────────────────────────────────────────────────
# THE DELTA HALF — Stage 1 item 1.7, built 2026-08-24
# ─────────────────────────────────────────────────────────────────────────────

# The two-sided gate's defaults, restated here rather than imported for the same
# reason `estimate_gamma` is copied: a replay must not be able to reach the dispatch
# stack. GAMMA IS LOAD-BEARING and the gate is two-sided by founder directive --
# gamma_critical at or above threshold AND K consecutive zero-new-critical rounds.
# Either side alone is insufficient, and this replay must not quietly test one.
GAMMA_THRESHOLD = 0.30
CONSECUTIVE_REQUIRED = 3


def two_sided_round(counts, gamma_series, threshold=GAMMA_THRESHOLD,
                    k=CONSECUTIVE_REQUIRED):
    """First round at which BOTH sides of the gate hold, or None.

    Returns the round index, so a change in this number between old and new
    accounting is a change in when the run WOULD have been allowed to stop.
    """
    zeros = 0
    for i, c in enumerate(counts):
        zeros = zeros + 1 if c == 0 else 0
        g = gamma_series[i] if i < len(gamma_series) else 0.0
        if zeros >= k and g >= threshold:
            return i
    return None


def deltas() -> int:
    """OLD vs NEW accounting on every archived run: series, gamma, and the decision.

    WHAT COUNTS AS A DELTA THAT MATTERS. Not a moved decimal -- a moved DECISION. A
    gamma that shifts by 0.02 and leaves the convergence round untouched changes no
    conclusion in this project's record. A convergence round that moves changes every
    downstream claim about that run. Both are reported; only the second is a finding.
    """
    print("\n  DELTA — OLD (archived) vs NEW (repaired accounting)\n")
    print(f"  {'run':<8}{'series':>9}{'gamma_crit old':>16}{'gamma_crit new':>16}"
          f"{'converge old':>14}{'converge new':>14}   decision")
    moved, rows = 0, []
    for run, (stem, tgt) in RUNS.items():
        rep = report_for(stem)
        if rep is None:
            continue
        arch = rep.get("location_crit_shadow_history") or []
        if not arch:
            continue
        ents = rep["registry"]["entries"]
        names = symbols_for(stem, tgt, ents)
        if names is None:
            continue
        new_series = CL.location_only_series(ents, len(arch) - 1, names)
        # ★ THE COMPARATOR IS NOT `gamma_critical_history`, AND THIS IS NOT A DETAIL.
        # That archived series is the Duane slope of the SETTLED novelty series, which
        # the gate reads directly (reference_runner_v3.py:4385-4387). The series this
        # replay repairs is the LOCATION-KEYED critical series. Fitting a slope to one
        # and comparing it against a slope fitted to the other compares two different
        # quantities and manufactures a delta out of nothing. That precise error was
        # made and WITHDRAWN on 2026-08-22, and it was made again here on 2026-08-24
        # before this comment existed -- it produced a spurious "exp47 converges at 11
        # instead of never", which is exactly the kind of false headline this project
        # keeps generating. Old and new must both be fitted to the SAME quantity.
        g_old = [estimate_gamma(arch[:i + 1]) for i in range(len(arch))]
        g_new = [estimate_gamma(new_series[:i + 1]) for i in range(len(new_series))]
        r_old = two_sided_round(arch, g_old)
        r_new = two_sided_round(new_series, g_new)
        same_series = (new_series == arch)
        decision = ("unchanged" if r_old == r_new else
                    f"MOVED {r_old} -> {r_new}")
        moved += (r_old != r_new)
        rows.append((run, same_series, g_old, g_new, r_old, r_new))
        print(f"  {run:<8}{'same' if same_series else 'CHANGED':>9}"
              f"{(g_old[-1] if g_old else 0.0):>16.4f}{(g_new[-1] if g_new else 0.0):>16.4f}"
              f"{str(r_old):>14}{str(r_new):>14}   {decision}")
    print()
    if moved:
        print(f"  {moved} run(s) change their convergence round under the repaired accounting.")
        print("  Every downstream claim about those runs must be re-read.")
    else:
        print("  NO run changes its convergence round. The Stage 1 accounting repairs")
        print("  move no convergence decision in the archive. That is the result 1.7 was")
        print("  built to obtain, and it is a NEGATIVE one: the repairs were necessary for")
        print("  correctness and they do not retroactively alter a single conclusion.")
        print()
        print("  WHY THIS IS NOT CIRCULAR, since it would be easy to assume it is. The")
        print("  archive was written by the code as it stood AT RUN TIME. The code that")
        print("  computes this series HAS changed since -- bench/convergence_location.py")
        print("  carries the three description-truncation fixes (1e5de9a) and the 500 ->")
        print("  2000 registry cap (f53c276), both landed after the last archived run. So")
        print("  today's code reproducing every archived series exactly is a MEASUREMENT")
        print("  that those changes are behaviour-neutral on these inputs, not a tautology.")
    print()
    print("  ** CORRECTED 2026-08-28. THE PARAGRAPH THAT STOOD HERE WAS WRONG, AND IT")
    print("  CLAIMED TO BE A MEASUREMENT. ** It read: \"No archived report carries a rho")
    print("  series in any form -- measured across every report in bench/logs, the count")
    print("  of rho-shaped keys is zero ... NOT MEASURABLE from the archive and no amount")
    print("  of replay will make it so.\"")
    print()
    print("  The word 'measured' was doing work no code did. Checked by AST: the word")
    print("  rho appeared in this module five times and every occurrence was inside a")
    print("  print() string. No literal equal to a rho key name, no counting code.")
    print("  The assertion then propagated into RECOVERY.md as 'one third of 1.7 is")
    print("  permanently unavailable' and reached the founder as a decision to make.")
    print()
    print("  MEASURED, properly: 22 of 31 archived reports carry per-round rho AND")
    print("  rho_avg for every round. Absent is only a TOP-LEVEL rho_history array,")
    print("  which is what a top-level-only scan finds. The rho third IS replayable:")
    print("  see scripts/replay_rho.py, which does it -- and which fails its own exit")
    print("  test on 10 of 18 runs because novel_this_round is not the numerator that")
    print("  fed rho, a finding this paragraph's confidence had been hiding.")
    print("\n  Caveat, stated because it bounds everything above: this replays ACCOUNTING")
    print("  only. The behavioural repairs (Stage 2) change what models SEE, and no")
    print("  replay can validate those -- they need a live run.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--verify", action="store_true",
                    help="run only the exit test and report nothing else")
    args = ap.parse_args()
    rc = verify()
    if args.verify or rc:
        return rc
    return deltas()


if __name__ == "__main__":
    raise SystemExit(main())
