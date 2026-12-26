#!/usr/bin/env python3
"""Refuse a panel brief that does not meet the founder's 2026-09-09 format ruling.

WHY THIS EXISTS, measured rather than asserted. Across the 49 briefs archived
before 2026-09-09: 0 required a seat to use the mathematical model as an
instrument, 8 required a fix, and 2 required the fix to be tested. They were
hand-written markdown read straight off disk -- no template, no schema, no
validation, no test. The founder's ruling names exactly those gaps.

ANNOTATED 2026-09-17: no committed script prints the 8 and the 2 above; they are
a reader's count. This module's own lexical checks, run over the same 49 briefs
by `scripts/brief_archive_refusal_rate_2026-09-10.py`, find 43 meeting "requires
a fix" and 27 meeting "requires the fix to be TESTED" -- a looser test than that
reading, so the 2 pairs of figures do not measure the same thing.

WHY IT REFUSES RATHER THAN WARNS. 4 of the 6 panel seats are PAID. A defective
brief costs money and returns something unusable, and the project's own record
holds a case where a briefing defect broke 2 seats and cost a re-dispatch. A
warning printed above a dispatch that proceeds anyway is a guard that cannot fail.

WHAT IT DELIBERATELY DOES NOT CHECK. The formal schema, no-compelled-convergence,
the additive standard and the one-shot notice reach every seat through the
dispatcher's SYSTEM string by construction and are covered by
bench/tests/test_panel_runs_under_the_schema_2026-09-07.py. Checking them here
would be a second representation with no comparator -- the shape this project
keeps getting caught by.

THE CHECKS ARE DELIBERATELY SHALLOW. They ask whether the brief SAYS the required
things, which a keyword test can answer. Whether it says them WELL is a judgement
no validator should pretend to make, and the template exists to carry that.
"""
from __future__ import annotations

import argparse
import calendar
import json
import pathlib
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TEMPLATE = REPO / "bench" / "directives" / "universal" / "panel_brief_template.md"

#: The instruments a brief may name to satisfy the model-as-instrument clause.
#: `nu` is matched with word boundaries so it does not fire inside "number".
INSTRUMENTS = (r"\bgamma\b", r"\brho\b", r"\bS_k\b", r"\bsigma\b", r"\bnu\b",
               r"two-sided gate", r"\bseverity\b", r"\bDuane\b", r"\bWilson\b")

#: THE WEAK FORM, NAMED SO IT CAN BE REFUSED. This is the exact wording the
#: 2026-10-18 brief used, and the shape of it generalises: asking only whether
#: repairs coexist. It is matched on the QUESTION, not on the words composable
#: or independent alone, which appear legitimately in a brief that goes on to
#: require the measurement.
_WEAK_COMPOSABILITY = re.compile(
    r"(?:say |state |report )?whether (?:the )?(?:\d+ |these )?"
    r"(?:repairs?|fixes?|solutions?|changes?)\s+"
    r"compose,?\s*(?:conflict|or conflict)[^.\n]{0,40}", re.I)

CHECKS = (
    ("names the artefact under review",
     (r"\b[\w./-]+\.(?:py|md|json|toml|sh)\b",),
     "name the file or files under review by path, so the seat reads the same thing you did"),
    ("requires the harness to be USED",
     (r"\brun\b", r"\bexecute\b", r"\bexecuting\b"),
     "say the seat must RUN things, not describe them"),
    ("names a mathematical instrument",
     INSTRUMENTS,
     "name at least 1 of gamma, rho, S_k, sigma, nu, the two-sided gate, severity, "
     "Duane or Wilson, and say what it should tell the seat about this question"),
    ("requires a fix, not only a finding",
     (r"\bfix\b", r"\brepair\b", r"\bremedy\b"),
     "require a fix; a finding on its own is half an answer"),
    # ★ COMPOSABILITY IN HIS DEMONSTRATED FORM — his ruling of 2026-11-01,
    # *"I remember this. Yes do it as instructed."* The half he had already
    # instructed was done: his definition of 2026-10-02 is in both instruction
    # files verbatim and in the dispatcher's SYSTEM prompt, held by a guard.
    # THE TEMPLATE WAS THE OTHER HALF AND IT DISAGREED WITH ALL OF THEM: a brief
    # author is prompted by what this list requires, and this list required
    # nothing about composability at all, so the one brief that addressed it
    # stated the standard as, in full, "say whether the repairs compose,
    # conflict, or are independent" -- the weak non-interference form his
    # definition explicitly excludes. Measured 2026-10-31: 10 of 10 uses of the
    # word across the decisions file and the morning report took that weak
    # sense, Wilson [0.722467, 1.000000].
    ("requires the fix to be TESTED",
     (r"falsifier", r"\btest\b\w*\s+(?:the|your|that)\s+fix", r"\bexecuted?\b.*\bfalsifier\b"),
     "require a runnable falsifier that the seat has EXECUTED, and its output"),
    # ADDED 2026-09-17 (task P4). THE DELIVERY RULE REACHED BRIEFS BY COPYING.
    # Rounds 5 and 6 returned 0 source files because both seats wrote their
    # fixes into scratch space that `panel_sandbox.teardown` destroyed; round 7's
    # brief told them to write INTO the sandbox repository tree at the real path,
    # and rounds 7 to 15 copied that paragraph forward. Nothing required it: the
    # template never mentioned the sandbox tree, no check here asked where a fix
    # is written, and the round-16 brief of 2026-09-17 carries none of the
    # phrases below. Measured over the post-ruling briefs before enabling:
    # rounds 7 to 15 pass it, and roster_fix, roster_round2, rounds 4, 5, 6, the
    # verification-gap round and round 16 do not. Printed per check by
    # scripts/brief_archive_refusal_rate_2026-09-10.py and held by
    # bench/tests/test_brief_check_breakdown_2026-09-17.py.
    ("requires the fix to be DELIVERED as a file",
     (r"\breal path\b", r"\bsandbox (?:repository )?tree\b",
      r"\bdeliver\w*\s+(?:your\s+|the\s+|each\s+)?fix(?:es)?\s+as\s+a\s+file\b"),
     "require the seat to write its fix INTO the sandbox repository tree at its "
     "real path; a fix left in prose or in scratch space is destroyed at "
     "teardown and is not delivered"),
    ("asks what would refute the seat",
     (r"refut", r"overturn", r"\bfalsif\w*\s+your\b", r"what would change your"),
     "require each seat to state what evidence would overturn its own answer"),
    # TIGHTENED 2026-09-09 by its own test. The first version accepted a bare
    # `## Output` heading with nothing under it, so a brief could satisfy the
    # check while specifying no fields at all -- a heading is not a shape. It now
    # requires at least 1 named FIELD, which is what the check is actually for.
    ("states a termination criterion",
     (r"terminat", r"\bstop when\b", r"diminishing returns"),
     "say when to stop; diminishing returns is this project's own criterion"),
)



def _section(text: str, heading_pattern: str) -> str | None:
    """The body of the first section whose heading matches, or None.

    SECTION SCOPING ADDED 2026-09-09, by this module's own test. The output check
    searched the WHOLE document for a field name, so a brief mentioning "verdict"
    anywhere -- in passing, in another section -- satisfied it while specifying no
    output shape at all. Removing the entire output specification from a compliant
    fixture left the check green, which is a check that cannot fail in the
    direction it exists to check. A document-wide search is the wrong instrument
    for a question about one section.
    """
    lines = text.splitlines()
    start = None
    level = 0
    for i, line in enumerate(lines):
        m = re.match(r"^(#+)\s*(.*)$", line)
        if m and re.search(heading_pattern, m.group(2), re.I):
            start, level = i + 1, len(m.group(1))
            break
    if start is None:
        return None
    body = []
    for line in lines[start:]:
        m = re.match(r"^(#+)\s", line)
        if m and len(m.group(1)) <= level:
            break
        body.append(line)
    return "\n".join(body)

#: A brief may DECLARE the figures it quotes, so they can be re-executed rather
#: than trusted. One per line, anywhere in the brief:
#:
#:     <!-- figure: <label> | <script path, repo-relative> | <exact string> -->
#:
#: The validator runs the script and requires the exact string in its output.
#:
#: WHY THIS EXISTS. On 2026-09-10 the round-4 brief stated "gamma is 0.451" when
#: the value was 0.415413. `GAMMA_BANDS` puts the boundary at 0.45, so the brief
#: upgraded the convergence evidence by 1 band -- in a brief whose subject was 9
#: figures that were wrong. BOTH SEATS caught it independently and each raised it
#: as their strongest disagreement with the brief. The 7 checks above have no way
#: to see a wrong number: they ask whether the brief SAYS the required things.
#: `measured-rate-travels-with-its-script` covered notes, commit messages and code
#: comments, and had never covered the one artefact that instructs the panel.
FIGURE = re.compile(
    r"<!--\s*figure:\s*(?P<label>[^|]+?)\s*\|\s*(?P<script>[^|]+?)\s*\|\s*"
    r"(?P<value>[^>]+?)\s*-->")

#: Anything that OPENS like a figure declaration, parseable or not. Compared
#: against FIGURE's matches so a MALFORMED declaration refuses instead of
#: silently escaping the check (panel round 7, 2026-09-10, demonstrated by
#: execution): `<!-- figure: g | s.py -->` with its value field missing matched
#: nothing, was skipped, and the brief PASSED with zero checks run. Opt-in
#: means an ABSENT declaration passes -- not a broken one.
FIGURE_OPENER = re.compile(r"<!--\s*figure:")

#: A character that CONTINUES a word or a number on either side of a match.
_TIGHT = re.compile(r"[0-9A-Za-z_]")

#: Characters that bind a number into a LARGER number when they sit between
#: digits: the thousands comma, the time colon, the ratio slash. `1,234` must
#: not satisfy a declared `234`; `entries, 234` must still satisfy it, so the
#: rule is conditioned on a digit sitting on the far side, not on the
#: separator alone.
_GROUPERS = ",:/"


#: ★ RETRACTION MARKERS, entry B174, 2026-11-13. A producer that withdraws a figure
#: QUOTES the figure it withdraws -- that is what makes the retraction legible --
#: so any token test over the raw output finds the figure ON ITS OWN RETRACTION
#: LINE and reads a retraction as a confirmation. Measured the day it was found: a
#: brief declaring 2 figures the producer printed only inside `REFUTED` lines was
#: accepted on both, so a withdrawn number could keep passing validation forever.
#:
#: THE SHAPE IS ALREADY IN THE RECORD TWICE -- a grep verdict cannot see its
#: subject removed, and a detector must not spell out its own pattern. It was
#: found here because a hand-written audit of this very question made the
#: IDENTICAL error first and its verdict contradicted what the producer plainly
#: said on the line above.
_RETRACTION_MARKERS = ("REFUTED", "WITHDRAWN", "SUPERSEDED")


def _retraction_line(want: str, haystack: str) -> str | None:
    """The marker, if `want` appears ONLY on lines that retract it. Else None.

    `_figure_token_found` is NOT changed: its contract -- is this token present --
    is correct, it has its own boundary tests, and it has a second caller in
    `_historical_reproduction`. What was wrong is the HAYSTACK this one consumer
    handed it, which included the producer's own retractions.
    """
    lines = haystack.splitlines()
    plain = "\n".join(ln for ln in lines
                      if not any(m in ln for m in _RETRACTION_MARKERS))
    if _figure_token_found(want, plain):
        return None                      # it genuinely prints, somewhere real
    for ln in lines:
        marker = next((m for m in _RETRACTION_MARKERS if m in ln), None)
        if marker and _figure_token_found(want, ln):
            return marker
    return None

#: ★ THE STATED LIMIT OF THE CHECK ABOVE, named rather than hidden, because an
#: undocumented conservatism is how a reader comes to trust a check further than
#: it goes. It fires only when the figure appears EXCLUSIVELY on retraction
#: lines. A producer that also quotes a withdrawn figure on an UNMARKED line --
#: explanatory prose such as "it read `x = 4` before" -- evades it, and that is
#: deliberate: the alternative is to treat any passing mention as a retraction,
#: which would accuse a producer that genuinely still prints the figure. The
#: false positive is worse than this false negative, because a guard that
#: accuses correct prose stops being run at all.
#:
#: THE BURDEN THEREFORE SITS WITH THE PRODUCER: do not quote a withdrawn figure
#: on a line that does not carry its marker. Found on the day this check was
#: written, on the very producer that prompted it -- 2 of its 3 retracted
#: figures were caught and the 3rd evaded it through exactly this route.


def _figure_token_found(want: str, haystack: str) -> bool:
    """True iff `want` occurs in `haystack` as a whole figure.

    WHY THIS REPLACED A CHARACTER CLASS (2026-09-10, panel round 7, found by
    execution and reproduced before acting). The round-6 repair expressed
    "whole token" as `(?<![0-9A-Za-z.\\-])` ... `(?![0-9A-Za-z.\\-])`, which is
    wrong in BOTH directions, and both were measured:

      * IT STILL PASSED WRONG NUMBERS. `,` is not in that class, so a declared
        `234` reproduced against a script printing `entries = 1,234` -- the
        round-6 defect exactly, one separator over, and off by a factor of 5.
        A printed `elapsed 12:345` satisfied a declared `345` the same way.
      * IT REFUSED RIGHT NUMBERS. `.` is in that class unconditionally, so a
        script printing `gamma is 0.294998.` -- the figure at the end of a
        sentence -- could not be declared at all. A guard that refuses a
        correct brief is bypassed, which costs more than the defect it caught.

    The distinction a fixed character class cannot draw is CONTEXT-SENSITIVE:
    a `.` or a `,` continues a number only when a digit sits on the far side
    of it. So each occurrence is judged by looking one character PAST the
    delimiter, rather than by membership in a set.

    Nothing is removed: every input the round-6 rule refused is still refused
    (see bench/tests/test_declared_figure_token_boundary_2026-09-10.py, which
    re-runs the round-6 table against this predicate directly).
    """
    if not want:
        return False
    n = len(haystack)
    for m in re.finditer(re.escape(want), haystack):
        i, j = m.start(), m.end()
        before = haystack[i - 1] if i else ""
        after = haystack[j] if j < n else ""
        # --- left boundary -------------------------------------------------
        if before:
            if _TIGHT.match(before):
                continue                  # inside a word or a number
            if before == "-":
                continue                  # a sign: 0.25 must not ride on -0.25
            if before == "." and not want[:1].isalpha():
                continue                  # inside a decimal: 294998 in 0.294998
            if before in _GROUPERS and i >= 2 and haystack[i - 2].isdigit():
                continue                  # inside a grouped number: 234 in 1,234
        # --- right boundary ------------------------------------------------
        if after:
            nxt = haystack[j + 1] if j + 1 < n else ""
            if _TIGHT.match(after):
                continue                  # 0.29 must not ride on 0.294998
            if after == "-":
                continue                  # 2026 must not ride on 2026-09-10
            if after == "." and nxt.isdigit():
                continue                  # the decimal continues
            if after in _GROUPERS and nxt.isdigit():
                continue                  # 1 must not ride on 1,234
        return True
    return False


#: A brief may be validated long after dispatch, against an archive that has
#: grown. The historical path below only opens when the brief demonstrably
#: EXISTED at the date it claims: its mtime must sit within this slack of that
#: date's end. A brief written today that carries only past dates fails this
#: gate and is refused exactly as before -- the dodge is closed by evidence,
#: not by trust.
_HISTORICAL_MTIME_SLACK = 48 * 3600

_DATE_RE = re.compile(r"20\d\d-\d\d-\d\d")


def _historical_reproduction(want: str, script: Path, brief_path,
                             text: str, repo: Path, timeout: int):
    """The as-of date iff `want` re-executes against the archive AS OF the
    brief's own date, else None.

    ADDED 2026-09-29 (panel, green-board item 1). The subject of this guard's
    REFUSAL is a brief about to be DISPATCHED: 4 of 6 seats are paid, and a
    wrong number in a dispatched brief costs a round. An ARCHIVED brief is a
    record of what the seats were given, and a declared figure in it is a
    claim about evidence AS OF its date. The round-11 brief's
    `2/640 = 0.3125%` was true on 2026-09-11; the archive then grew to 716
    with the numerator unchanged. Editing the brief falsifies the record;
    exempting archived briefs un-checks them. This does neither: the figure is
    STILL RE-EXECUTED, against the corpus its date names, via the producer's
    own `--as-of`. Nothing is trusted and nothing is exempt:

      * At dispatch the brief's latest date is the dispatch date, and as-of
        that date is today's corpus -- so this path cannot pass a figure the
        strict check would refuse. Not weakened, measured: the dodge test in
        bench/tests/test_declared_figure_as_of_2026-09-29.py writes a brief
        TODAY carrying only past dates and it is refused on the mtime gate.
      * A producer without `--as-of` exits non-zero and the refusal stands
        unchanged (fail closed).
      * A figure that never was true fails as-of its date too, and refuses.
    """
    if brief_path is None:
        return None
    brief_path = Path(brief_path)
    if not brief_path.is_file():
        return None
    dates = _DATE_RE.findall(text)
    if not dates:
        return None
    as_of = max(dates)
    try:
        eod = calendar.timegm(time.strptime(as_of, "%Y-%m-%d")) + 86399
    except ValueError:
        return None
    if brief_path.stat().st_mtime > eod + _HISTORICAL_MTIME_SLACK:
        return None                    # written after the date it claims
    try:
        r = subprocess.run([sys.executable, str(script), "--as-of", as_of],
                           cwd=repo, capture_output=True, text=True,
                           timeout=timeout)
    except subprocess.TimeoutExpired:
        return None
    if r.returncode != 0:
        return None                    # no --as-of support: refusal stands
    if _figure_token_found(want, r.stdout + "\n" + r.stderr):
        return as_of
    return None



def _figure_amendment_applies(label, want, brief_path, rel, script, text, repo,
                              timeout):
    """Is this figure's failure explained by a RECORDED rule amendment?

    Returns (True, message) only when EVERY condition holds:
      * the register names this figure label AND this brief;
      * the superseded and replacement values DIFFER (a record that changes
        nothing is not an amendment);
      * the producer's OUTPUT contains the replacement value -- executed, not
        asserted, so a register entry cannot claim a value the code never prints.

    Anything else returns False and the figure is refused as before. Fails
    CLOSED: a missing, unreadable or malformed register accepts nothing.
    """
    try:
        regp = REPO / "bench" / "directives" / "universal" / "figure_amendments.json"
        if not regp.is_file():
            return False, ""
        reg = json.loads(regp.read_text(encoding="utf-8"))
        bp = str(brief_path) if brief_path else ""
        for a in reg.get("amendments", []):
            if a.get("figure_label") != label:
                continue
            if a.get("brief") and not bp.endswith(str(a["brief"])):
                continue
            sup, rep = a.get("superseded_value"), a.get("replacement_value")
            if not sup or not rep or sup == rep:
                continue
            # THE BRIEF MUST ACTUALLY DECLARE THE SUPERSEDED VALUE. Without
            # this the register launders ANY value for a named figure: the
            # first version matched on label and brief alone, verified only
            # that the SUCCESSOR reproduces, and so accepted a brief declaring
            # 3/640 -- a figure true at NO date. Caught by this project's own
            # `test_a_figure_that_never_was_true_is_refused_even_archived`,
            # which is the unsafe direction the as-of ruling exists to hold.
            if str(want).strip() != str(sup).strip():
                continue
            # THE REPLACEMENT IS AN AS-OF VALUE, NOT TODAY'S. The corpus
            # keeps growing, so the successor of a 2026-09-11 figure reproduces
            # against the archive AS IT STOOD THEN. Checking it against today's
            # output would refuse every true amendment the moment the corpus
            # moved, which is the very defect `--as-of` exists to prevent.
            # `_historical_reproduction` is reused rather than re-implemented.
            if _historical_reproduction(str(rep), script, brief_path, text,
                                        repo, timeout) is None:
                return False, ""   # the code does not print it: refuse
            return True, (
                f"{label!r}: {sup!r} was superseded by {rep!r} on "
                f"{a.get('ruling_date','?')} — {a.get('ruling','')} The producer "
                f"{rel} prints the replacement, verified by execution. The "
                f"archived brief is NOT edited; see "
                f"bench/directives/universal/figure_amendments.json.")
        return False, ""
    except Exception:
        return False, ""   # fail CLOSED

def check_declared_figures(text: str, repo: Path = REPO,
                           timeout: int = 600, brief_path=None) -> list[str]:
    """Re-execute every declared figure. Empty list means all reproduced.

    A brief that declares NOTHING passes -- the mechanism is opt-in, because
    retrofitting it to 49 archived briefs would refuse them all for a reason
    unrelated to why they are being validated. A brief that declares a figure and
    gets it wrong is refused, which is the case that cost this project a panel
    round.
    """
    problems: list[str] = []
    matches = list(FIGURE.finditer(text))
    opened = len(FIGURE_OPENER.findall(text))
    if opened != len(matches):
        problems.append(
            f"{opened - len(matches)} figure declaration(s) open with "
            f"'<!-- figure:' but do not parse as "
            f"'<!-- figure: <label> | <script> | <value> -->'. A declaration "
            f"that announces itself and then escapes checking is worse than "
            f"none: fix the comment or remove it")
    for m in matches:
        label = m.group("label")
        rel = m.group("script")
        want = m.group("value")
        # THE SCRIPT MUST LIVE INSIDE THE REPOSITORY (panel round 7,
        # 2026-09-10, demonstrated by execution). `repo / rel` with rel
        # starting `../` -- or absolute, which pathlib joins by REPLACING the
        # left side -- executed an arbitrary script OUTSIDE the tree and
        # accepted its output as evidence. A figure is a committed measurement
        # only if it re-executes from the repository; refuse BEFORE running.
        script = (repo / rel).resolve()
        if not script.is_relative_to(Path(repo).resolve()):
            problems.append(
                f"declared figure {label!r}: the script path {rel!r} escapes "
                f"the repository, so the figure is not a committed measurement "
                f"and was not executed")
            continue
        if not script.is_file():
            problems.append(
                f"declared figure {label!r}: the script {rel} does not exist, so "
                f"the figure cannot be re-executed")
            continue
        try:
            r = subprocess.run([sys.executable, str(script)], cwd=repo,
                               capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            problems.append(f"declared figure {label!r}: {rel} did not finish in "
                            f"{timeout}s")
            continue
        if r.returncode != 0:
            problems.append(
                f"declared figure {label!r}: {rel} exited {r.returncode} and "
                f"produced no figure. A cited script that does not run is the "
                f"6.2 defect")
            continue
        # ORDER IS LOAD-BEARING (2026-09-10). This check sat FIRST and took 2
        # existing tests red: a declared `1` against a MISSING script reported
        # "fewer than 3 significant characters" instead of "the script does not
        # exist". A guard must report the most fundamental failure it found, or
        # it sends the reader to fix the wrong thing. Infrastructure first,
        # then the figure.
        # A DECLARED FIGURE MUST BE DISTINCTIVE (2026-09-10, fable's residual in
        # panel round 6, confirmed by execution). Whole-token matching still
        # accepted a declared `1`, because `1` is a genuine token in "pass 1:".
        # fable named the remedy: require at least 3 significant characters, so a
        # figure is specific enough that appearing in the output means something.
        # A count like `84` must therefore be declared with its context -- the
        # script should print `entries = 84`, and the brief declare `entries = 84`.
        if len(re.sub(r"[^0-9A-Za-z]", "", want)) < 3:
            problems.append(
                f"declared figure {label!r}: {want!r} carries fewer than 3 "
                f"significant characters, so finding it in the output proves "
                f"nothing. Declare it with its label, e.g. 'gamma = 0.3'")
            continue
        # WHOLE-TOKEN, NOT SUBSTRING (2026-09-10, panel round 6; both seats found it
        # independently and CC1 reproduced it). `want not in output` accepted a
        # declared `0.29` against a printed `0.294998`, and a declared `1` rode on
        # the words "pass 1:". Measured across 7 cases the substring form scored
        # 4 of 7, Wilson [25.05%, 84.18%] -- a guard built to catch a wrong number
        # that passes wrong numbers.
        #
        # THE FIRST REPAIR WAS A FIXED CHARACTER CLASS AND IT WAS WRONG BOTH WAYS
        # (corrected 2026-09-10, panel round 7, by execution). It read "a token is
        # delimited by anything that is not a digit, a letter, a dot or a minus
        # sign", which let a declared `234` reproduce against a printed `1,234`
        # -- the round-6 defect one separator over, wrong by a factor of 5 -- and
        # refused a correct `0.294998` against a printed `gamma is 0.294998.`
        # because the sentence ended. The boundary is context-sensitive and is now
        # decided per occurrence in `_figure_token_found` above.
        #
        # THE "8 of 8" SCORE FOR THE ROUND-6 REPAIR OVERSTATES ITS SUPPORT. Of the
        # 8 cases in bench/tests/test_panel_brief_format_2026-09-09.py, 4 (`0.2`,
        # `0.4`, `1`, `9`) are refused by the 3-significant-character rule below
        # and never reach the token rule, and 2 (`0.451`, `0.415413`) are absent
        # from the output and would be refused by a plain substring test. Exactly
        # 1 case, `0.29`, exercises the boundary: 1 of 1, Wilson [20.65%, 100.00%].
        # (The lower bound is rounded DOWN. cc2 wrote 20.66%, rounding 20.6549% UP,
        # which NARROWS an interval into a stronger claim than the data supports --
        # caught by scripts/wilson_interval_consistency.py, in the very comment
        # correctly warning that '8 of 8' overstates its own support.)
        # The cases that were missing are in
        # bench/tests/test_declared_figure_token_boundary_2026-09-10.py.
        # THE TWO STREAMS ARE JOINED WITH A NEWLINE, not concatenated (2026-09-10,
        # panel round 7, demonstrated). `r.stdout + r.stderr` splices the last
        # character of stdout onto the first of stderr, synthesising a token
        # neither stream printed: a script writing `rate = 0.2` to stdout with no
        # trailing newline and `9 done` to stderr satisfied a declared
        # `rate = 0.29`. A figure must be found in output that was actually
        # emitted, not in the seam between two streams.
        _out = r.stdout + "\n" + r.stderr
        # ★ B174: A RETRACTION IS NOT A REPRODUCTION, and it is not a silent
        # disappearance either. Checked BEFORE acceptance, because the raw output
        # contains the figure on its own retraction line; and reported with its
        # own message, because `does not print it` sends a reader to RESTORE a
        # figure that was deliberately withdrawn. The 2 messages send a reader to
        # opposite actions, so collapsing them would be worse than the defect.
        _retracted = _retraction_line(want, _out)
        if _retracted is not None:
            problems.append(
                f"declared figure {label!r}: {want!r} is {_retracted} by its own "
                f"producer {rel} -- it appears only on a line retracting it. The "
                f"brief cites a figure the project has withdrawn. Re-issue the "
                f"brief without it, or with the replacement value; do NOT restore "
                f"the figure to the producer")
            continue
        if not _figure_token_found(want, _out):
            hist = _historical_reproduction(want, script, brief_path, text,
                                            repo, timeout)
            if hist is not None:
                # LOUD BY DESIGN, and never silenced by --quiet: a quiet
                # historical acceptance is how an exemption rots into a hole.
                print(f"panel-brief: HISTORICAL FIGURE — {label!r}: {want!r} "
                      f"does not re-execute against today's archive, but DOES "
                      f"re-execute with --as-of {hist}, the latest date this "
                      f"brief carries, and the brief's mtime is consistent "
                      f"with that date. The record stands as a claim about "
                      f"evidence as of {hist}; re-run {rel} before REUSING "
                      f"this figure.", file=sys.stderr)
                continue
            # A RULE CHANGED UNDERNEATH THE RECORD: consult the amendments
            # register before refusing. `--as-of` pins the DENOMINATOR, so it
            # cannot absorb a NUMERATOR moved by a ruling. An amendment is
            # accepted ONLY when the producer actually prints the REPLACEMENT
            # value -- checked by execution here, never by reading the register.
            _amended, _amsg = _figure_amendment_applies(
                label, want, brief_path, rel, script, text, repo, timeout)
            if _amended:
                # LOUD BY DESIGN, like the historical path above: a quiet
                # amendment is how a register rots into an exemption.
                print(f"panel-brief: AMENDED FIGURE — {_amsg}", file=sys.stderr)
                continue
            problems.append(
                f"declared figure {label!r}: the brief says {want!r} and {rel} "
                f"does not print it. A number typed into a brief is a claim "
                f"about evidence, not evidence")
    return problems


#: Paths a brief names, worth checking for currency. Anything else it mentions
#: (a log directory, an archive) is not code that could have moved under it.
_NAMED_PATH_RE = re.compile(
    r"`?((?:scripts|bench|resources|experimental_notes|hooks)/[\w./-]+\.(?:py|sh|md|json))`?")


#: A numeric claim in PROSE. A figure declaration proves that a DECLARED value
#: re-executes; it says nothing about the numbers written in the brief's own
#: sentences, which is where the defect that created task V6 lived.
_NUMERIC_CLAIM = re.compile(r"(?<![\w.])(\d+\.\d+)(?=\D|$)")


def undeclared_figures(text: str) -> list[str]:
    """Numeric claims in the prose that no declared figure backs.

    WHY THIS EXISTS, task V6 reopened 2026-09-11 by BOTH panel seats in round 11,
    independently. `check_declared_figures` re-executes every DECLARED figure and
    refuses when the script does not print it -- which is sound, and which the
    round-4 defect walks straight past. That defect was a WRONG INSTRUMENT VALUE
    TYPED IN PROSE: the brief said `gamma` is 0.451 and it is 0.415413. Declaring
    nothing keeps the gate green. A brief can state a false number beside a true
    declaration and pass every check.

    IT REPORTS, IT DOES NOT REFUSE, and that is deliberate rather than timid. The
    precedent is `check_currency` in this same module: refusing here would refuse
    every brief in the archive -- the 6 most recent carry 1, 2, 4, 7, 8 and 56
    prose claims each -- and this module's own words are that a guard which
    refuses a correct brief teaches people to skip the validator.

    THE BOUNDARY IS CONTEXT-SENSITIVE, and getting it wrong is the round-7 defect
    documented in this file: a trailing `.` ends a sentence and must not be read
    as part of the number, so `0.415413.` is the number `0.415413`. The
    look-behind and look-ahead here allow a `.` only when a digit follows it.
    """
    declared = {m.group("value").strip() for m in FIGURE.finditer(text)}
    dated = bool(re.search(r"20\d\d-\d\d-\d\d", text))
    declared_numbers = set()
    for d in declared:
        declared_numbers |= set(_NUMERIC_CLAIM.findall(d))
    # The declaration comments themselves are not prose.
    prose = FIGURE.sub(" ", text)
    seen, out = set(), []
    for m in _NUMERIC_CLAIM.finditer(prose):
        v = m.group(1)
        if v in declared_numbers or v in seen:
            continue
        seen.add(v)
        out.append(v)
    return out


def check_currency(brief_path, repo: Path = REPO) -> list[str]:
    """Is the brief OLDER than an artefact it tells the panel about?

    TASK A4. The round-2 brief asserted that a question had not been asked. That
    was true when it was written at 20:37 and FALSE by the 21:12 dispatch,
    because a test answering it landed in the 35 minutes between. Both seats
    spent effort on a bolted door. The validator checked the brief's 7 required
    sections and nothing about whether the brief had been overtaken.

    It happened again on 2026-09-10: cc2's round-9 reply opens a disagreement
    with "Section 3.4 is already closed and the brief does not say so."

    WHAT THIS CAN AND CANNOT SEE. It compares modification times. A file the
    brief names that changed AFTER the brief was written is a file the brief may
    describe wrongly -- that is a WARNING, not proof, because an unrelated edit
    to the same file is common. It cannot see a change to something the brief
    describes without naming, and it says so rather than implying coverage.
    """
    brief_path = Path(brief_path)
    if not brief_path.is_file():
        return []
    brief_mtime = brief_path.stat().st_mtime
    text = brief_path.read_text(encoding="utf-8", errors="replace")
    stale = []
    for rel in sorted(set(_NAMED_PATH_RE.findall(text))):
        f = repo / rel
        if not f.is_file():
            continue
        if f.stat().st_mtime > brief_mtime:
            drift = (f.stat().st_mtime - brief_mtime) / 60.0
            stale.append(f"{rel} changed {drift:.1f} min AFTER the brief was written")
    return stale


#: File extensions worth checking. A bare directory reference is checked too.
_PATHISH = re.compile(r"`([A-Za-z0-9_./-]+\.(?:py|md|json|toml|txt|diff))`"
                      r"|`([A-Za-z0-9_./-]+/)`")


def named_paths_that_do_not_exist(text: str) -> list:
    """Paths the brief tells a seat to READ which are not in the tree.

    WHY THIS EXISTS, MEASURED 2026-10-14 ON MY OWN BRIEF. The joint brief for
    `his_rulings_2026-10-13` told both seats to read
    `bench/logs/his_rulings_2026-10-13/cc2/` and `fable/`. Those directories do
    not exist -- the replies are `cc2.json` and `fable.json` -- so a seat
    following the brief would have found nothing and improvised, and nothing in
    the harness would have said so. The round was killed for a different reason
    and the defect was found by accident.

    SECTION SCOPED, DELIBERATELY. A whole-document check would refuse briefs that
    correctly tell a seat to CREATE a file ("write your fix to
    `sandbox/my_fix.py`"), which is the normal output instruction. Only the
    section that enumerates the artefacts UNDER REVIEW is checked, because every
    path there is by definition something that must already exist.

    An elided path (`.../fable/`) is reported too: a seat cannot follow it, and
    the brief's author can spell it out at no cost.
    """
    body = _section(text, r"artefact|under review|read these|the files")
    if body is None:
        return []
    out = []
    for m in _PATHISH.finditer(body):
        cand = m.group(1) or m.group(2)
        if "/" not in cand:
            continue
        if cand.startswith("...") or "/.../" in cand:
            out.append((cand, "elided — spell the path out so a seat can follow it"))
            continue
        if not (REPO / cand).exists():
            out.append((cand, "named as an artefact under review but not in the tree"))
    return out


#: ─────────────────────────────────────────────────────────────────────────────
#: ★ F16: A PATH CAN EXIST AND STILL BE INVISIBLE TO A SEAT — 2026-12-11
#:
#: `named_paths_that_do_not_exist` above checks EXISTENCE. Its guard file is
#: named `test_a_brief_cannot_name_a_path_a_seat_cannot_read_2026-10-14.py`, and
#: THAT NAME PROMISES MORE THAN THE FUNCTION DELIVERS: a path can be present on
#: disk, pass that check, and still never reach the seat.
#:
#: MEASURED BY EXECUTION 2026-12-11, not by reading `.gitignore`:
#:   bench/logs/<round>/producer_probe.py  -> INVISIBLE (.gitignore:48 bench/logs/**)
#:   bench/logs/<round>/some_report.json   -> VISIBLE   (.gitignore:50 !**/*report*.json)
#:   scripts/<any>/producer_probe.py       -> VISIBLE   (control: the probe is not vacuous)
#:
#: `bench/panel_sandbox.py:141` populates every seat sandbox with
#: `git ls-files -z --cached --others --exclude-standard`, so an UNTRACKED file
#: under `bench/logs/` is dropped by the ignore rule while the 6536 TRACKED ones
#: travel. The real defect this closes: a brief named a `producers/` directory
#: staged there, the directory arrived EMPTY in both seats, and the claim that
#: the producers travelled with the brief was false.
#:
#: WHY IT CALLS THE BUILDER'S OWN COMMAND RATHER THAN RE-DERIVING THE PREDICATE.
#: `execute-do-not-grep`: re-implementing the rule as "ignored and not tracked"
#: would be a SECOND description of the same decision, and 2 descriptions drift.
#: `bench/panel_sandbox.py:1209` already records the same choice in its own
#: words -- by CALLING `git check-ignore` and `git ls-files` rather than reading
#: the file. The set is computed ONCE per process and cached.
#:
#: A DIRECTORY IS VISIBLE IF ANY FILE UNDER IT IS. `git ls-files` lists files,
#: never directories, so testing a trailing-slash path for membership directly
#: would report every correctly-named directory as invisible -- the exact
#: false-positive class that got the composability refusal reverted.
_SANDBOX_VISIBLE: "set | None" = None


def _sandbox_visible_set(repo=None) -> set:
    """Every path a seat sandbox can see, from the builder's OWN command.

    Returns an empty set when git cannot answer, and the CALLER decides what
    that means -- `named_paths_a_sandbox_cannot_see` treats it as unknown and
    reports nothing, because a validator that refuses every brief the moment
    git hiccups would be switched off within a day. That is the shape recorded
    as `a guard can write to the live file it guards`, arriving from the other
    side: a gate nobody can satisfy is a gate nobody keeps.
    """
    global _SANDBOX_VISIBLE
    if repo is None and _SANDBOX_VISIBLE is not None:
        return _SANDBOX_VISIBLE
    root = pathlib.Path(repo) if repo is not None else REPO
    try:
        out = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=str(root), capture_output=True, text=True, timeout=120)
        if out.returncode != 0:
            got = set()
        else:
            got = {x for x in out.stdout.split("\0") if x}
    except Exception:
        got = set()
    if repo is None:
        _SANDBOX_VISIBLE = got
    return got


def named_paths_a_sandbox_cannot_see(text: str, repo=None) -> list:
    """Paths under review that EXIST but will not reach a seat's sandbox.

    SECTION SCOPED for the same reason the existence check is: a whole-document
    version would refuse a brief that correctly tells a seat to CREATE a file.
    Only the artefacts-under-review section is checked, where every path is by
    definition something the seat must be able to read.

    An absent path is NOT reported here -- `named_paths_that_do_not_exist`
    already owns that, and reporting it twice would make 1 defect look like 2.
    """
    body = _section(text, r"artefact|under review|read these|the files")
    if body is None:
        return []
    visible = _sandbox_visible_set(repo)
    if not visible:
        return []
    root = pathlib.Path(repo) if repo is not None else REPO
    out = []
    for m in _PATHISH.finditer(body):
        cand = m.group(1) or m.group(2)
        if "/" not in cand or cand.startswith("...") or "/.../" in cand:
            continue
        rel = cand.rstrip("/")
        target = root / rel
        if not target.exists():
            continue  #: the existence check owns this
        if target.is_dir():
            pre = rel + "/"
            if any(v.startswith(pre) for v in visible):
                continue
            out.append((cand, "exists but NO file under it reaches a seat sandbox "
                              "-- git ls-files --cached --others --exclude-standard "
                              "drops every one, so the seat gets an empty directory"))
            continue
        if rel not in visible:
            out.append((cand, "exists but is INVISIBLE to a seat sandbox -- it is "
                              "ignored and untracked, so the builder's file list "
                              "omits it and the seat cannot read it"))
    return out


#: ★ THE POSITIVE COMPOSABILITY STATEMENT IS REPORTED, NEVER REFUSED, and the
#: reason is a measurement taken 2026-11-01 after it had been shipped as a
#: REQUIRED check earlier the same day. As a refusal it rejected **134 of 139
#: archived briefs = 0.964029**, Wilson 95% [0.918560, 0.984539],
#: Clopper-Pearson [0.918053, 0.988219] -- and it rejected
#: `bench/directives/universal/panel_brief_template.md` ITSELF, which failed
#: exactly 1 check and that check was this one. A validator that refuses the
#: document defining a valid brief would have blocked the next dispatch outright.
#:
#: IT ALSO FAILED THIS MODULE'S OWN STANDARD FOR ADDING A CHECK. The
#: disagreement check of 2026-10-02 records what justifies one: *"THE TEMPLATE
#: ALREADY REQUIRED THIS ... and the template passes this check unchanged."* The
#: template said nothing about composability, so an author following it produced
#: a brief the validator refused -- a guard accusing correct work. The template
#: now carries the requirement, which is the half his ruling actually asked for.
#:
#: AND THE PRECEDENT FOR ADVISORY IS IN THIS FILE. `check_declared_figures` is
#: reported rather than refused because refusing "would refuse every brief in
#: the archive", and the module's own words are that a guard which refuses a
#: correct brief teaches people to ignore it. The accepted rate for a REQUIRED
#: check is the disagreement check's 12 of 95 = 0.126316 under section scope;
#: 0.964029 is not in that class.
#:
#: THE WEAK FORM STAYS A REFUSAL, because it is a different act. Stating the
#: non-interference form is a defect rather than an omission, and it reaches
#: **1 of 139** archived briefs -- the one that motivated it.
_DEMONSTRATED_COMPOSABILITY = (
    r"demonstrabl\w*\s+(?:provide|better)", r"better than either",
    r"dominates? either", r"advantage over each", r"advantage over either",
    r"measurement\b[^.]{0,80}\bcomposab", r"composab[^.]{0,120}\bmeasurement")


def composability_advisory(text: str) -> list[str]:
    """Report a brief that asks for a fix without stating composability his way.

    Reported, never refused -- see the measurement above. An empty list means
    either that the brief states it, or that the brief asks for no fix at all,
    in which case composability cannot arise.
    """
    low = text.lower()
    if not re.search(r"\bfix\b|\brepair\b|\bremedy\b", low, re.I):
        return []
    if any(re.search(pat, low, re.M | re.I)
           for pat in _DEMONSTRATED_COMPOSABILITY):
        return []
    return ["states no composability standard, and asks for a fix: compose ONLY "
            "on a demonstrated advantage over each fix alone, where the "
            "demonstration is a MEASUREMENT and not a judgement, and prefer the "
            "single fix where it performs as well "
            "(bench/directives/universal/panel_brief_template.md, section 3)"]


def validate(text: str) -> list[str]:
    """Return a list of failures. Empty means the brief is dispatchable."""
    low = text.lower()
    problems: list[str] = []
    if len(text.strip()) < 400:
        problems.append(
            f"the brief is {len(text.strip())} characters, which is too short to "
            f"carry the required sections; an under-specified brief is the "
            f"'simple open ended prompt' the founder's ruling forbids")
    # re.I, ADDED 2026-09-17 (found under task A4): the brief is lowercased above,
    # so the 3 patterns written with capitals -- S_k, Duane and Wilson -- could
    # never match, and a brief naming only 1 of them was refused on the
    # instrument check. Every other pattern is lowercase, so re.I changes nothing
    # else. test_every_check_pattern_can_match_2026-09-17.py holds it.
    for label, patterns, remedy in CHECKS:
        if not any(re.search(p, low, re.M | re.I) for p in patterns):
            problems.append(f"{label}: NOT FOUND — {remedy}")

    # ★ AND THE WEAK FORM IS REFUSED OUTRIGHT, not merely unrequired. A brief
    # can satisfy the positive check above and ALSO carry the weak sentence, and
    # the weak one is the one a seat acts on. His definition excludes it by
    # name, so it is a defect rather than an omission.
    # ★ A NEGATED MENTION IS NOT AN INSTRUCTION, found 2026-11-01 when the
    # TEMPLATE was refused by this check for quoting the weak form in order to
    # FORBID it. The check's own justification is that "the weak one is the one
    # a seat acts on" -- and a seat does not act on a sentence saying the weak
    # form is excluded. Any brief that explains the standard by naming what it
    # rules out was being refused, which is a guard accusing correct text.
    # The exclusion markers are matched in the SAME SENTENCE as the phrase, not
    # document-wide, for the reason the disagreement check records: a
    # document-wide test is defeated by a brief that embeds other text.
    _EXCLUDES = re.compile(
        r"\bexclude[sd]?\b|\bforbid(?:s|den)?\b|\bis not\b|\bnot\s+composab"
        r"|\bweak(?:er)?\s+(?:form|sense|reading)|\brather than\b|\brefus\w+",
        re.I)
    for _m in _WEAK_COMPOSABILITY.finditer(text):
        _lo = text.rfind(".", 0, _m.start()) + 1
        _hi = text.find(".", _m.end())
        _sentence = text[_lo: _hi if _hi != -1 else len(text)]
        if _EXCLUDES.search(_sentence):
            continue
        problems.append(
            f"states composability in the weak form he excludes: "
            f"{_m.group(0).strip()!r} — his definition of 2026-10-02 is that a "
            f"composed fix must demonstrably beat either part alone, measured; "
            f"mere non-interference is not composability")

    # ★ A PATH A SEAT CANNOT FOLLOW IS A DEFECTIVE BRIEF. See
    # `named_paths_that_do_not_exist` for the 2026-10-14 measurement.
    for cand, why in named_paths_that_do_not_exist(text):
        problems.append(f"names a path a seat cannot read: {cand} — {why}")

    # ★ F16, 2026-12-11: EXISTENCE IS NOT READABILITY, and the check above tests
    # only existence while its own guard file is named for readability. A path
    # can be present on disk and still never reach the seat, because
    # `bench/panel_sandbox.py:141` builds every sandbox from
    # `git ls-files --cached --others --exclude-standard` and `.gitignore:48`
    # drops `bench/logs/**`. The real cost: a brief named a `producers/`
    # directory staged there, it arrived EMPTY in both seats, and the claim that
    # the producers travelled with the brief was false.
    #
    # ADMITTED AS A REFUSAL ON A MEASUREMENT, not on judgement, because this
    # module's own standard demands one: a check shipped as a refusal rejected
    # 134 of 139 briefs = 0.964029 and rejected the TEMPLATE, and was reverted
    # the same day. Producer `scripts/a_path_can_exist_and_be_invisible_2026-12-11.py`
    # over all 207 archived briefs: 5 of 207 = 0.024155, Wilson
    # [0.010361, 0.055288], Clopper-Pearson [0.007888, 0.055466] on 2 routes
    # agreeing to 1.388e-17, against the accepted 0.126316 for a required check
    # -- AND THE TEMPLATE PASSES WITH 0 FINDINGS. Re-run it before quoting these.
    #
    # THE OLD CHECK IS NOT REPLACED AND MUST NOT BE. It finds 0 of 207 on the
    # live archive while this finds 5, but it still owns the absent-path class;
    # removing it would be a removal with no measurement that anything dominates
    # it. The 2 are disjoint by construction -- this one `continue`s on a path
    # that does not exist.
    for cand, why in named_paths_a_sandbox_cannot_see(text):
        problems.append(f"names a path a seat cannot READ INTO ITS SANDBOX: {cand} — {why}")

    # The output check is SECTION SCOPED, unlike the rest. See _section().
    body = _section(text, r"output|deliverable|what to return")
    if body is None:
        problems.append(
            "states the output shape: NOT FOUND — there is no output section at all; "
            "state field by field what the seat must return")
    elif not re.search(r"\bverdict\b|\bfalsifier\b|\breasoning\b|\bdisagreement\b",
                       body, re.I):
        problems.append(
            "states the output shape: NOT FOUND — the output section names no fields. "
            "A heading with nothing under it is not an output shape.")

    # DISAGREEMENT IS A FIELD, NOT A HOPE, and it must be named in the OUTPUT
    # section specifically.
    #
    # MEASURED 2026-10-02 on the round this check exists for. The blind brief of
    # `integrity_advisory_2026-10-02` made it a mandatory output field and BOTH
    # seats carried a disagreement. The STAR brief of
    # `integrity_advisory_r2_2026-10-02` replaced the output shape with
    # RESOLUTION / WHO WAS RIGHT / EVIDENCE / FIX / WHAT WOULD REFUTE THIS /
    # CONFIDENCE and dropped the field; it asked for disagreement only as prose
    # in the termination section. One of the 2 seats then omitted it, and
    # `TestP5DisagreementIsPreserved` caught the round.
    #
    # WHY THE SCOPE MATTERS, and the first version of this check failed on it. A
    # whole-document regex is defeated by a star brief, which embeds the previous
    # round's replies VERBATIM. Measured on the defective brief itself: the word
    # appears on 7 of its lines, so a document-wide check PASSES it, while its
    # OUTPUT SECTION names no disagreement at all. Section scoping is the only
    # form that separates the two.
    #
    # WHAT JUSTIFIES THE CHECK: THE TEMPLATE ALREADY REQUIRED THIS. The output
    # section of `bench/directives/universal/panel_brief_template.md` asks for
    # "the strongest disagreement with the brief's own framing" by name, and the
    # template passes this check unchanged. The defect was a validator that
    # permitted divergence from the standard it exists to enforce: 12 of 95
    # archived briefs diverged and nothing caught them.
    #
    # WHAT DOES NOT JUSTIFY IT, AND THE FIRST VERSION OF THIS COMMENT CLAIMED IT
    # DID. Whether naming the field changes what seats return is NOT ESTABLISHED.
    # Measured over 50 rounds carrying both a brief and replies: with the field,
    # 32 of 38 rounds had every seat state a disagreement; without it, 9 of 12.
    # Fisher exact two-sided p = 6.675478e-01 (within-period p = 6.187658e-01),
    # scipy and mpmath agreeing to 1e-9. The 1 round that motivated this check is
    # consistent with chance, and the check is kept for template conformance
    # alone.
    #
    # THE 2 FIGURES THAT STOOD HERE UNTIL 2026-10-02 WERE BOTH FALSE. They said
    # a whole-document scope refuses 78 of 95 (82.1053%) and the section scope
    # "1 of the 3 briefs carrying an output section" -- asserted after looking at
    # 3 briefs by hand. Measured over all 95: section scope refuses 12
    # (12.6316%, Wilson [7.3757%, 20.7921%]), whole-document 15 (15.7895%,
    # Wilson [9.8085%, 24.4296%]). Producer:
    # scripts/brief_disagreement_field_effect_2026-10-02.py.
    #
    # A STAR ROUND IS WHERE THIS MATTERS MOST. Its purpose is to reconcile, so it
    # is the round most able to produce agreement by deference -- which is not
    # evidence, and which this project does not accept as confirmation.
    # ★ NO LEADING \b, repaired 2026-10-31. `\b` does NOT match between an
    # underscore and a letter, because an underscore is a word character -- so
    # `strongest_disagreement`, which is the field name
    # `bench/directives/universal/panel_brief_template.md` prescribes and which
    # every compliant brief uses, did NOT satisfy this check. A brief naming the
    # field EXACTLY as the template describes it was refused unless the
    # surrounding prose happened to repeat the word with a space in front.
    # Observed on the B21 joint brief, which listed `strongest_disagreement` as
    # a field and was refused; the check's own message demands a FIELD and not
    # prose, and as written it could only ever be satisfied BY prose. Raised as
    # pf:6a18bd7974ce. The right-hand boundary is kept, so "disagreement" and
    # "disagree" both match while an unrelated word cannot run on from it.
    elif not re.search(r"disagree", body, re.I):
        problems.append(
            "requires the seat to state its DISAGREEMENT: NOT FOUND — name "
            "disagreement as a FIELD in the output section, not as prose "
            "elsewhere. A round that reconciles is the one most likely to "
            "converge by deference, and deference is not evidence.")
    elif not _field_the_detector_can_read(body):
        # THE VALIDATOR WAS WEAKER THAN THE DETECTOR, SO A BRIEF COULD DECLARE A
        # FIELD NOTHING WOULD EVER RECOGNISE. Found 2026-10-06 by writing one:
        # the joint round's brief asked for `## Residual disagreement`, which
        # satisfies the loose `\bdisagree` test above and is INVISIBLE to
        # `carries_disagreement`, whose heading alternative requires the word to
        # open the line. Both seats disagreed substantively and the round was
        # reported as having lost its disagreement.
        #
        # This is the producer/consumer drift this project warns about, in the one
        # place it is least visible: 2 predicates about the same field, each
        # individually correct, disagreeing about what counts. The fix is not to
        # widen the detector -- the recorded 2026-10-02 entry says widening makes
        # it match MENTIONS -- but to hold the brief to the detector's OWN
        # definition, imported rather than restated.
        problems.append(
            "names disagreement in a form the reply detector CANNOT match: the "
            "output section must declare a field whose heading OPENS with the "
            "word (e.g. `## Disagreement`, or the template's 'strongest "
            "disagreement with the brief's own framing'). A qualifier in front "
            "of it (`## Residual disagreement`) satisfies a loose word search "
            "and is invisible to carries_disagreement, so every seat's reply "
            "would be recorded as having lost its disagreement.")
    return problems


def _field_the_detector_can_read(body: str) -> bool:
    """Would `carries_disagreement` recognise the field this brief declares?

    THE DETECTOR'S PATTERN CANNOT BE APPLIED TO A BRIEF DIRECTLY, and the first
    version of this check did exactly that and was wrong. `DISAGREEMENT_RE`'s
    heading alternative requires the word to open a LINE, which is true of a
    SEAT'S REPLY (`## Disagreement`) and false of a BRIEF, where the same field is
    declared as a list item (``- `## Disagreement` — a real body``). Applied raw,
    it refused correct briefs and passed the canonical template only by accident,
    because the template happens to contain the phrase "strongest disagreement"
    in prose.

    So each candidate line is NORMALISED to the heading a seat would write -- the
    bullet, the backticks and the hashes stripped -- and the detector's own
    imported pattern is applied to that. The question asked is the right one: does
    the brief declare a field whose HEADING opens with the word?

    The pattern is IMPORTED from panel_condition_compliance_2026-09-10.py, never
    restated, because a second copy is a second thing to drift and that drift is
    the defect this check exists to prevent.
    """
    import importlib.util
    import sys
    _p = (pathlib.Path(__file__).resolve().parent
          / "panel_condition_compliance_2026-09-10.py")
    try:
        spec = importlib.util.spec_from_file_location("cdsfl_pcc_for_brief", _p)
        m = importlib.util.module_from_spec(spec)
        sys.modules["cdsfl_pcc_for_brief"] = m
        spec.loader.exec_module(m)
    except Exception:
        # A check that cannot load must not silently pass the brief; but it must
        # not refuse every brief either, so it defers to the loose test above.
        return True
    rx = m.DISAGREEMENT_RE
    for raw in (body or "").splitlines():
        # Strip a list marker, then surrounding emphasis, backticks and hashes,
        # so what remains is the heading text the seat is being asked to write.
        line = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s*", "", raw)
        line = line.strip().strip("`").strip("*").strip()
        line = re.sub(r"^#{1,6}\s*", "", line).strip().strip("`").strip()
        if rx.search("\n" + line):
            return True
    # Also accept the phrasing the canonical template uses in prose.
    return bool(rx.search(body or ""))


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate a CDSFL panel brief.")
    # `nargs="?"` is DELIBERATE, added 2026-09-09 after the suite refused this
    # script. With a required positional, argparse reports the missing argument
    # BEFORE it reaches an unrecognised flag, so `--fix-timestamps` -- a flag this
    # script does not have -- produced "the following arguments are required"
    # rather than "unrecognized arguments". The repository guard on that exists
    # because a script that silently accepts a retired flag and does nothing with
    # it is the 118-day no-op again. Making the positional optional lets argparse
    # reach the unknown-flag check; the requirement is then enforced below, with a
    # clearer message than argparse's own.
    ap.add_argument("brief", type=Path, nargs="?", help="path to BRIEF.md")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    if a.brief is None:
        ap.error("a path to a BRIEF.md is required")
    if not a.brief.is_file():
        print(f"panel-brief: {a.brief} does not exist", file=sys.stderr)
        return 2
    # TASK A4: CURRENCY, checked at dispatch and reported as a WARNING.
    # It does not refuse: an unrelated edit to a named file is common and a
    # validator that blocks on it teaches people to skip the validator. It says
    # what moved and by how long, and the dispatcher decides.
    _stale = check_currency(a.brief)
    if _stale and not a.quiet:
        print("panel-brief: CURRENCY WARNING — the brief may have been overtaken:",
              file=sys.stderr)
        for _s in _stale:
            print(f"  {_s}", file=sys.stderr)
        print("  A brief that describes a file as it was is how 2 seats spent a "
              "round on a\n  bolted door (round 2, 2026-09-09). Re-read those "
              "sections before dispatch.", file=sys.stderr)
        print("  It compares MODIFICATION TIMES only: it cannot see a change to "
              "something the\n  brief describes without naming.", file=sys.stderr)
    text = a.brief.read_text(encoding="utf-8", errors="replace")

    # ★ COMPOSABILITY, REPORTED BESIDE THE CURRENCY WARNING AND FOR THE SAME
    # REASON. It is wired HERE rather than left as a function nobody calls: an
    # addition nothing reaches is not an addition, which this project has
    # confirmed 11 times. The 0.964029 archive refusal rate that forced the
    # demotion is recorded at `composability_advisory`.
    _comp = composability_advisory(text)
    if _comp and not a.quiet:
        print("panel-brief: COMPOSABILITY ADVISORY —", file=sys.stderr)
        for _c in _comp:
            print(f"  {_c}", file=sys.stderr)

    # TASK V6, SECOND HALF: numeric claims in the PROSE that nothing re-executes.
    # Reported, never refused -- see `undeclared_figures`.
    _bare = undeclared_figures(text)
    if _bare and not a.quiet:
        print(f"panel-brief: FIGURE COVERAGE — {len(_bare)} numeric claim(s) in "
              f"the prose are backed by no declared figure:", file=sys.stderr)
        print("  " + ", ".join(_bare[:12])
              + (f", ... and {len(_bare) - 12} more" if len(_bare) > 12 else ""),
              file=sys.stderr)
        print("  A declared figure is RE-EXECUTED. A number typed in a sentence "
              "is not,", file=sys.stderr)
        print("  and that is exactly how `gamma is 0.451` reached 2 seats when "
              "it is 0.415413.", file=sys.stderr)
        if not re.search(r"20\d\d-\d\d-\d\d", text):
            # A RATE TRAVELS WITH ITS DATE, the sibling of
            # `measured-rate-travels-with-its-script`. Added 2026-09-11 after a
            # seat pointed out that round 12's brief quoted 67 DONE entries,
            # 5026 test functions and 112 scripts as though current, against a
            # list that was at 80, 5091 and 113 by the time it was read. None of
            # it changed a conclusion; all of it invites the reproduction
            # failures the brief was asking about.
            print("  AND THIS BRIEF CARRIES NO DATE AT ALL. Every count above "
                  "is measured against a\n  corpus that grows; undated, a "
                  "reader cannot tell drift from disagreement.",
                  file=sys.stderr)
    problems = validate(text)
    # Declared figures are RE-EXECUTED, not trusted. See check_declared_figures.
    problems += check_declared_figures(text, brief_path=a.brief)
    if problems:
        print(f"panel-brief: REFUSED — {a.brief} fails {len(problems)} required check(s):",
              file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        print(f"\n  The format is {TEMPLATE.relative_to(REPO)}.", file=sys.stderr)
        print("  4 of the 6 seats are PAID; a defective brief costs money and "
              "returns nothing usable.", file=sys.stderr)
        return 1
    if not a.quiet:
        print(f"panel-brief: {a.brief.name} carries all {len(CHECKS)} required sections")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
