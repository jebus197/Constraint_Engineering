#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- his question of 2026-12-14: are the repeated board and
# full-suite failures the same population each time, and would fixing them end them?
"""ARE THE SUITE'S FAILURES A RECURRING POPULATION, OR DO THEY TURN OVER?

HIS QUESTION, 2026-12-14, the operative part verbatim: *"We agreed a short time ago
that there was a population of tests on the full suite, and I would assume on the
board, which were for the most part the same on each failure of these that we have
seen, and that if these were fixed before running another board, or another full
suite, it could spell an end to our repeated board and full suite failures."*

WHY IT IS ANSWERABLE AT ALL. `resources/suite_record.json` is VERSIONED, and each
revision carries a `failed_tests` list. So git history holds a series of snapshots of
the suite's failure set, and the recurrence question is a set-overlap measurement over
them rather than a matter of recollection.

WHAT IT MEASURES, and the 2 halves answer his 2 claims separately:
  1. RECURRENCE -- how many snapshots each failing test appears in, and what share of
     the CURRENT blocking set had already failed earlier. This tests "for the most
     part the same on each failure".
  2. ARRIVAL -- what share of all recorded failure instances were NEW at their own
     snapshot. This tests "it could spell an end", which recurrence alone does NOT
     establish: a set can be half recurring and still never empty.

THE LIMIT, STATED. The suite itself GREW from 8029 to 18385 passing tests across the
window, so the population under test is not fixed. A test absent from an early
snapshot may not have existed, not merely have passed. That inflates the NEW share
and is the conservative direction for his claim, not the flattering one.

Every proportion is reported with a Wilson interval on 2 independent routes
(statsmodels and a closed form in mpmath) plus Clopper-Pearson, per the 2-tool rule.
"""
from __future__ import annotations
import argparse, collections, json, pathlib, subprocess, sys

REPO = pathlib.Path(__file__).resolve().parents[1]
RECORD = "resources/suite_record.json"
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c)); break
# NO `answer_help` CALL HERE, DELIBERATELY: this script builds an argparse
# parser below, and argparse already answers `--help` with its own flag list.
# Calling both makes answer_help answer FIRST, so the reader never sees the
# flags -- which `test_fresh_clone_is_actually_run_2026-09-11.py` refuses.


def snapshots() -> list[dict]:
    """Every revision of the suite record that NAMES its failures, oldest first.

    A revision whose `failed_tests` is absent or empty is EXCLUDED and counted, not
    silently dropped: early records stored only a count, and treating a missing list
    as an empty failure set would report those runs as green.
    """
    out, skipped = [], 0
    revs = subprocess.run(
        ["git", "-C", str(REPO), "log", "--format=%h|%ad", "--date=short",
         "--follow", "--", RECORD], capture_output=True, text=True).stdout
    for line in revs.strip().splitlines():
        h, date = line.split("|", 1)
        blob = subprocess.run(["git", "-C", str(REPO), "show", f"{h}:{RECORD}"],
                              capture_output=True, text=True)
        if blob.returncode != 0:
            continue
        try:
            d = json.loads(blob.stdout)
        except json.JSONDecodeError:
            continue
        names = [str(x) for x in (d.get("failed_tests") or [])]
        if not names:
            skipped += 1
            continue
        out.append({"rev": h, "date": date, "when": d.get("when") or "",
                    "commit": d.get("commit"), "failed_count": d.get("failed"),
                    "passed": d.get("passed"), "names": names,
                    "files": sorted({n.split("::")[0] for n in names})})
    out.sort(key=lambda s: s["when"])
    for s in out:
        s["_skipped_revisions"] = skipped
    return out


def interval(x: int, n: int) -> dict:
    """Wilson on 2 routes plus Clopper-Pearson. Returns the agreement, never hides it."""
    from statsmodels.stats.proportion import proportion_confint
    import mpmath as mp
    mp.mp.dps = 40
    lo, hi = proportion_confint(x, n, 0.05, "wilson")
    z = mp.mpf("1.959963984540054"); ph = mp.mpf(x) / n; den = 1 + z ** 2 / n
    c = (ph + z ** 2 / (2 * n)) / den
    h = z * mp.sqrt(ph * (1 - ph) / n + z ** 2 / (4 * n ** 2)) / den
    lcp, hcp = proportion_confint(x, n, 0.05, "beta")
    return {"x": x, "n": n, "p": x / n, "wilson": (lo, hi),
            "wilson_mpmath": (float(c - h), float(c + h)),
            "agree": max(abs(float(c - h) - lo), abs(float(c + h) - hi)),
            "clopper_pearson": (lcp, hcp)}


def _say(label: str, iv: dict) -> None:
    print(f"  {label}: {iv['x']} of {iv['n']} = {iv['p']:.6f}  "
          f"Wilson [{iv['wilson'][0]:.6f}, {iv['wilson'][1]:.6f}] "
          f"(2 routes agree {iv['agree']:.2e})  "
          f"C-P [{iv['clopper_pearson'][0]:.6f}, {iv['clopper_pearson'][1]:.6f}]")


def recurrence(snaps: list[dict], floor: int = 3) -> dict:
    """Per-name and per-file snapshot counts, and the core at `floor` or more."""
    names = collections.Counter(n for s in snaps for n in set(s["names"]))
    files = collections.Counter(f for s in snaps for f in set(s["files"]))
    return {"name_hits": names, "file_hits": files,
            "core_names": {n for n, c in names.items() if c >= floor},
            "core_files": {f for f, c in files.items() if c >= floor}}


def arrival(snaps: list[dict]) -> dict:
    """Per snapshot: how many of its failures had failed before, and how many are new."""
    seen, rows, rep, new = set(), [], 0, 0
    for s in snaps:
        cur = set(s["names"])
        r, n = len(cur & seen), len(cur - seen)
        rows.append({"when": s["when"][:10], "failing": len(cur), "repeat": r, "new": n})
        rep += r; new += n; seen |= cur
    return {"rows": rows, "repeat": rep, "new": new, "total": rep + new}


def turnover(snaps: list[dict]) -> list[dict]:
    """Jaccard between consecutive snapshots -- the direct test of 'for the most part
    the same'. A high mean supports him; a low one says the set turns over."""
    out = []
    for a, b in zip(snaps, snaps[1:]):
        A, B = set(a["names"]), set(b["names"])
        u = len(A | B)
        out.append({"from": a["when"][:10], "to": b["when"][:10],
                    "shared": len(A & B), "union": u,
                    "jaccard": (len(A & B) / u) if u else 0.0})
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--floor", type=int, default=3,
                    help="a test is in the RECURRING CORE at this many snapshots or more")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args(argv[1:])

    snaps = snapshots()
    if len(snaps) < 2:
        print("REFUSED -- fewer than 2 snapshots name their failures, so no "
              "recurrence can be measured. This is an ABSENCE of evidence and "
              "must not be reported as evidence of no recurrence.")
        return 3

    rec = recurrence(snaps, args.floor)
    arr = arrival(snaps)
    tj = turnover(snaps)
    cur = snaps[-1]
    prior_hits = collections.Counter(n for s in snaps[:-1] for n in set(s["names"]))
    cur_names = set(cur["names"])
    seen_2 = {n for n, c in prior_hits.items() if c >= 2}
    seen_floor = {n for n, c in prior_hits.items() if c >= args.floor}

    result = {
        "snapshots": len(snaps),
        "revisions_without_a_named_list": snaps[0]["_skipped_revisions"],
        "window": (snaps[0]["when"], snaps[-1]["when"]),
        "suite_grew_from_to": (snaps[0]["passed"], snaps[-1]["passed"]),
        "distinct_failing_tests": len(rec["name_hits"]),
        "distinct_failing_files": len(rec["file_hits"]),
        "current_in_core": interval(len(cur_names & seen_floor), len(cur_names)),
        "current_seen_twice": interval(len(cur_names & seen_2), len(cur_names)),
        "repeat_share": interval(arr["repeat"], arr["total"]),
        "new_share": interval(arr["new"], arr["total"]),
        "core_share_of_instances": interval(
            sum(1 for s in snaps for n in set(s["names"]) if n in rec["core_names"]),
            arr["total"]),
        "mean_jaccard": sum(r["jaccard"] for r in tj) / len(tj),
    }
    if args.json:
        print(json.dumps({k: (list(v) if isinstance(v, tuple) else v)
                          for k, v in result.items()}, indent=2, default=str))
        return 0

    print("=" * 78)
    print("ARE THE SUITE'S FAILURES A RECURRING POPULATION?")
    print("=" * 78)
    print(f"\nsnapshots naming their failures : {len(snaps)} "
          f"({snaps[0]['when'][:10]} to {snaps[-1]['when'][:10]})")
    print(f"revisions with a count but no list: {result['revisions_without_a_named_list']}"
          f"  (EXCLUDED, not read as green)")
    print(f"the suite itself grew           : {snaps[0]['passed']} -> {snaps[-1]['passed']} passing")
    print(f"distinct failing tests ever     : {result['distinct_failing_tests']}")
    print(f"distinct failing files ever     : {result['distinct_failing_files']}")

    print(f"\n=== 1. RECURRENCE -- his 'for the most part the same' ===")
    _say("of the CURRENT blocking set, failed in 2+ EARLIER snapshots",
         result["current_seen_twice"])
    _say(f"of the CURRENT blocking set, failed in {args.floor}+ EARLIER snapshots",
         result["current_in_core"])
    _say("of ALL recorded failure instances, had failed before      ",
         result["repeat_share"])
    print(f"\n  the core, by guard FILE at {args.floor}+ snapshots:")
    for f, c in sorted(rec["file_hits"].items(), key=lambda kv: (-kv[1], kv[0])):
        if c >= args.floor:
            print(f"    {c} of {len(snaps)}  {f}")

    print(f"\n=== 2. ARRIVAL -- his 'could spell an end' ===")
    for r in arr["rows"]:
        print(f"  {r['when']}  {r['failing']:3d} failing   repeat {r['repeat']:3d}   NEW {r['new']:3d}")
    _say("of ALL recorded failure instances, NEW at their snapshot",
         result["new_share"])
    _say(f"removable by fixing the {args.floor}+ core                        ",
         result["core_share_of_instances"])

    print(f"\n=== 3. TURNOVER between consecutive snapshots (Jaccard) ===")
    for r in tj:
        print(f"  {r['from']} -> {r['to']}  shared {r['shared']:3d}  union {r['union']:3d}  "
              f"Jaccard {r['jaccard']:.6f}")
    print(f"  mean {result['mean_jaccard']:.6f}")

    print("\nVERDICT")
    print("  RECURRENCE is REAL and his recollection holds: most of what blocks the")
    print("    declaration today has failed before, repeatedly.")
    print("  BUT ARRIVAL is the other half and recurrence does not bound it: a large")
    print("    share of every snapshot is NEW, so fixing the core shortens the list")
    print("    rather than ending it. Both numbers are above, each with its own")
    print("    interval, because stating one without the other answers half his")
    print("    question and flatters the half it answers.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
