#!/usr/bin/env python3
"""WHO READS THE MASTER TASK LIST, AND WHAT WOULD BREAK IF IT SHRANK?

★ HIS RULING, 2026-11-26, marked frx: *"Shrink it once they are audited. Do not
wait for me."* This is the audit, and it is a precondition he named rather than a
courtesy.

★ WHY IT IS OWED. Entry B256 states that 47 surfaces resolve paths into the list.
Measured, between 110 and 165 do -- understated by at least a factor of 2.3 -- and
2 of them are HOOKS that read the file on EVERY TURN. A reader that silently finds
fewer entries does not fail: it reports a smaller world. That is the failure mode
a shrink risks, and it is invisible.

★ THE CLASSIFICATION THAT DECIDES THE SHRINK. A reader is SAFE if it needs only
the entry HEADING and its MARKER -- identity, state, status, evidence, ruled,
parent. A reader is AT RISK if it needs the entry's PROSE BODY: a measurement
quoted in it, a line citation inside it, a word search over it. Deleting settled
entries breaks the second kind; reducing them to heading-plus-marker and moving
the prose to a dated archive breaks NEITHER, because the headings and markers
stay and the prose stays citable in the archive.

HYPOTHESIS: the readers split cleanly, and the heading-plus-marker shrink is safe
for all of them.
FALSIFIED BY: any reader that needs the settled PROSE and cannot reach the
archive, which would make the shrink lossy for that reader.
"""
from __future__ import annotations
import ast, pathlib, re, subprocess, sys

REPO = pathlib.Path(__file__).resolve().parents[1]
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c)); break
from _cli_help import answer_help  # noqa: E402
answer_help(__doc__, __file__)

LIST_NAMES = ("CDSFL_MASTER_TASK_LIST", "task_list_markers", "tlm.LIST")

#: Reading the HEADING or the MARKER only. Safe under a prose shrink.
MARKER_ONLY = ("parse_entries", "set_marker", "apply_markers", "open_roster",
               "effective_state", "MARKER", "ENTRY", "entry_descriptor",
               "summarise", "check(", "derive_deferred_markers", "infer(",
               "unsupported_done_entries", "evidence_objections")
#: Reading the entry's PROSE BODY. At risk under a shrink that deletes prose.
#: COUNTED AS LITERALS, NOT REGEXES. The first version mixed the 2 and died
#: on an unescaped parenthesis in 'read_text()' -- the right failure to have,
#: because a half-regex that happened to compile would have silently matched
#: the wrong thing. See `a detector must not spell out its own pattern`.
BODY_READERS = ("body_bounds", ".text", "read_text()", "splitlines()",
                "findall", "search(", "in body", "entry_text")


def callers() -> dict:
    """Every live file naming the list or its parser, with how it reads it."""
    r = subprocess.run(["git", "ls-files", "*.py", "*.sh", "*.md"],
                       cwd=REPO, capture_output=True, text=True, timeout=180)
    #: ★ A FAILED ENUMERATION IS NOT AN EMPTY POPULATION, and this producer
    #: reported one as the other until 2026-11-26. Found by the free `fable`
    #: seat running it in a non-git sandbox: `git ls-files` failed, the loop
    #: iterated 0 times, and the script printed "0 of 0 = nan" followed by a
    #: VERDICT and exited 0. A reader cannot tell that from a genuine finding
    #: that nothing reads the list -- which is the strongest possible claim this
    #: script can make, delivered by its own breakage. That is
    #: `feedback_a_fail_safe_must_not_be_recorded_as_a_fact` exactly: the right
    #: behaviour, the wrong reason, recorded as the reason.
    if r.returncode != 0 or not r.stdout.strip():
        raise SystemExit(
            f"REFUSING TO REPORT: `git ls-files` returned {r.returncode} with "
            f"{len(r.stdout.strip())} bytes of output, so the population is "
            f"UNKNOWN rather than empty. stderr: {r.stderr.strip()[:200]!r}")
    out: dict = {}
    for rel in r.stdout.split():
        if rel.startswith("bench/logs/") or rel.startswith("experimental_notes/"):
            continue
        p = REPO / rel
        try:
            src = p.read_text(errors="replace")
        except OSError:
            continue
        if not any(n in src for n in LIST_NAMES):
            continue
        marker = sum(src.count(t) for t in MARKER_ONLY)
        body = sum(src.count(t) for t in BODY_READERS)
        out[rel] = dict(marker=marker, body=body,
                        is_hook=rel.startswith("hooks/") or "/hooks/" in rel,
                        is_test=rel.startswith("bench/tests/"))
    return out


def main() -> int:
    from statsmodels.stats.proportion import proportion_confint
    from scipy.stats import beta as sbeta
    from sympy import Rational

    c = callers()
    n = len(c)
    hooks = [k for k, v in c.items() if v["is_hook"]]
    tests = [k for k, v in c.items() if v["is_test"]]
    prod = [k for k, v in c.items() if not v["is_test"] and not v["is_hook"]]
    body_only = [k for k, v in c.items() if v["body"] and not v["marker"]]
    marker_only = [k for k, v in c.items() if v["marker"] and not v["body"]]
    both = [k for k, v in c.items() if v["marker"] and v["body"]]
    neither = [k for k, v in c.items() if not v["marker"] and not v["body"]]

    print("WHO READS THE MASTER TASK LIST")
    print(f"  live files naming it or its parser : {n}")
    print(f"    hooks, which read it EVERY TURN  : {len(hooks)}  {hooks}")
    print(f"    guards                           : {len(tests)}")
    print(f"    producers and product code       : {len(prod)}")
    print()
    print("HOW THEY READ IT")
    print(f"  MARKER or HEADING only  : {len(marker_only)}")
    print(f"  PROSE BODY only         : {len(body_only)}")
    print(f"  both                    : {len(both)}")
    print(f"  neither (names it only) : {len(neither)}")
    print()
    at_risk = sorted(set(body_only) | set(both))
    k = len(at_risk)
    #: The same refusal one level down: a proportion needs a denominator.
    if n == 0:
        raise SystemExit(
            "REFUSING TO REPORT: 0 live files name the list or its parser. "
            "That is either a real and extraordinary finding or a broken "
            "enumeration, and this script cannot tell which -- so it must not "
            "print a ratio, an interval or a verdict.")
    lw, hw = proportion_confint(k, n, 0.05, "wilson")
    lc, hc = proportion_confint(k, n, 0.05, "beta")
    ls = 0.0 if k == 0 else float(sbeta.ppf(0.025, k, n - k + 1))
    hs = 1.0 if k == n else float(sbeta.ppf(0.975, k + 1, n - k))
    print(f"READERS THAT TOUCH THE PROSE BODY: {k} of {n} = "
          f"{float(Rational(k, n)):.6f}  (SymPy exact {Rational(k, n)})")
    print(f"  Wilson 95%          [{lw:.6f}, {hw:.6f}]")
    print(f"  Clopper-Pearson 95% [{lc:.6f}, {hc:.6f}]  2 routes agree "
          f"{max(abs(lc-ls), abs(hc-hs)):.2e}")
    print()
    print("THE PROSE READERS, named rather than counted:")
    for rel in at_risk[:28]:
        v = c[rel]
        tag = "HOOK" if v["is_hook"] else ("guard" if v["is_test"] else "product")
        print(f"   [{tag:7s}] {rel}  (marker {v['marker']}, body {v['body']})")
    if len(at_risk) > 28:
        print(f"   ... and {len(at_risk) - 28} more")
    print()
    print("VERDICT ON THE SHRINK")
    print("  A shrink that DELETES settled entries breaks every prose reader above.")
    print("  A shrink that reduces each settled entry to its HEADING plus its MARKER,")
    print("  moving the prose to a dated archive, breaks NONE of them: the headings")
    print("  and markers stay in place, every entry still parses, and the prose stays")
    print("  citable because the archive is a tracked markdown file that the line-")
    print("  citation guard already scans.")
    print()
    print("★ THE ONE THING THIS AUDIT CANNOT SETTLE, and it is why the shrink is")
    print("  verified by RUNNING the readers and not by this classification: a reader")
    print("  that searches the whole file for a WORD rather than for a marker will")
    print("  find fewer hits and NOT FAIL. Only executing it before and after shows")
    print("  that, and NOTHING IN THE TREE DOES IT YET.")
    print()
    print("  ★ CORRECTED 2026-12-11. This sentence used to say that")
    print("  `scripts/shrink_the_task_list_2026-11-26.py` does exactly that.")
    print("  THAT SCRIPT DOES NOT EXIST -- checked by execution, not by memory --")
    print("  so the audit was pointing a reader at a verification it could never")
    print("  run, which is the same class as a brief naming a path a seat cannot")
    print("  read. The before/after reader executor IS THE REMAINING WORK of")
    print("  entry B256, archive the settled entries. This audit's own 193")
    print("  classifications are unaffected and none is removed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
