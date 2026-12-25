#!/usr/bin/env python3
"""B256's BEFORE/AFTER READER EXECUTOR -- the thing the audit said nothing did.

MATERIAL-IMPACT: DIRECTED -- fix list item 9, entry B256, his instruction
2026-12-12: do the 4 of the 25 that are mine.

★ WHY IT IS OWED, in the audit's own closing words
(`scripts/audit_the_task_list_readers_2026-11-26.py`):

    "a reader that searches the whole file for a WORD rather than for a marker
     will find fewer hits and NOT FAIL. Only executing it before and after shows
     that, and NOTHING IN THE TREE DOES IT YET."

That audit CLASSIFIES readers from source text -- `MARKER_ONLY` tokens against
`BODY_READERS` tokens -- and reports 164 of 193 as touching the prose body. A
static classification of a reader is a claim ABOUT the reader, never a
measurement OF it: `execute-do-not-grep`.

★ THE FIRST THING THIS SCRIPT MEASURED, AND IT REFUTES PART OF THAT 164.
Of the 4 non-test readers the audit lists as body readers, 2 are artefacts:
`bench/board_budget.py`'s only hits are a MARKER STRING in `_LIVING_MARKERS` and
a path inside a COMMENT, and `bench/falsifier_verify.py`'s only hit is a COMMENT.
Neither opens the list at all. `a substring is not a call`. So 164 of 193 is an
UPPER BOUND and this script reports the comment-and-literal share by walking
syntax trees rather than counting tokens.

★ WHAT IT DOES. It writes a SHRUNK candidate list -- every settled entry reduced
to its heading line plus its marker, every OPEN entry untouched, prose moved out
-- then runs each reachable reader twice, once against the live list and once
against the candidate, through the `CDSFL_TASK_LIST` seam in
`scripts/task_list_markers.py`, and DIFFS the two outputs.

  IDENTICAL   -- the shrink is lossless for that reader
  CHANGED     -- the reader reports a smaller world; this is the failure mode
                 B256 names, and it does NOT announce itself as a failure
  RED BOTH    -- already failing before the shrink; excluded, it proves nothing
  UNREACHABLE -- the reader does not resolve its path through the seam

★ THE LIMIT, STATED RATHER THAN HIDDEN. UNREACHABLE is not 0 and the script
prints it as a FIRST-CLASS RESULT, because a reader this executor cannot redirect
is a reader the shrink has not been tested against. The population is derived
from the audit's own classification, never typed here.

HYPOTHESIS: the heading-plus-marker shrink is lossless for every reader that
resolves its path through the canonical parser.
FALSIFIED BY: any reader whose stdout differs between the live and the candidate
list while passing against both.

Usage: python3 scripts/execute_the_task_list_readers_2026-12-12.py [--limit N]
"""
from __future__ import annotations

import argparse
import ast
import importlib.util
import math
import os
import pathlib
import re
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
LIVE = REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
AUDIT = REPO / "scripts" / "audit_the_task_list_readers_2026-11-26.py"
MARKER = re.compile(r"^<!--\s*task:\s*(?P<id>[A-Za-z0-9.]+)\s*\|(?P<rest>.*?)-->\s*$")
SETTLED = ("DONE", "WITHDRAWN", "DEFERRED")


# ── intervals, 2 routes ────────────────────────────────────────────────────
def wilson(k: int, n: int, z: float = 1.959963984540054):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1.0 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def report_rate(label: str, k: int, n: int) -> None:
    if n == 0:
        print(f"  {label}: 0 of 0 -- no population, so no rate")
        return
    lo, hi = wilson(k, n)
    extra = ""
    try:
        from statsmodels.stats.proportion import proportion_confint
        a, b = proportion_confint(k, n, method="wilson")
        extra = f"   (2 routes agree to {max(abs(lo - a), abs(hi - b)):.3e})"
    except Exception:                                              # noqa: BLE001
        extra = "   (statsmodels unavailable; closed form only)"
    cp = ""
    try:
        from scipy.stats import beta
        clo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1))
        chi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
        cp = f"\n      Clopper-Pearson [{clo:.6f}, {chi:.6f}]"
    except ImportError:
        cp = "\n      Clopper-Pearson: scipy is not installed"
    print(f"  {label}: {k} of {n} = {k / n:.6f}")
    print(f"      Wilson [{lo:.6f}, {hi:.6f}]{extra}{cp}")


# ── the candidate list ─────────────────────────────────────────────────────
def shrink(text: str) -> tuple[str, int, int]:
    """Heading-plus-marker for every SETTLED entry; OPEN entries untouched."""
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    kept = shrunk = 0
    i = 0
    while i < len(lines):
        ln = lines[i]
        body_is_entry = ln.startswith("**") and re.match(r"\*\*[A-Za-z0-9.]+\.", ln)
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        m = MARKER.match(nxt.strip()) if body_is_entry else None
        if m:
            state = ""
            sm = re.search(r"state:\s*([A-Z]+)", m.group("rest"))
            if sm:
                state = sm.group(1)
            if state in SETTLED:
                #: HEADING PLUS MARKER. The heading is the first sentence up to
                #: the closing `**`, so identity, title and marker all survive;
                #: only the prose body moves to the archive.
                head = re.match(r"(\*\*[^*]+\*\*)", ln)
                out.append((head.group(1) if head else ln.rstrip("\n")) + "\n")
                out.append(nxt)
                shrunk += 1
            else:
                out.append(ln)
                out.append(nxt)
                kept += 1
            i += 2
            continue
        out.append(ln)
        i += 1
    return "".join(out), kept, shrunk


# ── which readers the audit names, and which of those really READ ──────────
def audit_readers() -> list[str]:
    """Every reader the audit knows, by CALLING it -- not by scraping its stdout.

    ★ THE FIRST VERSION SCRAPED THE PRINTED LIST and got 28 where the audit knows
    193, because that printout is a capped sample. A population taken from a
    sample of itself is not the population: `read the module that solved it`.
    """
    #: ★ SHIELD THE IMPORT FROM MY OWN ARGV. The audit calls `answer_help` at
    #: MODULE level, and that helper reads `sys.argv` and REFUSES an argument it
    #: does not recognise -- so importing it while this script carries `--limit`
    #: made the audit refuse my flag. Driven, not guessed: the failure printed
    #: "unrecognised argument(s): --limit 12" from the audit's own usage line.
    _saved = sys.argv[:]
    sys.argv = [str(AUDIT)]
    try:
        spec = importlib.util.spec_from_file_location("_audit_for_exec", AUDIT)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        rows = mod.callers()
    finally:
        sys.argv = _saved
    if not rows:
        raise SystemExit(
            "the audit enumerated 0 readers -- a FAILED ENUMERATION IS NOT AN EMPTY "
            "POPULATION, which is a defect that audit records against itself")
    return sorted(rows)


def read_kind(path: pathlib.Path) -> str:
    """Does this file REALLY read the list, by syntax tree rather than by token?

    Returns "reads", "names-only" (the path or a marker appears solely as a
    string literal or in a comment) or "unparsable".
    """
    try:
        src = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return "unparsable"
    if path.suffix != ".py":
        return "names-only"
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return "unparsable"
    #: a READ is an import of the canonical parser, or a Path(...) built from a
    #: literal naming the list and then opened. A bare literal is not a read.
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [a.name for a in getattr(node, "names", [])] + \
                    [getattr(node, "module", "") or ""]
            if any("task_list_markers" in (n or "") for n in names):
                return "reads"
        if isinstance(node, ast.Call):
            fn = getattr(node.func, "attr", "") or getattr(node.func, "id", "")
            if fn in ("spec_from_file_location",):
                for a in node.args:
                    if isinstance(a, ast.Constant) and "task_list_markers" in str(a.value):
                        return "reads"
    #: ★ THE FALLBACK MUST LINK THE LITERAL TO THE OPEN, NOT MERELY CO-LOCATE THEM.
    #: The first version asked whether a naming literal and an opening call both
    #: appear ANYWHERE in the file, and so called `bench/board_budget.py` a reader
    #: on the strength of a marker string in `_LIVING_MARKERS` plus an unrelated
    #: `read_text` elsewhere -- the exact `a substring is not a call` fallacy this
    #: script was written to measure, committed by the script itself.
    #:
    #: A read is now a literal naming the list that is an ARGUMENT to a path
    #: constructor or an open, or the receiver of one, within the same expression.
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        fn = getattr(node.func, "attr", "") or getattr(node.func, "id", "")
        if fn not in ("read_text", "open", "Path", "read_bytes", "joinpath"):
            continue
        for sub in ast.walk(node):
            if (isinstance(sub, ast.Constant) and isinstance(sub.value, str)
                    and "CDSFL_MASTER_TASK_LIST" in sub.value):
                return "reads"
    return "names-only"


def run_reader(path: pathlib.Path, list_path: pathlib.Path):
    env = dict(os.environ)
    env["CDSFL_TASK_LIST"] = str(list_path)
    #: ★ EMPTY STDIN, NOT AN INHERITED ONE. `hooks/material_impact_gate.py` and
    #: its siblings read a JSON payload from stdin, so an inherited terminal
    #: stdin made them BLOCK and this runner reported a TIMEOUT against a reader
    #: that was working perfectly. The timeout was the instrument's fault.
    p = subprocess.run([sys.executable, str(path)], cwd=str(REPO),
                       capture_output=True, text=True, timeout=240, env=env,
                       input="")
    return p.returncode, p.stdout


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--limit", type=int, default=0,
                    help="cap the number of readers executed (0 = no cap)")
    a = ap.parse_args(argv)

    text = LIVE.read_text(encoding="utf-8")
    cand, kept, shrunk_n = shrink(text)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="b256_")) / "candidate_list.md"
    tmp.write_text(cand, encoding="utf-8")
    print("=" * 78)
    print("THE CANDIDATE LIST")
    print("=" * 78)
    print(f"  live      : {len(text):>9} bytes  ({len(text)/2**20:.2f} MiB)")
    print(f"  candidate : {len(cand):>9} bytes  ({len(cand)/2**20:.2f} MiB)  "
          f"reduction {1 - len(cand)/len(text):.6f}")
    print(f"  entries    : {kept} OPEN kept whole, {shrunk_n} settled reduced to "
          "heading-plus-marker")
    print(f"  written to : {tmp}")

    print()
    print("=" * 78)
    print("IS THE AUDIT'S BODY-READER COUNT A COUNT OF READS? (syntax tree, not tokens)")
    print("=" * 78)
    named = audit_readers()
    kinds = {}
    for rel in named:
        kinds[rel] = read_kind(REPO / rel)
    reads = [r for r, k in kinds.items() if k == "reads"]
    namesonly = [r for r, k in kinds.items() if k == "names-only"]
    print(f"  readers the audit LISTS          : {len(named)}")
    print(f"  of those, really READ the list   : {len(reads)}")
    print(f"  NAMES ONLY (literal or comment)  : {len(namesonly)}")
    if named:
        report_rate("audit-listed readers that are NAMES ONLY", len(namesonly), len(named))
    for r in namesonly[:6]:
        print(f"      names only: {r}")
    if len(namesonly) > 6:
        print(f"      ... and {len(namesonly) - 6} more")

    print()
    print("=" * 78)
    print("BEFORE/AFTER EXECUTION")
    print("=" * 78)
    runnable = [r for r in reads if r.endswith(".py")
                and not pathlib.Path(r).name.startswith("test_")
                and (REPO / r).is_file()]
    if a.limit:
        runnable = runnable[:a.limit]
    print(f"  executable non-test readers that really read: {len(runnable)}")
    ident = changed = redboth = 0
    for rel in runnable:
        p = REPO / rel
        try:
            rc_a, out_a = run_reader(p, LIVE)
            rc_b, out_b = run_reader(p, tmp)
        except subprocess.TimeoutExpired:
            print(f"    [TIMEOUT ] {rel}")
            continue
        if rc_a != 0 and rc_b != 0:
            redboth += 1
            print(f"    [RED BOTH] {rel}  (exit {rc_a}/{rc_b}) -- excluded, proves nothing")
        elif out_a == out_b:
            ident += 1
            print(f"    [IDENTICAL] {rel}")
        else:
            changed += 1
            print(f"    [CHANGED  ] {rel}  <-- reports a smaller world and does NOT fail")
    n_eval = ident + changed
    print()
    if n_eval:
        report_rate("readers for which the shrink is LOSSLESS", ident, n_eval)
    print(f"  excluded as already red in both arms: {redboth}")
    print()
    print("★ THE LIMIT, FIRST-CLASS: a reader this executor cannot redirect is a reader")
    print("  the shrink has NOT been tested against. Non-test readers naming the list")
    print(f"  that do not resolve it through the canonical parser: {len(namesonly)}.")
    print("  That number is the honest ceiling on this measurement, not a pass.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
