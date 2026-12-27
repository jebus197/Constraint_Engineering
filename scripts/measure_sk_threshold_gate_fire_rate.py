#!/usr/bin/env python3
"""Measure how often the S_k admissibility threshold has ever REJECTED a fix.

WHY THIS SCRIPT EXISTS, AND WHY ITS ABSENCE WAS ITSELF A DEFECT
---------------------------------------------------------------
The figure "0 of 3816, Wilson 95% CI [0.0000, 0.0010]" was reported to the
founder on 2026-09-04 and again on 2026-09-05, and used as the justification for
a proposed change to the gate. Measured 2026-09-05: NO COMMITTED SCRIPT
REPRODUCED IT. The number lived only as prose in resources/RECOVERY.md line 155
and in experimental_notes/Morning_Roundup_2026-09-04b.md.

That breaches the founder ruling `measured-rate-travels-with-its-script`, issued
2026-09-04 -- one day before the figure was quoted. The ruling's own text records
that the project had already learned this lesson once, on 2026-09-01, and
repeated it on 2026-09-02. This was the third repeat. A number that exists only
as prose is a claim ABOUT evidence, not evidence, and a fix justified by an
unreproducible number is a fix justified by nothing.

WHAT THE GATE IS
----------------
`check_sk_threshold` decides whether a proposed fix is good enough to accept.
A fix scoring below S* is refused as being in the "Valley of Bad Fixes" -- good
enough to look like progress, bad enough to make things worse. The question this
script answers is simply: has that ever actually happened?

TWO INDEPENDENT ROUTES, because one route can be wrong in a way that looks right.

  ROUTE 1, structured records. `passes_threshold` is written at
  reference_runner_v3.py:9922, and ONLY inside the `tristate == SK_ADMISSIBLE`
  branch. A fix rejected for any other reason (error path, no score) arrives
  already marked and never reaches that line. So `passes_threshold == False` is
  the unambiguous signature of a genuine THRESHOLD rejection, and it cannot be
  confused with the other rejection kinds.

  ROUTE 2, run logs. The threshold branch is the only place that emits
  "(Valley of Bad Fixes)". The error path emits "REJECTED A=" instead. Counting
  both separates a gate that never fires from a gate that is never reached.

If the routes disagree, the disagreement is the finding and this script says so
rather than picking a favourite.

Usage:
    python3 scripts/measure_sk_threshold_gate_fire_rate.py [--logs-dir DIR] [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOGS = REPO_ROOT / "bench" / "logs"

# THESE MUST MATCH THE RUNNER'S EMITTED LINE FORMAT, NOT THE PHRASE.
#
# The first version of this script counted the bare substring
# "(Valley of Bad Fixes)" and found 11 hits, contradicting route 1. Every one of
# them was a MODEL DISCUSSING THE CONCEPT in a confer transcript or a panel
# patch -- files like confer_exp38_fix_review/*.json and
# panel_placement_20260904T030259Z/cc2.patch -- not a runner emission.
#
# That is phrase-mentions counted as events, and this project has made that exact
# error before: 1,577 phrase-mentions were once read as gate firings. A concept
# discussed in prose is not the concept occurring.
#
# So both patterns are anchored on the exact format the runner emits:
#   f"  S_k [{cid}]: REJECTED sk={sk:.3f} < S*={s_star:.3f} (Valley of Bad Fixes)"
#   f"  S_k [{cid}]: REJECTED A={A} ..."
THRESHOLD_REJECT_RE = re.compile(
    r"S_k \[[^\]]+\]:\s*REJECTED\s+sk=\d+\.\d+\s*<\s*S\*=\d+\.\d+\s*\(Valley of Bad Fixes\)"
)
ERROR_PATH_RE = re.compile(r"S_k \[[^\]]+\]:\s*REJECTED\s+A=")


def wilson_interval(k: int, n: int, z: float = 1.959963984540054):
    """Wilson score interval. Correct at k=0, where the normal approximation is not.

    Chosen deliberately: at k=0 a Wald interval gives the degenerate [0, 0],
    which would assert certainty the data cannot support.
    """
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = (z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def _walk_sk_results(obj):
    """Yield every sk_result dict found anywhere in a nested report structure.

    Reports have changed shape across runner versions, so this searches rather
    than assuming a path -- a hard-coded path that silently matched nothing is
    exactly how a 0 could be manufactured.
    """
    if isinstance(obj, dict):
        if "passes_threshold" in obj:
            yield obj
        for v in obj.values():
            yield from _walk_sk_results(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk_sk_results(v)


def tracked_under(logs_dir: Path) -> set[Path] | None:
    """The git-TRACKED files under `logs_dir`, or None if git cannot answer.

    WHY THIS EXISTS, task A2, 2026-09-10. `bench/logs/` is excluded by
    `.gitignore:41` with a small allow-list of report shapes, so the maintainer's
    working tree and a fresh `git clone` hold DIFFERENT corpora: 6,770 JSON files
    on disk here against 6,160 tracked, a gap of 610. Every figure measured over
    the on-disk corpus is therefore a figure no reader can reproduce, and one of
    them -- 4,142 archived gate records -- was pinned in a docstring and guarded
    by a test that consequently could not pass in any clone. It measured 3,507.

    THE ANSWER IS NOT TO DROP THE UNTRACKED EVIDENCE. That would be a removal
    with nothing measured to justify it, and 610 files of real archive is real.
    Both corpora are reported instead, and the REPRODUCIBLE one is what prose
    pins, because a number a reader cannot recompute is a claim about evidence
    rather than evidence.
    """
    try:
        out = subprocess.run(["git", "ls-files", "-z", "--", "."],
                             cwd=logs_dir, capture_output=True, text=True,
                             timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    return {(logs_dir / rel).resolve() for rel in out.stdout.split("\0") if rel}


#: Subtrees holding COPIES of the repository made for a panel seat's sandbox.
#: `bench/panel_sandbox.py:565` documents the 3 destination shapes. A file under
#: one of these is a copy of an artefact, not an artefact: counting it inflates
#: the corpus by however many seats happened to be dispatched.
HARVEST_DIRS = ("sandbox_harvest", "worktree_harvest", "panel_worktree_harvest")


def _is_harvest_copy(path: Path) -> bool:
    return any(part in HARVEST_DIRS for part in path.parts)


_DAY = re.compile(r"20\d\d-?[01]\d-?[0-3]\d")


def _begun_by(path: Path, logs_dir: Path, day: str) -> bool:
    """Does the file belong to a run begun by that day? Its folder's name says so; a folder
    without a day in its name is older than the habit of putting one there."""
    days = [d.replace("-", "") for d in _DAY.findall(path.relative_to(logs_dir).parts[0])]
    return not days or max(days) <= day.replace("-", "")


def route_1_structured(logs_dir: Path, only: set[Path] | None = None,
                       include_harvest_copies: bool = False, until: str | None = None):
    """Count passes_threshold True/False across archived JSON reports.

    `only`, when given, restricts the scan to that set of resolved paths -- the
    git-tracked subcorpus, so the figure is one a reader can reproduce. `until`, a day,
    leaves out every run begun after it, so a figure stated for that day stays true.

    A SEAT'S SANDBOX COPY IS NOT AN ARCHIVE RECORD, corrected 2026-09-30.
    Committing the falsifier-root-cause panel round put that round's harvest on
    disk, and the on-disk figure jumped 5086 -> 5972 while the tracked figure
    held at 4499. The +886 was NOT archive growth. Measured: excluding every
    harvest subtree returns EXACTLY 5086, the figure already stated in
    `sk_threshold_shadow`'s docstring, and all 886 surplus records come from the
    136 harvest JSONs that are BYTE-IDENTICAL (sha256) to files already tracked
    at their canonical paths -- the same gate results counted once as archive and
    again once per dispatched seat, 14.8359% inflation.

    THE GUARD TOLD ME TO DO THE WRONG THING, which is the part worth keeping.
    `test_stated_gate_count_matches_measurement_2026-09-07`'s docstring says "IF
    THIS TEST FAILS BECAUSE THE ARCHIVE GREW, THE TEST IS RIGHT AND THE PROSE IS
    STALE. Restate the claim with the new count AND recompute its interval." That
    is right in general and wrong here, because the archive had not grown. Obeying
    it would have published 5972 with a freshly-computed Clopper-Pearson interval
    around a number 14.8359% duplicate. The prose was correct; the instrument
    was counting copies. See `execute-do-not-grep` and
    [[feedback_verify_the_deciding_layer]] -- the deciding layer here is the
    corpus definition, not the arithmetic over it.

    SCOPE, and no further. All 886 come from ONE round,
    `falsifier_root_cause_2026-09-30`; every earlier harvest contributes 0,
    because earlier rounds harvested scripts and notes rather than gate-bearing
    reports. So no previously published figure was inflated: the defect was
    latent until a harvest first carried runner reports. Stated because
    `failure-scope-discipline` forbids generalising past what was measured.

    `include_harvest_copies=True` restores the old behaviour for anyone who
    genuinely wants to measure what a seat saw inside its sandbox.
    """
    true_n = false_n = 0
    files_with_field = 0
    files_scanned = 0
    per_run = Counter()
    harvest_skipped = 0

    for path in sorted(logs_dir.rglob("*.json")):
        if not include_harvest_copies and _is_harvest_copy(path):
            harvest_skipped += 1
            continue
        if only is not None and path.resolve() not in only:
            continue
        if until and not _begun_by(path, logs_dir, until):
            continue
        files_scanned += 1
        try:
            data = json.loads(path.read_text())
        except Exception:
            continue
        found_here = 0
        for res in _walk_sk_results(data):
            v = res.get("passes_threshold")
            if v is True:
                true_n += 1
                found_here += 1
            elif v is False:
                false_n += 1
                found_here += 1
                per_run[path.parent.name] += 1
        if found_here:
            files_with_field += 1

    return {
        "files_scanned": files_scanned,
        "files_with_field": files_with_field,
        "passes_true": true_n,
        "passes_false": false_n,
        "total": true_n + false_n,
        "runs_with_a_rejection": dict(per_run),
        "harvest_copies_skipped": harvest_skipped,
    }


def route_2_logs(logs_dir: Path, until: str | None = None):
    """Count the log line only the threshold branch can emit."""
    threshold_rejects = 0
    error_path_rejects = 0
    files_scanned = 0

    patterns = ("*.log", "*.txt", "*.jsonl")
    for pattern in patterns:
        for path in sorted(logs_dir.rglob(pattern)):
            if until and not _begun_by(path, logs_dir, until):
                continue
            files_scanned += 1
            try:
                text = path.read_text(errors="ignore")
            except Exception:
                continue
            threshold_rejects += len(THRESHOLD_REJECT_RE.findall(text))
            error_path_rejects += len(ERROR_PATH_RE.findall(text))

    return {
        "files_scanned": files_scanned,
        "threshold_rejections": threshold_rejects,
        "error_path_rejections": error_path_rejects,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--logs-dir", type=Path, default=DEFAULT_LOGS)
    ap.add_argument("--json", action="store_true", help="emit machine-readable output")
    ap.add_argument("--tracked-only", action="store_true",
                    help="measure only git-tracked archive files, so the figure "
                         "is reproducible from a fresh clone")
    ap.add_argument("--until", metavar="YYYY-MM-DD",
                    help="leave out every run begun after this day")
    args = ap.parse_args(argv)

    if not args.logs_dir.is_dir():
        print(f"no such logs dir: {args.logs_dir}", file=sys.stderr)
        return 2

    tracked = tracked_under(args.logs_dir)
    r1 = route_1_structured(args.logs_dir, only=tracked if args.tracked_only else None,
                            until=args.until)
    r2 = route_2_logs(args.logs_dir, until=args.until)

    # BOTH CORPORA, ALWAYS, so the 2 can never be confused for each other.
    r1_tracked = (r1 if args.tracked_only
                  else route_1_structured(args.logs_dir, only=tracked, until=args.until)) \
        if tracked is not None else None

    k = r1["passes_false"]
    n = r1["total"]
    lo, hi = wilson_interval(k, n)

    result = {
        "route_1_structured_records": r1,
        "route_2_run_logs": r2,
        "fire_rate": {
            "rejections": k,
            "checks": n,
            "proportion": (k / n) if n else None,
            "wilson_95_ci": [lo, hi],
        },
        "routes_agree": (k == 0) == (r2["threshold_rejections"] == 0),
        "corpus": ("git-tracked only" if args.tracked_only else "everything on disk")
        + (f", runs begun by {args.until}" if args.until else ""),
        "tracked_subcorpus": ({"checks": r1_tracked["total"],
                               "rejections": r1_tracked["passes_false"],
                               "files_scanned": r1_tracked["files_scanned"]}
                              if r1_tracked is not None else None),
    }

    if args.json:
        print(json.dumps(result, indent=2))
        return 0

    print("S_k threshold gate — has it ever rejected a fix?")
    print("=" * 66)
    print(f"CORPUS: {result['corpus']}")
    if r1_tracked is not None and not args.tracked_only:
        print(f"  git-tracked subcorpus, the figure a fresh clone reproduces: "
              f"{r1_tracked['passes_false']} of {r1_tracked['total']}")
        print(f"  on-disk corpus includes {r1['files_scanned'] - r1_tracked['files_scanned']} "
              f"JSON file(s) no clone has; prose must pin the tracked figure")
    print()
    print("ROUTE 1, structured records (passes_threshold field)")
    print(f"  JSON files scanned          : {r1['files_scanned']}")
    print(f"  files carrying the field    : {r1['files_with_field']}")
    print(f"  passes_threshold == True    : {r1['passes_true']}")
    print(f"  passes_threshold == False   : {r1['passes_false']}   <-- threshold rejections")
    print()
    print("ROUTE 2, run logs (the line only the threshold branch emits)")
    print(f"  text files scanned          : {r2['files_scanned']}")
    print(f"  runner threshold-rejection lines : {r2['threshold_rejections']}")
    print(f"  runner error-path lines          : {r2['error_path_rejections']}")
    print()
    if n:
        print(f"FIRE RATE: {k} of {n}  = {100.0 * k / n:.4f}%")
        print(f"  Wilson 95% CI: [{lo:.4f}, {hi:.4f}]")
    else:
        print("FIRE RATE: no threshold checks found at all — the gate was never REACHED,")
        print("  which is a different claim from 'never fired'. Do not report a rate.")
    print()
    if result["routes_agree"]:
        print("The 2 routes AGREE.")
    else:
        print("*** THE 2 ROUTES DISAGREE. That disagreement is the finding. ***")
        print(f"    structured says {k} rejections; logs say {r2['threshold_rejections']}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
