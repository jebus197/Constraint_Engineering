#!/usr/bin/env python3
"""Read and maintain the machine-readable markers on the CDSFL master task list.

A NOTE ON THE FUNCTION NAMES. `parse_entries` and `parse_events` were both called
`parse` until 2026-09-09, when the suite refused a commit: a repository guard
collects, BY NAME, every function returning a tuple and then objects when such a
name is bound whole and tested for truth. `parse` in
scripts/remote_bridge_recovery_2026-09-09.py returns a tuple, so it poisoned every
other `parse` in the tree. The guard's name-based scope is a deliberate
over-reach -- it cannot resolve which `parse` a call meant -- and the right answer
is not to weaken it but to stop using a name so generic that two unrelated
functions collide under it. Rule 19, name the subject, applied to code.

WHY THIS EXISTS. On 2026-09-09 two different regular expressions over
`experimental_notes/CDSFL_MASTER_TASK_LIST.md` counted 29 entries and 48. A third,
stricter one counted 23. The true figure is 59. A list that cannot be counted
cannot be reported on, and a task-list pulse built on a regex would inherit the
ambiguity it was meant to remove. So every entry carries an explicit marker and
this module is the only thing that reads or writes them.

THE TWO VOCABULARIES, AND WHY BOTH. The founder asked, verbatim: "Can you not use
them both to cross check the list?" They are orthogonal, which is what makes the
cross-check worth having rather than redundant:

  state  -- OPEN / DONE / BLOCKED / DEFERRED. The state of the TASK.
  status -- PROPOSED / BUILT / TESTED / COMMITTED / ENABLED. Note standard Rule 20,
            the maturity of the WORK PRODUCT.

Neither determines the other. A COMMITTED item can still be OPEN, because
committed is not enabled. A DONE item can carry no code at all when it is a
documentation write-back. Enumerating the joint space gives 20 cells of which 17
are reachable and 3 are contradictory:

    state=DONE with status in {PROPOSED, BUILT, TESTED}

which is a task closed before its work was committed. A single vocabulary cannot
express that fault. `--check` reports it.

The marker is an HTML comment so it is invisible in rendered markdown and does not
disturb the prose the founder reads.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

#: ★ A SEAM, FOR B256's BEFORE/AFTER READER EXECUTOR (2026-12-12).
#: The shrink B256 proposes -- reducing settled entries to heading-plus-marker
#: and moving their prose to a dated archive -- is verifiable only by RUNNING the
#: readers against both versions, which the audit's own closing paragraph says
#: NOTHING IN THE TREE DID. It could not: this constant was a hard-coded path, so
#: no reader could be pointed at a candidate list without mutating the live one
#: -- and this session has already shown what concurrent in-place mutation of a
#: live file costs.
#:
#: DEFAULT UNCHANGED. With `CDSFL_TASK_LIST` unset the value is byte-identical to
#: what it was, so every one of the 92 non-test readers behaves exactly as before.
#: `a seam makes an unrunnable test runnable`.
#:
#: NOTE FOR A READER OF `set_marker`: its `path` default is bound at DEFINITION
#: time from this constant, so the override must be in the environment BEFORE the
#: module is imported. That is why the executor redirects per SUBPROCESS rather
#: than by reassigning the attribute -- `a default argument is bound at definition`.
_LIST_OVERRIDE = (os.environ.get("CDSFL_TASK_LIST") or "").strip()
LIST = (Path(_LIST_OVERRIDE).expanduser().resolve() if _LIST_OVERRIDE
        else REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md")

#: WITHDRAWN added 2026-09-09, on the cross-check's first run. It flagged entry
#: 1.3 as state=DONE status=PROPOSED and was RIGHT to: an item the founder closed
#: by ruling has no work product, so no Rule 20 status describes it and DONE
#: falsely implies work was completed. Neither vocabulary could express "closed
#: because it will not be done", which is a real and common outcome here. The
#: contradiction was genuine; the remedy is a missing word, not a looser rule.
STATES = ("OPEN", "DONE", "BLOCKED", "DEFERRED", "WITHDRAWN")
STATUSES = ("PROPOSED", "BUILT", "TESTED", "COMMITTED", "ENABLED")
CONTRADICTORY = {("DONE", "PROPOSED"), ("DONE", "BUILT"), ("DONE", "TESTED")}

#: An entry opens with a bolded identifier. Both punctuation styles are in use --
#: `**R1. Title**` and `**6.1** Title` -- and both must match, because the reason
#: this module exists is that a pattern matching only one of them undercounted.
#: CORRECTED 2026-09-09, immediately after the first --apply run. The first
#: version required a period after the identifier, so `**R1. Title**` matched and
#: `**0.1 Title` did not: 16 real entries were silently skipped and the tool
#: reported the list "coherent" while ignoring a quarter of it. A parser that
#: silently omits is worse than one that fails, because it reports success.
#: Now: identifier, then a period, or `**`, or whitespace.
ENTRY = re.compile(r"^\*\*((?:[A-Z]{1,2})?\d+(?:\.\d+)?[a-z]?)(?:\.\*\*|\*\*|\.|)\s")
#: The marker, with an OPTIONAL trailing `evidence:` field.
#:
#: WHY EVIDENCE WAS ADDED (2026-09-10). The founder asked whether this engine
#: ensures the work can be completed mechanically. It did not. `CONTRADICTORY`
#: below refuses an entry only when its own 2 labels disagree with each other;
#: nothing ever compared a DONE marker against the repository. So the engine
#: recorded what the assistant CLAIMED. Measured the same night by 18 adversarial
#: agents re-running the tests rather than reading the claims: **11 of 19 DONE
#: entries were overstated, 57.89%, Wilson [36.3%, 76.9%]**, 2 reviewers agreeing
#: on every one, and 1 of the 11 was a live regression shipped to HEAD.
#:
#: The field is optional in the REGEX and required by the suite guard, so adding
#: it cannot break an entry that predates it while a DONE entry without it fails.
#: WHY `ruled` WAS ADDED (2026-10-16), and it closes a defect the founder
#: predicted from the symptom. He asked: *"Of the 13 decisions, are you certain
#: none of these are items I have previously ruled on? This seems an unusually
#: large HIL queue, which traditionally has been a strong indicator of
#: mechanical, and/or implementation/process failure."* It was.
#:
#: THE GAP. `state` is lifecycle (OPEN/DONE/BLOCKED/WITHDRAWN) and `status` is
#: build state (PROPOSED/BUILT/TESTED/COMMITTED/ENABLED). BOTH describe the
#: WORK. Nothing recorded whether the FOUNDER HAD RULED. So a ruling he gave
#: that was not immediately executed left its entry indistinguishable from one
#: he had never seen, and the morning report re-presented it as a decision.
#:
#: MEASURED 2026-10-16: of the 13 decisions put to him, 5 should not have been,
#: 38.4615%, 95% Wilson [17.7097%, 64.4771%]. R1 is the clearest: he ruled
#: "Restart it" on 2026-08-07 and again on 2026-09-06, and 70 days later the
#: marker still read BLOCKED/PROPOSED and the item still presented as a decision.
#: Separately, rulings live in 29 dated documents in `experimental_notes/`
#: created at 1.1469 per week over 177 days, and the one named
#: `CDSFL_Founder_Decision_Register_2026-07-06.md` has 3 commits and was last
#: touched 2026-08-15 -- so no canonical register exists to consult either.
#:
#: THE FIELD IS OPTIONAL, exactly as `evidence` is and for the same stated
#: reason: adding it cannot break an entry that predates it. Verified before the
#: change rather than after -- 0 of 107 existing markers parse differently under
#: the new pattern, and 0 evidence values contain a pipe, which is what makes
#: bounding the evidence group at `|` safe.
#: ★ `responded:` ADDED 2026-11-09, AND IT IS NOT A SECOND NAME FOR `ruled:`.
#: `ruled:` SETTLES an entry -- `morning_report_build.decisions()` routes any
#: entry carrying one to `no_ruling_needed` unless `ruling_is_spent` says the
#: ruling has stopped settling it, so writing a date there to record "he
#: replied" SILENCES the entry. Measured 2026-11-09: 8 of 14 live entries
#: carried a ruling in their PROSE that the marker did not hold, and
#: backfilling 5 into `ruled:` removed all 5 from the decision list while each
#: still asked him something. `responded:` records THAT HE REPLIED and asserts
#: nothing about settlement.
#:
#: OPTIONAL, exactly as `evidence` and `ruled` are. Verified BEFORE the change:
#: 0 of 279 existing markers parse differently and 0 already used the keyword.
MARKER = re.compile(
    r"^<!--\s*task:\s*(\S+)\s*\|\s*state:\s*(\w+)\s*\|\s*status:\s*(\w+)"
    r"(?:\s*\|\s*evidence:\s*([^>|]*?))?"
    r"(?:\s*\|\s*ruled:\s*([^>|]*?))?"
    r"(?:\s*\|\s*responded:\s*([^>|]*?))?"
    #: ★ PARENT, added 2026-11-26 on his ruling "Build it now. I accept the
    #: model's recommedations." It is the entry whose working PRODUCED this one,
    #: and it is what makes a DEPTH derivable. OPTIONAL, in exactly the shape
    #: `responded` already uses, because all 418 existing markers lack it and a
    #: required group would stop every one of them parsing.
    r"(?:\s*\|\s*parent:\s*([^>|]*?))?\s*-->")

#: Lines that LOOK like entries but are prose opening with a number in bold.
#: Listed explicitly rather than filtered by a heuristic, so that adding a real
#: entry beginning with a digit cannot be silently swallowed by a clever rule.
NOT_ENTRIES = ("11 tests", "1158 findings")


@dataclass
class Entry:
    ident: str
    line_no: int          # 1-based line of the entry heading
    text: str
    state: str | None
    status: str | None
    evidence: tuple = ()
    #: The date the FOUNDER RULED on this entry, or None if he has not. A
    #: DEFAULT is given deliberately: `parse_entries` and every other caller
    #: constructs `Entry` positionally with 6 arguments, so a 7th field without
    #: a default would break ~20 importers at once.
    ruled: str | None = None
    #: The date he REPLIED, which is NOT the date he settled it. See the
    #: note on MARKER. Defaulted for the same reason `ruled` is.
    responded: str | None = None
    #: The entry whose working PRODUCED this one, or None for a founding entry.
    #: Defaulted for the same reason the 2 above are: `parse_entries` and ~20
    #: importers construct `Entry` positionally.
    #:
    #: ★ WHY IT EXISTS. The master task list is a findings log AND a work queue,
    #: so working an entry adds entries to the list the stop condition reads --
    #: a branching process with a measured offspring mean of 1.201201, above 1,
    #: whose expected total progeny is therefore INFINITE and which never empties
    #: with probability 0.991755 to 0.999210 across his stated cohort of 12 to
    #: 20. Truncating it at a DEPTH makes the expected total finite for EVERY
    #: offspring mean. Parentage is the 1 field a depth needs.
    #: Producer for the limit: scripts/what_depth_limit_does_his_own_band_imply_2026-11-26.py
    parent: str | None = None


def _is_entry(line: str) -> bool:
    if not ENTRY.match(line):
        return False
    body = line.lstrip("*")
    return not any(body.startswith(p) for p in NOT_ENTRIES)


SUPPLEMENTARY = "# SUPPLEMENTARY LIST"


def end_of_entries(lines: list[str]) -> int:
    """Index of the first line past the last entry of the CANONICAL section.

    NOT "past the last task entry" -- the wording this docstring carried until
    2026-10-30, when 72 of 186 entries were measured to lie beyond the index it
    returns. Behaviour is unchanged and 6 callers rely on it; only the claim is
    corrected, and `next_section_start` below is the form that takes an origin.

    THE LAST ENTRY ABSORBS EVERYTHING AFTER IT. Every consumer slices a body as
    "this entry's heading to the next heading, or to end of file for the last
    one", which was harmless while the file held nothing but entries. On
    2026-09-11 a SUPPLEMENTARY LIST of 59 items was appended, and the last entry
    silently grew by 7,612 characters of table.

    It stopped being latent on 2026-09-17: `blocker_triage` read the term
    "verdict-tuple" out of that table, found it inside what it believed was
    entry W1, and reported W1 as declaring a dependency on it. W1 contains 0
    occurrences of the term.

    ONE DEFINITION, 6 CALLERS, because repairing 1 of 6 copies is precisely how
    this class of defect survives being found.
    """
    return next_section_start(lines, 0)


def next_section_start(lines: list[str], after: int = 0) -> int:
    """First line index at or after `after` that opens a non-entry section.

    ★ THE `after` PARAMETER IS THE 2026-10-30 REPAIR, AND THE DEFECT IT CLOSES
    WAS MEASURED, NOT PREDICTED. `end_of_entries` searched from the START of the
    file, so once real entries were appended BEYOND the supplementary heading it
    returned a boundary that lies BEFORE them. Measured on the live list that
    day: the sentinel sits at index 865 while 72 of the 186 entries begin after
    it, every one of them carrying a real task marker -- including all 6 then
    OPEN (B21, B22, C1, B41, B50, R1). z3 returns `unsat` for "an entry at or
    beyond the cut is scanned", so the loss was structural rather than flaky.

    2 CONSEQUENCES, BOTH OBSERVED. `blocker_triage.blocks_progress` truncated
    its universe to the 114 entries before the sentinel and so could not see a
    single OPEN entry; it answered "nothing is waiting" for all 6 because it had
    not read any of them. And the idiom shared by 5 other callers -- next
    entry's line, else `end_of_entries` -- INVERTED for the final entry, since
    1403 > 865, giving R1 a body of 0 characters where its true body is 5,981.

    WHY A PARAMETER AND NOT A NEW SENTINEL. The 2026-09-17 property must
    survive: the last CANONICAL entry's body must still stop at the
    supplementary heading rather than absorbing it. Searching from the entry's
    own start preserves that exactly -- for an entry before the sentinel the
    answer is unchanged -- while giving the right answer for one after it.
    """
    return next((i for i, l in enumerate(lines)
                 if i >= after and l.startswith(SUPPLEMENTARY)), len(lines))


def body_bounds(lines: list[str], starts: list[int], n: int) -> tuple[int, int]:
    """(start, end) line indices of entry `n`'s body. THE one definition.

    The idiom this replaces was copied into 6 call sites, which is how
    `end_of_entries` could be repaired in 2026-09 and still be wrong in 5 of
    them. The body runs to whichever comes first: the next entry's heading, or
    the start of the next non-entry section.
    """
    start = starts[n]
    nxt = starts[n + 1] if n + 1 < len(starts) else len(lines)
    #: looked for no further than the next heading: past it, `nxt` is the answer. To
    #: the end of the file, for every entry, it was half the time his report took.
    return start, next((i for i in range(start, nxt)
                        if lines[i].startswith(SUPPLEMENTARY)), nxt)


def parse_entries(path: Path = LIST) -> list[Entry]:
    lines = path.read_text().splitlines()
    out: list[Entry] = []
    for i, line in enumerate(lines):
        if not _is_entry(line):
            continue
        ident = ENTRY.match(line).group(1)
        state = status = None
        evidence: tuple = ()
        ruled: str | None = None
        responded: str | None = None
        parent: str | None = None
        if i + 1 < len(lines):
            m = MARKER.match(lines[i + 1])
            if m:
                state, status = m.group(2), m.group(3)
                raw = (m.group(4) or "").strip()
                evidence = tuple(x.strip() for x in raw.split(",") if x.strip())
                ruled = (m.group(5) or "").strip() or None
                responded = (m.group(6) or "").strip() or None
                parent = (m.group(7) or "").strip() or None
        out.append(Entry(ident, i + 1, line, state, status, evidence,
                         ruled, responded, parent))
    return out


def unsupported_done_entries(failed_nodeids, path: Path = LIST) -> dict[str, list[str]]:
    """DONE entries whose named evidence produced a failure this session.

    WHY THIS EXISTS, and it is the gap the guard shipped with. The DONE-evidence
    guard checks that each named file EXISTS, contains a real asserting test, and
    sits where the suite collects it. **It never checks that the test passes.**

    Proven on 2026-09-10 and not hypothetically: task V3 was marked DONE naming
    `bench/tests/test_note_lint_guard_2026-09-09.py`, that file went 10 of 10 RED
    when task V1 added a 6th guard to `hooks/pre-commit` and V3's fixture still
    built its repository with 4, and the DONE-evidence guard stayed green
    throughout. A completion claim was standing on a wholly failing test.

    This maps failures back to the entries that claim them, so a red suite says
    WHICH completion claims it invalidates rather than only how many tests broke.
    It adds no test runs: it reads outcomes the session already produced.

    `failed_nodeids` is any iterable of pytest node ids ("path::test_name").
    """
    failed_files = {str(n).split("::", 1)[0].replace("\\", "/")
                    for n in failed_nodeids}
    out: dict[str, list[str]] = {}
    for e in parse_entries(path):
        if e.state != "DONE":
            continue
        hit = [ev for ev in e.evidence
               if any(f.endswith(ev) or ev.endswith(f) for f in failed_files)]
        if hit:
            # MERGE, NEVER OVERWRITE. Found 2026-09-11 by the fable seat in panel
            # round 11 and reproduced before accepting. With 2 entries sharing an
            # identifier -- which happened the same day this guard shipped, when
            # 4 new entries reused Section P's own P1 to P4 -- the second
            # assignment DELETED the first entry's failing evidence from the
            # report. A guard keyed on identifiers, silently losing a finding to
            # a duplicate identifier, is the "a model can delete a finding by
            # repeating itself" shape in a new place.
            #
            # The duplicate ids are separately forbidden by
            # bench/tests/test_no_orphan_task_markers_2026-09-11.py, but a
            # reporter that loses data when its input is malformed is a second
            # defect and is fixed on its own terms.
            out[e.ident] = sorted(set(out.get(e.ident, ())) | set(hit))
    return out


def infer(text: str) -> tuple[str, str]:
    """Best-effort defaults for an entry with no marker yet.

    Deliberately simple and reviewable. It is applied ONCE, and the result is
    then edited by hand where wrong; it is not a standing classifier.
    """
    up = text.upper()
    status = next((s for s in reversed(STATUSES) if re.search(rf"\b{s}\b", up)), "PROPOSED")
    if "CLOSED BY FOUNDER RULING" in up:
        state = "WITHDRAWN"
    elif "COMMITTED AND ENABLED" in up:
        state = "DONE"
    elif "DEFERRED" in up:
        state = "DEFERRED"
    elif re.search(r"\bBLOCKED ON\b", up):
        state = "BLOCKED"
    else:
        state = "OPEN"
    return state, status


def register_deferrals(store=None) -> dict[str, tuple[str, str]]:
    """Deferral as the REGISTER records it: {task_ref: (when, reason)}.

    HIS RULING, 2026-10-29, annotation 11 of
    `Responses/Decisions_Awaiting_You_2026-10-29.txt`: *"I accept your
    recommendation. fr"*, against the recommendation to *"Make the register the
    single source and have the marker derived from it, rather than the reverse"*.

    WHY THE REGISTER AND NOT THE MARKER. The register is the stricter of the 2:
    `defer` REFUSES without a stated reason and without a caller-supplied
    timestamp, and `close` refuses a terminal status without a verification. A
    marker is a hand-written word in a markdown comment and can say DEFERRED with
    no reason at all. A derived marker cannot drift from the register; the reverse
    arrangement lets it.

    IMPORTED LAZILY so this module stays usable where the register is not
    importable -- a `git archive` export, or a consumer that only wants to count
    entries. A missing register yields an EMPTY mapping, which makes
    `effective_state` fall back to the marker exactly as before this existed.
    """
    if store is None:
        try:
            if str(REPO) not in sys.path:
                sys.path.insert(0, str(REPO))
            from bench.ticket_store import TicketStore
            store = TicketStore()
            store.load()
        except Exception:                                    # pragma: no cover
            return {}
    out: dict[str, tuple[str, str]] = {}
    try:
        tickets = store.deferred_tickets()
    except Exception:                                        # pragma: no cover
        return {}
    for t in tickets:
        if getattr(t, "task_ref", ""):
            out[t.task_ref] = (t.deferred, t.deferred_reason)
    return out


def effective_state(entry: "Entry", deferrals: dict[str, tuple[str, str]]) -> str | None:
    """The entry's state WITH THE REGISTER AUTHORITATIVE over the marker.

    A TERMINAL MARKER WINS OVER A DEFERRAL, and that is not an exception to his
    ruling -- it is what the ruling means. DONE and WITHDRAWN are outcomes; a
    deferral is a statement about WHEN live work will happen. An entry that is
    finished is not "deferred to the end of the list", and reporting it so would
    put closed work back in front of him. Only a live state is overridden.
    """
    if entry.state in ("DONE", "WITHDRAWN"):
        return entry.state
    if entry.ident in deferrals:
        return "DEFERRED"
    return entry.state


def deferral_disagreements(path: Path = LIST, store=None,
                           deferrals: dict | None = None) -> dict[str, list[str]]:
    """Where the marker and the register disagree about deferral, in both directions.

    ★ `deferrals` MAKES THE SOURCE EXPLICIT, and the first version read it from a
    global. Added 2026-10-29 after the full board found the cost. The register's
    `task_ref` values name entries of the CANONICAL list and nothing else, so
    deriving them while checking a temporary listing turned every real deferral
    into "the register defers B13, which is not an entry this parser recognises".
    The first repair for that disabled the comparison outright for any
    non-canonical path -- a capability REMOVED to silence a false positive, which
    the additive standard forbids without a measurement showing the replacement
    dominates. It also broke the guard that exists to prove the drift IS reported,
    which is how the removal was caught.

    So the comparison now always runs and the DATA is what varies: pass
    `deferrals` to state them, or leave it None to derive them from the register
    when, and only when, the listing is the canonical one.
    """
    #: AN EXPLICITLY SUPPLIED SOURCE IS ALWAYS HONOURED. A caller that passes
    #: `deferrals` or a `store` has stated where the deferrals come from, so the
    #: canonical-path fallback must not override it -- `test_a_deferral_on_an
    #: _unknown_entry_is_named` passes a store with a temporary listing and is
    #: entitled to have it read. The fallback exists only for the caller that
    #: states NOTHING, where reading the live register against a temporary
    #: listing would compare 2 unrelated things.
    if deferrals is None:
        deferrals = (register_deferrals(store)
                     if store is not None or Path(path).resolve() == LIST.resolve()
                     else {})
    entries = parse_entries(path)
    marker_says = {e.ident for e in entries if e.state == "DEFERRED"}
    live = {e.ident for e in entries if e.state not in ("DONE", "WITHDRAWN")}
    known = {e.ident for e in entries}
    return {
        "marker_only": sorted(marker_says - set(deferrals)),
        "register_only": sorted((set(deferrals) & live) - marker_says),
        "register_defers_a_closed_entry": sorted(set(deferrals) & (known - live)),
        "register_defers_an_unknown_entry": sorted(set(deferrals) - known),
    }


def derive_deferred_markers(path: Path = LIST, apply: bool = False,
                            store=None) -> tuple[int, list[str]]:
    """Rewrite each disagreeing marker to the state the register implies.

    Returns (number changed or changeable, lines describing each). With
    ``apply=False`` nothing is written, which is how it is reported inside
    `--check`.

    ONLY `register_only` IS REWRITTEN. A marker saying DEFERRED where the
    register is silent is NOT quietly cleared, because the register being silent
    may mean the item has no ticket at all rather than that it is due -- and
    erasing a deferral the founder wrote by hand would be destroying a statement
    of his, not deriving from a source. Those are REPORTED for a decision.
    """
    dis = deferral_disagreements(path, store)
    changes: list[str] = []
    for ident in dis["register_only"]:
        changes.append(f"{ident}: marker -> state: DEFERRED (the register defers it)")
        if apply:
            set_marker(ident, state="DEFERRED", path=path)
    for ident in dis["marker_only"]:
        changes.append(
            f"{ident}: marker says DEFERRED and the register does not — "
            f"REPORTED, never auto-cleared, because the register may simply "
            f"hold no ticket for it")
    return len(dis["register_only"]), changes


def _marker_shaped_line_near(path: Path, line_no: int, window: int = 4) -> str | None:
    """A line that opens like a marker but does not parse, near an entry.

    Added 2026-11-26 so `check()` can tell a MISSING marker from a PRESENT one
    the parser rejects. The 2 need different repairs and the message used to name
    only the first. The window is small and looks FORWARD from the heading,
    because a marker follows its entry heading in every one of the 418 live
    entries; a wider search would start claiming a neighbour's marker.
    """
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    for ln in lines[max(0, line_no - 1): line_no - 1 + window]:
        t = ln.strip()
        if t.startswith("<!-- task:") and not MARKER.match(t):
            return t
    return None


def check(path: Path = LIST, deferrals: dict | None = None) -> tuple[int, list[str]]:
    """Return (exit code, problems). 0 problems means the list is coherent.

    `deferrals` is forwarded to `deferral_disagreements`; see its docstring for
    why the source is a parameter rather than a global read.
    """
    entries = parse_entries(path)
    problems: list[str] = []
    if not entries:
        return 1, [f"{path}: no entries parsed at all, which cannot be right"]

    # ★ DEFERRAL IS THE REGISTER'S TO STATE, on his ruling of 2026-10-29. The 2
    # representations were independent and disagreed in both directions on the
    # day the ruling was given: the register deferred 5 live entries the markers
    # called OPEN. Reported here rather than silently reconciled, because a
    # checker that repairs without reporting hides the drift it exists to find.
    #: THE COMPARISON ALWAYS RUNS; only its DATA is conditional, and that moved
    #: into `deferral_disagreements` on 2026-10-29. An earlier version skipped
    #: the comparison entirely for a non-canonical path, which removed drift
    #: reporting for every caller that is not the canonical list and silenced
    #: the guard written to prove the drift is reported at all.
    #: ★ THE DEPTH LIMIT IS REPORTED HERE, which is what makes it reachable.
    #: Added 2026-11-26 on his ruling. `DEPTH_LIMIT` and `depth_escalations`
    #: defined and called by nothing would be the unwired addition
    #: `additive-standard` forbids in as many words -- 11 confirmed defects in
    #: this project were exactly that, including a severity checker that decided
    #: nothing. This checker already runs on every board and on every turn
    #: through `hooks/task_list_pulse.py`, so wiring it here needs no hook edit
    #: and no new surface.
    #:
    #: IT REPORTS RATHER THAN REFUSES THE WORK. An entry past the limit is not
    #: closed, deleted or hidden: it ESCALATES to him through the route that
    #: already exists, and it stays live, counted and presented. That is his own
    #: 2026-11-25 framing of a low-impact item, and it is the industry go/no-go
    #: step rather than a silent drop.
    for _ident, _d, _par in depth_escalations(path=path):
        if _d < 0:
            problems.append(
                f"{path.name}: {_ident} has a CYCLIC parent chain through "
                f"{_par!r}, so it has no depth at all. A cycle cannot be walked "
                f"and must be broken before the depth limit means anything.")
        else:
            problems.append(
                f"{path.name}: {_ident} sits at depth {_d} through parent "
                f"{_par!r}, past the limit of {DEPTH_LIMIT}. It ESCALATES to the "
                f"founder through THIS report, which the pre-commit board and "
                f"hooks/task_list_pulse.py both carry, rather than being worked; "
                f"it is not closed and nothing is lost by it.")

    _dis = deferral_disagreements(path, deferrals=deferrals)
    for _ident in _dis["register_only"]:
        problems.append(
            f"{path.name}: {_ident} is deferred in the register and its marker "
            f"does not say so. The register is the single source; run "
            f"`python3 scripts/task_list_markers.py --derive-deferrals --apply` "
            f"to derive the marker from it.")
    for _ident in _dis["marker_only"]:
        problems.append(
            f"{path.name}: {_ident} has marker state DEFERRED and the register "
            f"does not defer it. Either the register is missing a ticket for it "
            f"or the deferral is discharged — decide, do not auto-clear.")
    for _ident in _dis["register_defers_an_unknown_entry"]:
        problems.append(
            f"{path.name}: the register defers {_ident}, which is not an entry "
            f"this parser recognises, so the deferral is invisible on the list.")

    # AN ORPHANED MARKER IS AN INVISIBLE ENTRY, and this reported nothing.
    #
    # FOUND 2026-10-17 BY A CONTROLLED TEST, after C24 was written with a
    # heading opening `★ **C24.` rather than `**C24.`. `ENTRY` requires the
    # line to start with the bold span, so the heading was not recognised, the
    # entry did not exist for any consumer -- the ticket register, the
    # DONE-evidence guard, the counts, the resume pointer -- and this checker
    # still answered "coherent, 0 problems". Injecting a deliberately orphaned
    # marker reproduced it exactly.
    #
    # THE EXISTING GUARD DOES NOT COVER THIS. `test_no_entry_is_swallowed_by_an_edit`
    # compares the identifier SET against HEAD, so it catches an entry that
    # DISAPPEARS. An entry that never appeared is absent from both sides and
    # passes. The 2 checks are complementary, which is why this is a separate
    # one rather than a widening of that.
    #
    # `ENTRY` is deliberately NOT widened to admit a leading star: the star
    # marks an ADDENDUM in this file, and an addendum's first line routinely
    # names an identifier -- `★ **C19 IS BUILT ...` -- so admitting it would
    # mint a phantom entry for every addendum written. Naming the orphan is
    # exact; loosening the pattern would guess.
    parsed = {e.ident for e in entries}
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        m = MARKER.match(line.strip())
        if m and m.group(1) not in parsed:
            problems.append(
                f"{path.name}:{n}: marker for {m.group(1)} has no entry heading "
                f"the parser recognises, so the entry is invisible to every "
                f"consumer. An entry heading must begin with its bold "
                f"identifier, as in **{m.group(1)}. ...**")

    seen: dict[str, int] = {}
    for e in entries:
        if e.state is None:
            #: ★ DISTINGUISH "NO MARKER" FROM "A MARKER THAT WOULD NOT PARSE",
            #: corrected 2026-11-26. The free `fable` seat reported that a
            #: marker whose optional fields are out of order loses the whole
            #: marker. On execution that is TRUE OF THE PARSE and FALSE OF THE
            #: SILENCE: `check()` already reports the entry and exits 1, so the
            #: board refuses the commit -- so the finding is PARTLY REFUTED and
            #: the strict pattern is kept, because
            #: `test_the_check_catches_a_misordered_marker` pins that strictness
            #: deliberately and order-independence would retire a guard written
            #: to keep this very hole shut.
            #:
            #: What WAS wrong is the diagnosis. "has no marker" sent a reader
            #: looking for an absent line when the line is present and
            #: misordered, which is a different repair. The field order is
            #: named here because that is the one thing the reader needs.
            _near = _marker_shaped_line_near(path, e.line_no)
            if _near:
                problems.append(
                    f"{path.name}:{e.line_no}: entry {e.ident} HAS a marker "
                    f"line that the parser cannot read, so its state is lost. "
                    f"The optional fields are ORDER-SENSITIVE and must appear "
                    f"as evidence, then ruled, then responded, then parent. "
                    f"Found: {_near.strip()}")
            else:
                problems.append(
                    f"{path.name}:{e.line_no}: entry {e.ident} has no marker")
            continue
        if e.state not in STATES:
            problems.append(f"{path.name}:{e.line_no}: {e.ident} state {e.state!r} is not one of {STATES}")
        if e.status not in STATUSES:
            problems.append(f"{path.name}:{e.line_no}: {e.ident} status {e.status!r} is not one of {STATUSES}")
        if (e.state, e.status) in CONTRADICTORY:
            problems.append(
                f"{path.name}:{e.line_no}: {e.ident} is state={e.state} but status={e.status}. "
                f"A task cannot be done before its work was committed.")
        if e.ident in seen:
            problems.append(f"{path.name}:{e.line_no}: identifier {e.ident} already used at line {seen[e.ident]}")
        seen[e.ident] = e.line_no
    return (1 if problems else 0), problems


#: Where a DONE entry's evidence must live for the suite to run it. The
#: DONE-evidence guard resolves containment rather than matching this as a
#: prefix, because `bench/tests/../../../tmp/test_x.py` matches the prefix and
#: resolves outside the repository -- cc2 defeated the first version that way
#: in panel review on 2026-09-10.
#: RELATIVE, and resolved against the caller's root. Written first as
#: `REPO / "bench" / "tests"`, an absolute path, which made `evidence_objections`
#: ignore its own `root` argument: every check against a temporary tree refused
#: a perfectly sound file as "outside". Its own guard caught it on the first run
#: -- 6 of 13 red -- which is what a parameter that nothing exercises looks like.
EVIDENCE_HOME = Path("bench") / "tests"


def _asserts_something(node, src: str) -> bool:
    """Does this test function assert anything that is not a truthy constant?

    `def test_hollow(): assert True` satisfied the first version of the
    DONE-evidence guard -- found by cc2 in panel review, 2026-09-10.
    """
    import ast
    for inner in ast.walk(node):
        if isinstance(inner, ast.Assert):
            test = inner.test
            if isinstance(test, ast.Constant) and bool(test.value):
                continue
            return True
    #: ★ `raises` MUST BE CODE, NOT PROSE. Found by the `fable` seat in the
    #: free round of 2026-11-10 as a CONSTRUCTED EXPLOIT: the fallback was a
    #: substring test over the function's SOURCE TEXT, so
    #: `def test_x(): x = "raises"` -- 0 assertions -- counted as asserting
    #: something, and so did a docstring reading "pytest.raises would be used
    #: here". A DONE entry could therefore name such a file as its evidence
    #: and the guard would agree. The word now has to appear as an attribute
    #: or a bare name in the parsed tree, which `execute-do-not-grep` is the
    #: general form of: a source assertion cannot tell a mention from a use.
    #: Measured by the seat before the change: 0 verdicts over the live list's
    #: named evidence files differ, so this closes a hole rather than moving a
    #: boundary.
    for inner in ast.walk(node):
        if isinstance(inner, ast.Attribute) and inner.attr == "raises":
            return True
        if isinstance(inner, ast.Name) and inner.id == "raises":
            return True
    return False


#: A trailing `:123` or `:123-456` in an `evidence:` value is a LINE REFERENCE,
#: not part of the filename. Defined here because 2 callers need it and a
#: duplicated copy is how they came to disagree.
LINE_REF = re.compile(r":\d+(?:-\d+)?$")


def evidence_objections(ident: str, evidence, root: Path = REPO) -> list[str]:
    """Every reason a DONE entry's named evidence is not evidence. [] if sound.

    ONE DEFINITION, TWO CALLERS, and that is the whole point of extracting it.
    The checks lived inline in `test_done_markers_carry_evidence_2026-09-10.py`
    and nowhere else, so the only thing that could object to a bad evidence
    value was the suite -- AFTER the marker had been written and a commit
    attempted. Three times in one session (tasks C16, B15 and the C2/C9 pair)
    an entry was marked DONE carrying either a prose annotation or a directory
    as its evidence, and each time the refusal arrived as a red suite rather
    than as a refusal to write.

    `set_marker` now calls this BEFORE writing, and the guard calls it instead
    of keeping its own copy, so the two cannot drift apart. Neither form
    asserts on the other's source text: both execute this function.
    """
    import ast

    out: list[str] = []
    if not evidence:
        return [f"task {ident}: DONE with no evidence named"]
    for name in evidence:
        #: ★ THE LINE REFERENCE IS STRIPPED, 2026-11-08. This read
        #: `root / name` with the WHOLE evidence string, so a citation of the
        #: form `bench/dm/_types.py:314` was looked up as a FILENAME and
        #: reported as "does not exist" while the file existed and the line sat
        #: well inside it. 7 such objections stood across B20, B93 and B94, and
        #: because `set_marker` calls this to REFUSE a write, closing any of
        #: them would have been refused for a reason that is not true.
        #:
        #: `LINE_REF` lives in this module rather than in the guard that first
        #: needed it, so the 2 callers cannot disagree about the convention --
        #: which is exactly how they came to disagree, the guard for B110
        #: having carried its own copy. That is this function's own docstring:
        #: one definition, two callers.
        target = (root / LINE_REF.sub("", name))
        if not target.exists():
            out.append(f"task {ident}: {name} does not exist")
            continue
        if target.is_dir():
            out.append(f"task {ident}: {name} is a directory, not a test file")
            continue
        resolved = target.resolve()
        home = (root / EVIDENCE_HOME).resolve()
        if not (home in resolved.parents or resolved.parent == home):
            out.append(f"task {ident}: {name} resolves to {resolved}, outside "
                       f"{home}, so nothing in the suite runs it")
            continue
        src = resolved.read_text(encoding="utf-8", errors="replace")
        try:
            tree = ast.parse(src, filename=name)
        except SyntaxError as exc:
            out.append(f"task {ident}: {name} does not parse ({exc})")
            continue
        funcs = [n for n in ast.walk(tree)
                 if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                 and n.name.startswith("test_")]
        if not funcs:
            out.append(f"task {ident}: {name} defines no test function")
            continue
        if not any(_asserts_something(n, src) for n in funcs):
            out.append(f"task {ident}: {name} has {len(funcs)} test "
                       f"function(s) and not one of them asserts anything")
    return out


#: ★ THE DEPTH LIMIT, DERIVED AND NOT CHOSEN -- his ruling 2026-11-26,
#: "Build it now. I accept the model's recommedations." ("recommedations" is
#: "recommendations".) The repair is the `cc2` seat's, from the joint round
#: `termination_and_tests_2026-11-25_joint`, where both free seats returned
#: SURVIVES WITH REPAIR on the goal-scoped stop condition.
#:
#: WHY A LIMIT AT ALL. Working an entry runs the 5-step cycle, whose FIND step
#: produces findings, and those findings become entries in the same list the stop
#: condition reads. Measured over 416 entries created and 333 closed against his
#: stated cohort of 12 to 20, the offspring mean is 1.201201, ABOVE 1, so the
#: expected total progeny of a founding entry is INFINITE and the list never
#: empties with probability 0.991755 to 0.999210 across that cohort. A process
#: TRUNCATED at depth D has expected total `sum_{i=0..D} m**i`, which is finite
#: for EVERY offspring mean -- 5.377280 here at D = 3, and still finite at an
#: offspring mean of 50. That is why the limit terminates the work and scoping
#: alone does not.
#:
#: WHY 3. Derived from the only numeric target for list SIZE he has ever given,
#: 12 to 20 items: 3 is the LARGEST depth whose expected total on-path work,
#: 10.7546 items from the 2 live on-path founding entries, stays inside the
#: STRICT end of that band. z3 returns unsat for any larger D at that end, so the
#: band selects it rather than leaving it to taste; at the loose end it would
#: admit 5, and the strict end is taken because overshooting his target is the
#: failure this exists to stop. Producer:
#: `scripts/what_depth_limit_does_his_own_band_imply_2026-11-26.py`.
#:
#: IT IS A SNAPSHOT AND SAYS SO. The on-path founding count is live, so re-run
#: the producer rather than quoting the number.
DEPTH_LIMIT = 3


def depth(ident: str, path: Path = LIST, _entries=None) -> int:
    """How many parent links separate this entry from a founding entry.

    A founding entry -- one with no parent -- has depth 0.

    ★ THE WALK IS CYCLE-SAFE, AND THAT IS NOT DEFENSIVE PADDING. `set_marker`
    refuses a self-parent and a dangling parent, but it cannot see a LONGER
    cycle: A naming B while B already names A passes both checks one edit at a
    time. An unguarded walk would then hang, and a hang in a module that
    `hooks/task_list_pulse.py` imports on EVERY TURN is worse than any wrong
    answer. On a cycle this raises rather than returning a number, because a
    cyclic chain has no depth and inventing one would be the fail-safe-recorded-
    as-a-fact failure.
    """
    es = {e.ident: e for e in (_entries if _entries is not None
                               else parse_entries(path))}
    seen: list[str] = []
    cur = ident
    while True:
        if cur in seen:
            raise ValueError(
                f"parent chain cycles at {cur!r}: {' -> '.join(seen + [cur])}")
        seen.append(cur)
        e = es.get(cur)
        if e is None or not e.parent:
            return len(seen) - 1
        cur = e.parent


def beyond_depth_limit(ident: str, path: Path = LIST, *,
                       limit: int | None = None, _entries=None) -> bool:
    """Is this entry deeper than the limit, so it ESCALATES rather than being worked?

    ★ `path` IS THE 2ND POSITIONAL, MATCHING `depth`. It was `limit`, so
    `beyond_depth_limit(ident, some_path)` bound a Path to `limit` and compared
    `int > PosixPath`. That raised `TypeError` rather than answering wrongly, so
    it was loud rather than silent -- but 2 sibling functions disagreeing on
    positional order is a trap, and it caught the author of both within an hour
    of writing them. `limit` is now keyword-only, so the wrong call cannot be
    written at all.

    ★ THE ROUTE NAMED HERE WAS WRONG UNTIL 2026-11-26 AND THE CORRECTION IS THE
    POINT. It said the escalation runs through `scripts/blocker_triage.py`.
    Measured by execution: that module contains 0 occurrences of `depth`,
    `beyond_depth_limit` or `depth_escalations`, and all 8 of its `parent`
    occurrences are OPERATING-SYSTEM process parents walked with `ps -o ppid=`,
    an unrelated sense of the same word. So the stated route did not exist. Found
    by the free `cc2` seat in the batch panel of 2026-11-26 and reproduced before
    repair.

    The route that DOES exist is `check()`'s own report, which the pre-commit
    board runs and which `hooks/task_list_pulse.py` injects into every turn. It
    was wired there from the start; only the sentence describing it was false.
    Wiring depth into `blocker_triage.py` as well was considered and rejected:
    `composability-requires-a-measurement` admits a composed fix only with a
    measurement showing it dominates either part alone, and there is none here.

    Nothing is deleted or closed by exceeding the limit: the entry stays live,
    counted and presented, which is what his 2026-11-25 framing requires of a
    low-impact item.
    """
    return depth(ident, path, _entries) > (DEPTH_LIMIT if limit is None else limit)


def depth_escalations(limit: int | None = None, path: Path = LIST) -> list[tuple]:
    """Every live entry past the limit, as (ident, depth, parent). Deepest first.

    DERIVED, NEVER STORED, for the same reason the 2 triage axes are derived:
    a stored bucket drifts from the axis it was computed from.
    """
    es = parse_entries(path)
    out = []
    for e in es:
        if (e.state or "") in ("DONE", "WITHDRAWN", "DEPRECATED"):
            continue
        try:
            d = depth(e.ident, path, es)
        except ValueError:
            #: A CYCLE IS REPORTED AS A CYCLE, not silently skipped: it is a
            #: defect in the record, and a surface that drops it hides the only
            #: evidence of it.
            out.append((e.ident, -1, e.parent))
            continue
        if d > (DEPTH_LIMIT if limit is None else limit):
            out.append((e.ident, d, e.parent))
    return sorted(out, key=lambda r: -r[1])


def set_marker(ident: str, *, state: str | None = None,
               status: str | None = None, evidence=None,
               ruled: str | None = None, responded: str | None = None,
               parent: str | None = None, path: Path = LIST) -> str:
    """Rewrite one entry's marker, REFUSING unsound DONE evidence.

    Fields not passed are carried over from the existing marker, so advancing
    `state` alone cannot silently drop a `ruled:` date the founder earned.

    THE REFUSAL IS THE POINT. Every previous close was an ad-hoc inline script,
    and three of them wrote an evidence value the suite then rejected. The
    worst shape was the quietest: a script guarded with `if "evidence:" not in
    marker`, which SKIPPED entries that already carried a `Responses annotation
    dated ...` value -- provenance for the question, not verification of the
    answer -- and so left the stale value in place while reporting success.

    Raises KeyError for an unknown identifier, ValueError for an unknown state
    or status, and ValueError listing every objection when the resulting entry
    would be DONE on evidence that is not a test the suite runs.
    """
    lines = path.read_text(encoding="utf-8").splitlines()
    idx = None
    for i, line in enumerate(lines):
        if _is_entry(line) and ENTRY.match(line).group(1) == ident:
            idx = i
            break
    if idx is None:
        raise KeyError(f"no task entry {ident!r} in {path}")

    marker_at = idx + 1
    existing = MARKER.match(lines[marker_at]) if marker_at < len(lines) else None
    if existing:
        cur_state, cur_status = existing.group(2), existing.group(3)
        cur_ev = tuple(x.strip() for x in (existing.group(4) or "").split(",")
                       if x.strip())
        cur_ruled = (existing.group(5) or "").strip() or None
        cur_responded = (existing.group(6) or "").strip() or None
        cur_parent = (existing.group(7) or "").strip() or None
    else:
        cur_state = cur_status = None
        cur_ev, cur_ruled, cur_responded, cur_parent = (), None, None, None

    new_state = state or cur_state
    new_status = status or cur_status
    new_ev = cur_ev if evidence is None else (
        (evidence,) if isinstance(evidence, str) else tuple(evidence))
    new_ruled = cur_ruled if ruled is None else (ruled or None)
    new_responded = (cur_responded if responded is None
                     else (responded or None))
    new_parent = cur_parent if parent is None else (parent or None)
    #: ★ A PARENT MUST NAME AN ENTRY THAT EXISTS, AND MUST NOT BE THE ENTRY
    #: ITSELF. Refused here rather than reported later, because `depth()` walks
    #: this chain and a dangling or self-referential link is the 1 input that
    #: makes a walk meaningless. `set_blocks` on the ticket store applies NO
    #: vocabulary check to its milestone and that is a recorded gap; this field
    #: does not repeat it.
    if new_parent:
        if new_parent == ident:
            raise ValueError(f"refusing to make {ident} its own parent")
        known = {e.ident for e in parse_entries(path)}
        if new_parent not in known:
            raise ValueError(
                f"refusing parent {new_parent!r} for {ident}: no such entry")

    if new_state not in STATES:
        raise ValueError(f"state {new_state!r} not in {STATES}")
    if new_status not in STATUSES:
        raise ValueError(f"status {new_status!r} not in {STATUSES}")
    if new_state == "DONE":
        objections = evidence_objections(ident, new_ev, root=path.parents[1])
        if objections:
            raise ValueError(
                f"refusing to mark {ident} DONE: " + "; ".join(objections))

    parts = [f"task: {ident}", f"state: {new_state}", f"status: {new_status}"]
    if new_ev:
        parts.append("evidence: " + ", ".join(new_ev))
    if new_ruled:
        parts.append(f"ruled: {new_ruled}")
    if new_responded:
        parts.append(f"responded: {new_responded}")
    if new_parent:
        parts.append(f"parent: {new_parent}")
    line = "<!-- " + " | ".join(parts) + " -->"

    if existing:
        lines[marker_at] = line
    else:
        lines.insert(marker_at, line)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return line


def apply_markers(path: Path = LIST) -> int:
    """Insert a marker under every entry that lacks one. Returns how many added."""
    lines = path.read_text().splitlines()
    out: list[str] = []
    added = 0
    i = 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        if _is_entry(line):
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            if not MARKER.match(nxt):
                ident = ENTRY.match(line).group(1)
                state, status = infer(line)
                out.append(f"<!-- task: {ident} | state: {state} | status: {status} -->")
                added += 1
        i += 1
    path.write_text("\n".join(out) + "\n")
    return added


#: ★ N3, 2026-11-09. LAZY AND FAIL-SAFE, DELIBERATELY, FOR 2 REASONS.
#: (1) CIRCULARITY: `how_many_decisions_actually_need_him_2026-11-01` imports
#: THIS module, so a module-level import back would be a cycle. Checked before
#: writing rather than discovered by a traceback.
#: (2) THE PULSE MUST NEVER FAIL. This line is printed on every turn by a
#: `UserPromptSubmit` hook. A summary that raises takes the clock and the task
#: count with it, so a missing or broken classifier degrades to NO LABEL rather
#: than to no pulse. Returning None is the degraded path and the caller omits
#: the label entirely.
def _whose_move(entries) -> tuple[int, int, str] | None:
    """(mine, his, the next OPEN entry's kind) or None if it cannot be decided."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "_hmdanh",
            Path(__file__).resolve().parent
            / "how_many_decisions_actually_need_him_2026-11-01.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules.setdefault("_hmdanh", mod)
        spec.loader.exec_module(mod)
        bodies = mod.bodies()
        LABEL = {"OWED": "awaits you", "MINE": "mine",
                 "GRANTED": "mine", "DEPENDENT": "blocked",
                 "HIS_DEFERRAL": "deferred by you"}
        mine = his = 0
        nxt_kind = ""
        for e in entries:
            if (e.state or "").upper() != "OPEN":
                continue
            k = mod.classify_text(e.state, e.ruled, bodies.get(e.ident, ""))["kind"]
            if k == "OWED":
                his += 1
            else:
                mine += 1
            if not nxt_kind:
                nxt_kind = LABEL.get(k, k.lower())
        return mine, his, nxt_kind
    except Exception:
        return None


#: How many words of an entry's own title are enough to identify it to him.
#: Short, because the roster carries 1 line per open entry on EVERY turn and a
#: context line nobody reads is a context line that costs tokens for nothing.
ROSTER_TITLE_WORDS = 9

#: ★ THE ROSTER IS NOW BOUNDED BY CONSTRUCTION, 2026-11-26.
#:
#: WHAT BROKE. `test_the_roster_is_bounded_so_it_cannot_flood_the_turn` asserted
#: `len(roster) < 4000` against a producer that emits 1 row PER OPEN ENTRY at a
#: fixed 9 words each, so the length grows linearly with the backlog and the
#: bound was a tripwire rather than a guarantee. Adding entries B276 and B277
#: took it to 4026 characters at 70 open entries and the guard refused -- for a
#: backlog that grew, which is the thing the roster exists to describe.
#:
#: WHY THE NUMBER WAS NOT SIMPLY RAISED. `scripts/cdsfl_sv.py:commit_timeout`
#: states the project's own ruling on this shape: "A LARGER TYPED NUMBER WOULD
#: ONLY MOVE THE DATE OF THE NEXT FAILURE". 4000 -> 4500 buys about 8 more
#: entries and then refuses again.
#:
#: WHAT IT DOES INSTEAD. `open_roster` now narrows the DESCRIPTOR WIDTH until
#: the whole roster fits the budget, trying 9 words down to 3, so every open
#: entry keeps a descriptor and the total can never exceed the ceiling. Only if
#: even 3 words overflows does it drop rows, and then it SAYS how many it
#: dropped rather than truncating silently. The 3-word floor is not arbitrary:
#: Rule 32 is satisfied by a content word from the entry's own title, and the
#: first words of a title are the identifying ones, so narrowing from the END
#: cannot remove what the rule needs -- which `test_the_roster_satisfies_rule_32_itself`
#: checks by feeding every row through the note lint's own predicate.
ROSTER_CHAR_BUDGET = 4000
#: ★ B221, 2026-12-11. The marker-problem tail injected into every turn was
#: UNBOUNDED. 360 is about 0.0576 of the measured 6248-character injection and
#: comfortably holds a readable diagnosis; the overflow is ANNOUNCED with its
#: own character count so a truncated message can never read as complete.
PROBLEM_TAIL_BUDGET = 360
ROSTER_MIN_TITLE_WORDS = 3


def entry_descriptor(text: str, words: int = ROSTER_TITLE_WORDS) -> str:
    """The first few words of an entry's own TITLE, for printing beside its code.

    THE TITLE, NOT THE BODY, and the reason is measured elsewhere in this
    project: `parse_entries` requires the marker at `lines[i + 1]`, so several
    entries have had paragraphs APPENDED to the heading line rather than
    inserted below it, and `Entry.text` can therefore run to thousands of
    characters of history. Taking all of it once made an entry's subject set
    include "added", "absent" and "accepted" -- words near any identifier --
    so the rule it fed passed on anything.
    """
    t = re.sub(r"\*\*|`", "", text or "").lstrip("*").strip()
    t = re.sub(r"^[A-Z]?\d{1,4}[\w.]*\.\s*", "", t)      # drop the leading code
    t = re.split(r"(?<=[a-z0-9])\.\s|\.\*\*", t)[0]
    toks = t.split()[:words]
    #: DO NOT END ON A DANGLING WORD. "...and whether this" reads worse than
    #: "...and whether", and he is dyslexic, so a descriptor that trails into
    #: nothing costs him a re-read. Trimmed from the END only, so the first
    #: words -- the identifying ones -- are never touched.
    _DANGLING = {"and", "or", "but", "the", "a", "an", "of", "to", "in", "on",
                 "for", "with", "that", "this", "which", "whether", "is",
                 "was", "are", "were", "be", "it", "its", "at", "by", "from",
                 "as", "if", "so", "than", "then", "when", "while"}
    while toks and toks[-1].lower().strip(",;:.-") in _DANGLING:
        toks.pop()
    return " ".join(toks).rstrip(" ,;:-")


def open_roster(path: Path = LIST, words: int = ROSTER_TITLE_WORDS) -> str:
    """Every OPEN entry as `CODE descriptor`, semicolon separated.

    ★ WHY THIS EXISTS, and it is his instruction twice over. 2026-11-10,
    verbatim: *"I can't always tell when you print identifiers like B102 or
    C0003 (for example), if these are the same issues you may have been
    discussing a few lines ago. I don't have access to your ticket store, or
    any of the other resources you have to store these issues. Nor do I have
    your ability to quickly look them up. I already asked you when you print
    these labels, to include a short descriptor, so I can know what you are
    talking about."*

    MEASURED BEFORE BUILDING, because a rule already existed and was not the
    missing piece. Note standard Rule 32 states exactly this and
    `scripts/note_vagueness_lint.py` already implements the predicate -- but
    Rule 32 is SCOPED TO DELIVERED DOCUMENTS, so it has never once been applied
    to chat, which is the surface he reads. Running that same predicate over
    every assistant text block in the session transcripts:
    **8288 of 10496 entry codes printed with no descriptor, 0.789634**,
    Wilson [0.781732, 0.797325], Clopper-Pearson [0.781710, 0.797398], both
    intervals cross-checked on 2 routes agreeing to 2.220e-16. Producer:
    `scripts/a_bare_entry_code_in_chat_2026-11-10.py`.

    SO THE FIX IS AVAILABILITY, NOT RESOLVE. The descriptor was absent because
    fetching it cost a tool call, and his own precedent on `no-word-numbers`
    settles what a restated rule is worth: *"The failure was never the absence
    of a rule or a checker; it was never running the checker."* This puts the
    descriptor in the turn's context, so printing one costs nothing.

    `summarise()` IS DELIBERATELY NOT TOUCHED. It has 3 callers and a guard
    asserting it accounts for every entry; lengthening its single line would
    put all of that at risk for no gain. This is a sibling, and the hook prints
    both.
    """
    opens = [e for e in parse_entries(path) if e.state == "OPEN"]

    #: WIDEST DESCRIPTOR THAT FITS, not a fixed width. `entry_descriptor` is
    #: reused at each width rather than a second truncation routine being
    #: written here: 2 definitions of "how a descriptor is shortened" would
    #: drift, and the dangling-word trim already lives in that function.
    #: ★ THE WIDTH FLOOR IS A FLOOR, NOT A STARTING POINT. Found by the free
    #: `fable` seat on 2026-11-26: `open_roster(words=2)` raised
    #: `UnboundLocalError: cannot access local variable 'rows'`, because
    #: `range(2, 2, -1)` is EMPTY, so the loop body never ran and `rows` was
    #: never bound before the drop branch read it. Latent rather than live --
    #: no caller passes `words` -- but a latent crash in a function the turn
    #: hook calls on EVERY turn is worth 1 line. Clamping rather than raising,
    #: because a caller asking for a narrower descriptor wants the narrowest
    #: available, not a traceback.
    widest = max(int(words), ROSTER_MIN_TITLE_WORDS)
    rows = [f"{e.ident} {entry_descriptor(e.text, ROSTER_MIN_TITLE_WORDS)}"
            for e in opens]
    for k in range(widest, ROSTER_MIN_TITLE_WORDS - 1, -1):
        rows = [f"{e.ident} {entry_descriptor(e.text, k)}" for e in opens]
        out = "; ".join(rows)
        if len(out) <= ROSTER_CHAR_BUDGET:
            return out

    #: THE BACKLOG HAS OUTGROWN THE BUDGET EVEN AT THE FLOOR. Dropping rows is
    #: the last resort and it is ANNOUNCED, because a roster that quietly omits
    #: entries would make a bare code look like a code with no entry -- the
    #: silent-truncation defect this project has recorded as
    #: `count_the_thing_not_the_container`.
    kept: list[str] = []
    used = 0
    for i, r in enumerate(rows):
        tail = f"; +{len(rows) - i} more in the task list"
        add = len(r) + (2 if kept else 0)
        if used + add + len(tail) > ROSTER_CHAR_BUDGET:
            break
        kept.append(r)
        used += add
    return "; ".join(kept) + f"; +{len(rows) - len(kept)} more in the task list"


def summarise(path: Path = LIST) -> str:
    entries = parse_entries(path)
    counts = {s: sum(1 for e in entries if e.state == s) for s in STATES}
    nxt = next((e for e in entries if e.state == "OPEN"), None)
    # EVERY state is printed, not a chosen 4. The first version listed 4 of the 5
    # and the line read "59 entries, 56 open, 1 done, 1 blocked, 0 deferred" --
    # which sums to 58. A summary that omits a category is a silent falsehood of
    # the same kind the truncated-list guard exists to catch.
    parts = ", ".join(f"{counts[s]} {s.lower()}" for s in STATES if counts[s])
    head = f"{len(entries)} entries: {parts}"
    assert sum(counts.values()) == len(entries), (
        f"state counts {counts} sum to {sum(counts.values())}, not {len(entries)}")
    if nxt:
        title = re.sub(r"\*\*|`", "", nxt.text)[:72]
        head += f" — next: {title}"
        # ★ N3, 2026-11-09. SAY WHOSE MOVE IT IS. The line named the next entry
        # and never said it could not be advanced without him, so a turn was
        # spent pushing at an entry nobody could move: `work_not_narrate`
        # named B21 on every turn of 2026-11-09 and B21 awaited his ruling.
        # The classifier already existed; nothing called it from here.
        owned = _whose_move(entries)
        if owned is not None:
            mine, his, nxt_kind = owned
            head += f" [{nxt_kind}]"
            if his:
                head += f" | {his} of {mine + his} open await YOU"
    code, problems = check(path)
    if problems:
        #: ★ B221, RULED 2026-12-11: THIS TAIL WAS UNBOUNDED. A marker problem
        #: carries an arbitrary-length message straight into every turn, and
        #: nothing capped it. Measured the same day: the per-turn injection was
        #: 6248 characters, of which the roster is 3739 and SELF-CAPS at
        #: ROSTER_CHAR_BUDGET -- so the roster was never the hazard. The hazard
        #: is the 2 pass-throughs nothing bounds, and this is 1 of them.
        #:
        #: THE RULING WAS *NOT* A TOTAL CEILING, and the reason is measured: at
        #: 6248 characters the only block large enough for a total cap to reach
        #: is `[goal]` at 1793, which the pulse hook's own comment records as
        #: the most important instruction in the project by his assessment and
        #: which must not be truncated. Capping the unbounded tails leaves it
        #: alone.
        #:
        #: THE CUT IS ANNOUNCED, never silent: a trimmed message that reads as
        #: complete is the defect class this file's own history records.
        _first = str(problems[0])
        if len(_first) > PROBLEM_TAIL_BUDGET:
            _first = (_first[:PROBLEM_TAIL_BUDGET]
                      + f" [+{len(str(problems[0])) - PROBLEM_TAIL_BUDGET} more chars]")
        head += f" | {len(problems)} MARKER PROBLEM(S): {_first}"
    return head


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--apply", action="store_true", help="insert missing markers")
    ap.add_argument("--check", action="store_true", help="report incoherence, exit 1 if any")
    ap.add_argument("--summary", action="store_true", help="one line, for the pulse hook")
    ap.add_argument("--derive-deferrals", action="store_true",
                    help="derive each DEFERRED marker from the register, which is "
                         "the single source for deferral (his ruling 2026-10-29); "
                         "combine with --apply to write them")
    ap.add_argument("--path", type=Path, default=LIST)
    #: ★ THE WRITER, added 2026-11-26. Without it `parent:` was readable,
    #: parseable, depth-walkable and WRITABLE BY NOTHING: measured 0 of 418 live
    #: entries carrying one, Wilson [0.000000, 0.009106], every depth 0, and so
    #: a limit that could never fire on any input the project can produce. That
    #: is the unwired addition `additive-standard` forbids -- the symmetric half,
    #: where the defect is an addition nothing reaches rather than a removal.
    #: `set_marker(..., parent=...)` already refused a self-parent and a dangling
    #: parent; it simply had no caller outside its own test.
    ap.add_argument("--set-parent", metavar="CHILD=PARENT", action="append",
                    default=[],
                    help="record that CHILD is work spawned by PARENT, so the "
                         "depth limit can see the chain. Repeatable. Refuses a "
                         "self-parent, an unknown parent and a cycle.")
    a = ap.parse_args()
    if a.set_parent:
        rc = 0
        for pair in a.set_parent:
            if "=" not in pair:
                print(f"--set-parent expects CHILD=PARENT, got {pair!r}",
                      file=sys.stderr)
                rc = 2
                continue
            child, _, par = pair.partition("=")
            child, par = child.strip(), par.strip()
            try:
                set_marker(child, parent=par, path=a.path)
            except Exception as exc:                           # noqa: BLE001
                print(f"refused {child} -> {par}: {exc}", file=sys.stderr)
                rc = 2
                continue
            print(f"{child} parent set to {par} (depth now "
                  f"{depth(child, a.path)})")
        #: ★ A WRITE ACTION RETURNS ITS OWN STATUS. Falling through to `--check`
        #: made a SUCCESSFUL parent write exit 1 whenever the list had any
        #: unrelated incoherence -- and on a detached copy it always does, since
        #: DEFERRED markers cannot be validated against the register from a
        #: temp directory. A caller then cannot tell a refused write from a
        #: coherent-but-unrelated complaint. `--derive-deferrals` already
        #: returns explicitly for exactly this reason; this follows it.
        return rc
    if a.derive_deferrals:
        n, changes = derive_deferred_markers(a.path, apply=a.apply)
        verb = "derived" if a.apply else "would derive"
        print(f"deferral markers {verb}: {n}")
        for line in changes:
            print(f"  {line}")
        return 0
    if a.apply:
        n = apply_markers(a.path)
        print(f"markers added: {n}")
    if a.summary:
        print(summarise(a.path))
    if a.check or not (a.apply or a.summary):
        code, problems = check(a.path)
        for p in problems:
            print(p, file=sys.stderr)
        if not problems:
            print(f"task list coherent: {len(parse_entries(a.path))} entries, 0 problems")
        return code
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
