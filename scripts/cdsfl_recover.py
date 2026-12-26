#!/usr/bin/env python3
"""CDSFL Recovery Script — prints structured project state for CC1 instances.

Usage: python3 scripts/cdsfl_recover.py [--full]

  --full    Include test count (runs pytest, adds ~10s)

Designed to be fast and read-only. Outputs structured state summary
that a new CC1 instance can parse to rebuild working context.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import datetime
import pathlib
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Callable, Optional

# Ensure scripts/ is importable
sys.path.insert(0, str(Path(__file__).resolve().parent))

#: The Desktop mirror of the operational tracker. HOISTED 2026-09-10 after
#: panel round 4 (fable, F2). It was `Path.home() / "Desktop" / ...` written
#: inline inside first_read_lines(), so every `tmp_path` fixture in the freshness
#: suite silently included the LIVE machine's Desktop file. No false-PASS path
#: was demonstrated -- the ordering fixture defeats a removed sort regardless --
#: but a mirror with a future mtime would flake the staleness assertions, and a
#: lookup by basename can bind to the mirror rather than the repo copy. A module
#: constant is monkeypatchable; an inline `Path.home()` call is not.
DESKTOP_MIRROR = Path.home() / "Desktop" / "CDSFL_Agent_Operational_Plan.md"

#: EVERY Desktop copy the founder actually reads, not just the tracker's.
#: ADDED 2026-09-10 14:45 BST. FIRST READ named 1 of the 3, so the restore was
#: structurally blind to the other 2 -- and on this morning's measurement the 2
#: it could not see were the STALE ones: the task list 29,044 bytes short and
#: 3.45 h behind, the outcomes log 5,016 bytes short and 3.40 h behind. That is
#: the same failure that on 2026-09-09 told the founder an answer-key sealing
#: awaited him after he had driven home and done it himself. Task V5 fixed the
#: ordering and closed 1 door of 3; this closes the other 2.
#: THE SET IS IMPORTED; ONLY THE WORDING IS LOCAL (2026-09-10, second repair).
#: This was the THIRD hand-written mirror table in the project, after the one in
#: `scripts/sync_desktop_mirrors.py` and the one in
#: `bench/tests/test_documentation_drift_guards_2026-08-25.py`. All 3 disagreed,
#: and all 3 shared the same structural flaw: they keyed on a bare filename and
#: so assumed the Desktop copy has the same name as the repository copy. 1 of the
#: 4 real mirrors does not -- `RUNWAY_to_BR2_2026-08-18.md` is mirrored as
#: `~/Desktop/CDSFL_RUNWAY.md`, which it declares at its own line 229. A table
#: that cannot express the case simply omitted it, so THIS SCRIPT COULD NOT SEE
#: THE RUNWAY MIRROR AT ALL and would have reported a stale one as ordinary --
#: the exact failure the comment below records itself fixing for 2 other files.
#:
#: The pairs now come from `sync_desktop_mirrors.MIRRORS`, the single declaration.
#: Only the human-readable label stays here, because a label is editorial. A
#: mirror added there without a label here still appears, with a plain one: an
#: unlabelled mirror is a wording defect, never an invisible file.
_LABELS = {
    "CDSFL_MASTER_TASK_LIST.md":
        "Desktop copy of the MASTER TASK LIST — the founder reads THIS one",
    "CDSFL_OUTCOMES_LOG.md":
        "Desktop copy of the OUTCOMES COMPANION — the founder reads THIS one",
    "CDSFL_Agent_Operational_Plan.md":
        "Desktop copy of the OPERATIONAL TRACKER",
    "CDSFL_RUNWAY.md":
        "Desktop copy of the RUNWAY to Bench Run 2",
}

import sync_desktop_mirrors as _mirrors  # noqa: E402

#: Desktop filename -> (repository-relative canonical path, label).
DESKTOP_MIRRORS = {
    desktop_name: (repo_rel,
                   _LABELS.get(desktop_name, f"Desktop copy of {repo_rel}"))
    for repo_rel, desktop_name in _mirrors.MIRRORS
}

from cdsfl_utils import (
    git_state,
    latest_experiment,
    newest_run,
    read_section,
    repo_root,
    test_count,
    timestamp_iso,
)

# ── Loud-failure convention ───────────────────────────────────────────────────
# Every section below distinguishes THREE different things, two of which used
# to render identically:
#   "   (...)"  = a real absence. The thing genuinely is not there.
#   "!! ..."    = a LOOKUP FAILED. The answer is UNKNOWN, not empty.
#   ">> ..."    = a LIVE thing was found (a running process). Not a failure —
#                 an alert, and kept distinct from "!!" so the failure marker
#                 keeps meaning exactly one thing.
# A recovering agent reads this output as fact, so a broken probe must never
# render as a confident "nothing to report".

# The pending-work block markers that scripts/cdsfl_sv.py actually writes into
# resources/RECOVERY.md. The previous probe searched for "NEXT STEPS:" /
# "ARCHITECTURAL GAPS", both of which were deleted from RECOVERY.md in April
# 2026 (commit f5e73ab) — so this section printed "(No pending work section
# found)" for 113 days while the block was 1,575 lines long.
PENDING_START = "<!-- SV:PENDING_START -->"
PENDING_END = "<!-- SV:PENDING_END -->"

# The cap on the marked pending-work region. It is stated in the output;
# nothing is truncated silently.
PENDING_MAX_LINES = 80

# scripts/cdsfl_sv.py REGENERATES the marked region and nothing else, so every
# hand-written state block lives ABOVE the start marker and this script never
# read a line of it. Measured 2026-08-05: the newest heading inside the markers
# was dated 2026-06-03 while the file's own line 104 carried a 2026-08-05
# correction and line 129 a "READ THIS FIRST" session state — 63 days and seven
# convergences that a recovering agent was never shown. The markers are NOT
# moved (sv owns that region; relocating the start marker above hand-written
# blocks would put them in sv's overwrite path, which is a founder decision).
# The fix is here, on the reader side: read the head too, label it, and let the
# dates speak.
RECOVERY_HEAD_MAX_LINES = 200

# ── Region provenance: dates that were PARSED, never recency that was assumed ─
# The cap note used to end "Newest block is written first, so the above is the
# most recent." True of the marked region, false about the document, and stated
# as fact either way. Everything below reports only what it actually read.
_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11,
    "december": 12,
}
_ISO_DATE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
_LONG_DATE = re.compile(
    r"\b(\d{1,2})\s+(" + "|".join(_MONTHS) + r")\s+(\d{4})\b", re.IGNORECASE
)


def _clip(text: str, limit: int = 96) -> str:
    """Collapse whitespace and truncate VISIBLY (RECOVERY.md has 300-char headings)."""
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _heading_date(text: str) -> Optional[date]:
    """Newest date parsed out of ONE heading line, or None if none parses.

    Two formats: 2026-08-05 and '5 August 2026'. A heading this does not
    recognise is COUNTED as undated and the count is printed, because
    "no heading carries a date" and "the parser missed them all" must not
    render identically — that is this script's whole failure class.
    """
    found: list[date] = []
    for y, m, d in _ISO_DATE.findall(text):
        try:
            found.append(date(int(y), int(m), int(d)))
        except ValueError:
            continue
    for day, name, y in _LONG_DATE.findall(text):
        try:
            found.append(date(int(y), _MONTHS[name.lower()], int(day)))
        except ValueError:
            continue
    return max(found) if found else None


def _scan_headings(
    lines: list[str], first_line_no: int
) -> list[tuple[int, str, Optional[date]]]:
    """(file line number, heading text, parsed date or None) for each '## ' heading."""
    return [
        (first_line_no + i, line.strip(), _heading_date(line))
        for i, line in enumerate(lines)
        if line.startswith("## ")
    ]


def _provenance_lines(
    path: Path,
    region_desc: str,
    first_line: int,
    last_line: int,
    headings: list[tuple[int, str, Optional[date]]],
) -> list[str]:
    """State the line range read, and the newest date actually parsed in it."""
    dated = [h for h in headings if h[2] is not None]
    out = [
        "",
        f"  [READ: {path}",
        f"   lines {first_line}-{last_line} — {region_desc}.",
        f"   {len(headings)} '##' heading(s) scanned; {len(dated)} carried a parseable date",
        "   (formats recognised: 2026-08-05, 5 August 2026).",
    ]
    if dated:
        line_no, text, when = max(dated, key=lambda h: h[2])
        out.append(f"   Newest date parsed in this region: {when.isoformat()}, line {line_no}:")
        out.append(f"     {_clip(text, 92)}")
    else:
        out.append("   No heading in this region carried a parseable date.")
    out.append("   This reports what was read. It asserts nothing about which region of")
    out.append("   the file is newest overall — compare the dates each region prints.]")
    return out


def _mtime_iso(path: Path) -> str:
    """Local-timezone ISO mtime, or a loud marker if it cannot be read."""
    try:
        return (
            datetime.fromtimestamp(path.stat().st_mtime)
            .astimezone()
            .isoformat(timespec="seconds")
        )
    except OSError as exc:
        return f"!! mtime unreadable ({exc})"

def _responses_dir() -> Path:
    """The founder's annotated-response folder. A module-level helper so a fixture can
    displace it, matching the DESKTOP_MIRROR pattern above."""
    return Path("/Users/georgejackson/Developer_Projects/Responses")


def _responses_label() -> str:
    """Describe the folder by MEASUREMENT, so the entry cannot go stale the way a hand-written
    description does. Counts come from the project's own format-aware reader."""
    d = _responses_dir()
    if not d.is_dir():
        return "THE FOUNDER'S ANNOTATED RESPONSES — folder not present on this machine"
    try:
        import subprocess as _sp
        import json as _json
        out = _sp.run([sys.executable,
                       str(Path(__file__).resolve().parent / "read_founder_responses_2026-10-11.py"),
                       "--json"], capture_output=True, text=True, timeout=180)
        cov = _json.loads(out.stdout).get("coverage", {}) if out.returncode == 0 else {}
    except Exception:
        cov = {}
    n_ann = cov.get("annotations_total")
    n_files = cov.get("annotated_files")
    blind = cov.get("annotations_in_blind_files")
    if n_ann is None:
        return ("THE FOUNDER'S ANNOTATED RESPONSES — his '#' verdicts. READ WITH "
                "scripts/read_founder_responses_2026-10-11.py, NEVER with grep")
    # ★ THE EXCLUSION IS NAMED IN THE BANNER, 2026-11-04. Until today these 2
    # figures were counted over every READABLE file rather than over his own,
    # so this line told every session he had written 1,953 verdicts when he had
    # written 839 — 1,114 of the difference coming from an 11 MiB PNG wearing a
    # `.md` extension and a `.zip`. The counts are now his; the residue is said
    # out loud, because a figure whose denominator is invisible cannot be
    # checked by the person reading it.
    extra = cov.get("annotations_excluded_as_not_his") or 0
    residue = (f" A further {extra} markers sit in readable files that are NOT his "
               f"writing and are excluded here." if extra else "")
    return (f"THE FOUNDER'S ANNOTATED RESPONSES — {n_ann} '#' verdicts across {n_files} files, "
            f"{blind} of them in files grep treats as BINARY. The only record here he wrote "
            f"himself.{residue} READ WITH scripts/read_founder_responses_2026-10-11.py, "
            f"NEVER with grep")



def first_read_lines(root: Path) -> list[str]:
    """The FIRST READ section: the operational tracker and the live work queue.

    Named FIRST READ after compaction by ~/.claude/CLAUDE.md
    (operational-tracker-compaction-order) and by RECOVERY.md's own Minimum
    Recovery section. It carries the resume pointer, which nothing this script
    computes can supply.
    """
    # Founder ruling, 2026-08-05: the REPO copy is CANONICAL and the Desktop
    # copy is the mirror. The direction was inverted because the tracker
    # carries the recovery path, and an unversioned file on one machine's
    # Desktop is a single point of failure. This block named the Desktop copy
    # canonical until 2026-08-06 — the label is corrected here rather than
    # left to disagree with .claude/CLAUDE.md, RECOVERY.md, ~/.claude/CLAUDE.md
    # and cdsfl_sv.py, all of which already carry the ruling.
    targets = [
        (
            root / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md",
            "MASTER TASK LIST — the canonical standing work list, marker-checked",
        ),
        (
            root / "experimental_notes" / "CDSFL_OUTCOMES_LOG.md",
            "OUTCOMES COMPANION — what was done, what it cost, what can be undone",
        ),
        (
            root / "experimental_notes" / "CDSFL_Agent_Operational_Plan.md",
            "OPERATIONAL TRACKER (canonical) — resume pointer + per-experiment matrix",
        ),
    ]
    # Each Desktop copy is offered with a note saying whether it MATCHES its
    # canonical original. A mirror that silently diverged is worse than no
    # mirror, because it is read with the authority of the thing it copies.
    # THE DIRECTORY COMES FROM `DESKTOP_MIRROR`, NOT FROM `Path.home()`.
    #
    # REGRESSION I INTRODUCED AND A TEST CAUGHT, 2026-09-10. Deriving the mirror
    # SET from `sync_desktop_mirrors.MIRRORS` was right; computing each path with
    # an inline `Path.home() / "Desktop"` was not. `DESKTOP_MIRROR` exists
    # precisely so a fixture can displace it -- the comment above it says so, and
    # `test_the_desktop_mirror_is_a_module_constant` failed the moment the inline
    # call came back, with the live machine's Desktop leaking into a tmp_path run.
    #
    # Taking `.parent` keeps ONE substitution point for the whole set: patch
    # `DESKTOP_MIRROR` and every mirror moves with it.
    _desk = DESKTOP_MIRROR.parent
    _TRACKER = "CDSFL_Agent_Operational_Plan.md"
    for name, (repo_rel, label) in DESKTOP_MIRRORS.items():
        # The tracker keeps using `DESKTOP_MIRROR` ITSELF, not a path rebuilt
        # from its parent. That constant IS the tracker's mirror -- a fixture
        # substitutes it by full path and then asserts that exact path is
        # offered, which rebuilding from `.parent` + name silently defeats.
        mirror = DESKTOP_MIRROR if name == _TRACKER else _desk / name
        canonical = root / repo_rel
        note = label
        if mirror.is_file() and canonical.is_file():
            if mirror.read_bytes() != canonical.read_bytes():
                short = canonical.stat().st_size - mirror.stat().st_size
                note = (f"{label} — *** DIVERGED from the repository copy by "
                        f"{short:,} bytes. The repository copy above is the one "
                        f"to trust. ***")
            else:
                note = f"{label} (byte-identical to the repository copy)"
        targets.append((mirror, note))
    targets += [
        (
            root / "experimental_notes" / "OUTSTANDING_QUEUE_to_BR2.md",
            "work queue to Bench Run 2",
        ),
        (
            # THE FOUNDER'S OWN VERDICTS, ADDED ON HIS INSTRUCTION 2026-10-11:
            # *"This is the folder I use to keep all my tts responses in ... You should
            # probably mark it as one of your available resources for this inventory."*
            #
            # IT IS THE ONLY RECORD IN THIS PROJECT THAT CC1 DID NOT WRITE, which is
            # exactly why it belongs here. On 2026-10-11 an inventory of "what was agreed"
            # was built from 5 sources that were ALL CC1's own writing -- 2 git-log passes,
            # WORK_IN_FLIGHT, RECOVERY and the tracker -- so it could not detect an
            # instruction the founder gave that CC1 never recorded. 29 of his 200 annotations
            # in that window have no verbal trace in those 5 sources at all.
            #
            # AND A NAIVE READER IS BLIND TO A THIRD OF IT: 221 of 691 annotations, 0.3198,
            # sit in files that `grep` treats as binary because Word writes plain text with
            # CR-only line endings and high bytes. Read it with the reader, never with grep:
            #   python3 scripts/read_founder_responses_2026-10-11.py --since <date>
            _responses_dir(),
            _responses_label(),
        ),
    ]
    # NEWEST FIRST, AND SAY HOW STALE THE REST ARE.
    #
    # WHY, and it cost the founder a drive home. On 2026-09-09 at 23:00 this
    # section named the operational tracker FIRST and an assistant read a line
    # there saying the answer-key sealing still awaited him. He had driven back
    # from his hotel and done it himself 2 days earlier, at the assistant's own
    # request. The CORRECT record was in CDSFL_MASTER_TASK_LIST.md, written 8
    # hours before the restore -- and that file was not in this section at all.
    #
    # So the restore read the OLDER document first and treated it as
    # authoritative, and the freshest one was not offered. Two changes: the task
    # list and its outcomes companion are now first-class FIRST READ entries,
    # and everything is ordered by modification time with the age gap stated, so
    # a reader who meets a disagreement knows which document to believe.
    #
    # OUTSTANDING_QUEUE_to_BR2.md is the standing example rather than a
    # hypothetical: it was described here as the "live work queue" while being
    # 14 days old, with every one of the founder's messages since arriving after
    # it was last written. A document written before he spoke cannot record what
    # he said.
    existing = [(p, d) for p, d in targets if p.exists()]
    missing = [(p, d) for p, d in targets if not p.exists()]
    existing.sort(key=lambda t: t[0].stat().st_mtime, reverse=True)

    lines = [
        "  Read these BEFORE anything below. This script reports measured state;",
        "  the tracker names the exact resume point, which no section here does.",
        "",
        "  ORDERED NEWEST FIRST. Where 2 of these disagree, the fresher one wins",
        "  unless it says otherwise. A stale document is not a second opinion.",
        "",
    ]
    newest = existing[0][0].stat().st_mtime if existing else None
    for path, desc in existing:
        age_h = (newest - path.stat().st_mtime) / 3600.0 if newest else 0.0
        lines.append(f"     {path}")
        lines.append(f"        {desc}")
        stale = ""
        if age_h >= 24:
            stale = f"   <-- {age_h / 24:.1f} DAYS older than the newest above"
        elif age_h >= 1:
            stale = f"   <-- {age_h:.1f} h older than the newest above"
        lines.append(f"        last modified {_mtime_iso(path)}{stale}")
    for path, desc in missing:
        lines.append(f"  !! MISSING: {path}")
        lines.append(f"        {desc} — this file is REQUIRED reading and is absent")
    return lines


def recovery_head_lines(
    recovery_path: Path, max_lines: int = RECOVERY_HEAD_MAX_LINES
) -> list[str]:
    """Everything in RECOVERY.md ABOVE the sv pending-work start marker.

    This region is hand-written and is where the current state blocks live;
    sv regenerates only the marked region below it. Nothing here moves a
    marker or writes to the file — it is a read the script was not doing.
    """
    if not recovery_path.exists():
        return [
            f"  !! LOOKUP FAILED: {recovery_path} does not exist.",
            "     The current-state blocks are UNKNOWN, not absent.",
        ]
    try:
        text = recovery_path.read_text(encoding="utf-8")
    except OSError as exc:
        return [
            f"  !! LOOKUP FAILED: cannot read {recovery_path} ({exc}).",
            "     The current-state blocks are UNKNOWN, not absent.",
        ]

    start = text.find(PENDING_START)
    if start == -1:
        return [
            f"  !! LOOKUP FAILED: marker {PENDING_START} not found in "
            f"{recovery_path},",
            "     so the region above it cannot be delimited. The current-state",
            "     blocks are UNKNOWN, not absent — read the file directly.",
        ]

    marker_line = text.count("\n", 0, start) + 1
    head = text[:start].splitlines()
    while head and not head[-1].strip():
        head.pop()
    if not head:
        return [
            f"     (nothing above {PENDING_START} — the file opens with the marked",
            "      block. This is a real absence, not a failed lookup.)",
        ]

    headings = _scan_headings(head, 1)
    out = [f"  {line}" for line in head[:max_lines]]
    if len(head) > max_lines:
        withheld = len(head) - max_lines
        out.extend([
            "",
            f"  [CAP: showing the first {max_lines} of {len(head)} lines above the",
            f"   start marker (line {marker_line}); {withheld} lines withheld.",
            "   Every withheld '##' heading, so no block is dropped in silence:",
        ])
        for line_no, htext, when in headings:
            if line_no > max_lines:
                stamp = when.isoformat() if when else "no date  "
                out.append(f"     line {line_no:>5}  {stamp}  {_clip(htext, 78)}")
        out.append(f"   Full text: {recovery_path}]")

    out.extend(_provenance_lines(
        recovery_path,
        f"everything above {PENDING_START} (line {marker_line})",
        1,
        len(head),
        headings,
    ))
    return out


_STATE_INSTANT = re.compile(
    r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?:(?:T|\s+)(\d{2}):(\d{2}))?")


def _state_heading_instant(text: str):
    """(date, hour, minute) of a SESSION STATE heading, or None.

    ★ ADDED 2026-12-07 (fable seat), for 2 formats `resources/RECOVERY.md`
    ACTUALLY USES and `_heading_date` could not order. (1) 5 of its 91
    SESSION STATE headings are `2026-09-21T21:30:28+01:00`: `_ISO_DATE` ends
    in a word boundary, there is none between `21` and `T`, so they parsed as
    undated and a newest block written that way would never be chosen.
    (2) 2 blocks share 2026-11-24, at 01:14 and 06:21: a date alone ties them
    and `max` then returns whichever comes FIRST in the file -- the convention
    this function's docstring says it does not rely on. A heading with no time
    sorts before any timed heading of the same date.
    """
    found = []
    for y, m, d, hh, mm in _STATE_INSTANT.findall(text):
        try:
            found.append((date(int(y), int(m), int(d)),
                          int(hh) if hh else -1, int(mm) if mm else -1))
        except ValueError:
            continue
    if not found:
        only_date = _heading_date(text)
        return None if only_date is None else (only_date, -1, -1)
    return max(found)


def newest_session_state_lines(recovery_path: Path, max_lines: int = 60) -> list[str]:
    """The NEWEST `## SESSION STATE` block of RECOVERY.md, with its line number.

    ★ WHY THIS EXISTS, AND IT IS WHY `rs` RETURNED STALE STATE ON 2026-12-07.
    The restore read only the `SV:PENDING` region, whose newest parseable
    heading date was **2026-06-03**, and printed session-state blocks from
    2026-10-16 and earlier. The newest block sits at line 30 of the same file
    and is marked READ THIS FIRST -- it was never reached. `pending_work_lines`
    was honest about its own scope, saying in as many words that it "asserts
    nothing about which region of the file is newest overall", so this is a
    SCOPE defect and not a false claim. The founder's memory index names that
    newest block as where live figures live, so a restore that cannot reach it
    returns a summary of the project rather than the project -- the exact cost
    the restore exists to avoid.

    ★ IT IS ADDITIVE: the `SV:PENDING` region is still printed, unchanged. This
    section is placed BEFORE it, because the block it finds says READ THIS
    FIRST.

    ★ THE NEWEST BLOCK IS CHOSEN BY ITS OWN PARSED DATE, not by file order. The
    blocks happen to run newest-first today, and relying on that would be
    reading a convention as a guarantee.
    """
    try:
        text = recovery_path.read_text(encoding="utf-8", errors="replace")
    except Exception as exc:                                       # noqa: BLE001
        return [f"     (RECOVERY.md could not be read: {type(exc).__name__}; "
                f"session state is UNKNOWN, not absent)"]
    lines = text.splitlines()
    heads = [(i, ln) for i, ln in enumerate(lines)
             if ln.startswith("## SESSION STATE")]
    if not heads:
        return ["     (no '## SESSION STATE' heading found — session state is "
                "UNKNOWN, not absent)"]
    dated = [(i, ln, _state_heading_instant(ln)) for i, ln in heads]
    usable = [h for h in dated if h[2] is not None]
    if not usable:
        return [f"     ({len(heads)} SESSION STATE heading(s) found, none "
                f"carrying a parseable date — cannot say which is newest)"]
    idx, head, _instant = max(usable, key=lambda h: h[2])
    when = _instant[0]
    #: the block runs to the next '## ' heading, or to end of file
    end = next((j for j in range(idx + 1, len(lines))
                if lines[j].startswith("## ")), len(lines))
    body = lines[idx:end]
    out = [f"  {ln}" for ln in body[:max_lines]]
    if len(body) > max_lines:
        out.extend([
            "",
            f"  [CAP: showing the first {max_lines} of {len(body)} lines of this",
            f"   block; {len(body) - max_lines} withheld. Full text: "
            f"{recovery_path}]",
        ])
    out.extend([
        "",
        f"  [READ: {recovery_path}",
        f"   lines {idx + 1}-{end} — the NEWEST '## SESSION STATE' block of "
        f"{len(heads)}, chosen by its own parsed date {when.isoformat()}.",
        f"   {len(usable)} of {len(heads)} heading(s) carried a parseable date.",
        "   This is the block the memory index names as where live figures live.",
        "   It is a DIFFERENT region from the SV:PENDING block below, which",
        "   scripts/cdsfl_sv.py regenerates; compare their dates.]",
    ])
    return out


def pending_work_lines(
    recovery_path: Path, max_lines: int = PENDING_MAX_LINES
) -> list[str]:
    """The PENDING WORK section, read between the markers the writer emits.

    Returns formatted lines. A failed lookup is prefixed '!!' and says the
    answer is UNKNOWN; a genuinely empty block says so in different words.
    This region is only PART of RECOVERY.md — see recovery_head_lines().
    """
    if not recovery_path.exists():
        return [
            f"  !! LOOKUP FAILED: {recovery_path} does not exist.",
            "     Pending work is UNKNOWN, not absent.",
        ]
    try:
        text = recovery_path.read_text(encoding="utf-8")
    except OSError as exc:
        return [
            f"  !! LOOKUP FAILED: cannot read {recovery_path} ({exc}).",
            "     Pending work is UNKNOWN, not absent.",
        ]

    start = text.find(PENDING_START)
    end = text.find(PENDING_END)
    if start == -1 or end == -1 or end < start:
        return [
            f"  !! LOOKUP FAILED: markers {PENDING_START} / {PENDING_END} "
            f"not found in {recovery_path}.",
            "     Those markers are written by scripts/cdsfl_sv.py. Pending work is",
            "     UNKNOWN, not absent — read the file directly.",
        ]

    raw = text[start + len(PENDING_START):end]
    body = raw.strip()
    if not body:
        return [
            "     (markers present, block empty — no pending work was recorded",
            "      at the last save. This is a real absence, not a failed lookup.)",
        ]

    # File line number of the first body line, measured, not assumed: the
    # marker line plus whatever whitespace .strip() removed from the front.
    lead = len(raw) - len(raw.lstrip())
    body_first = text.count("\n", 0, start + len(PENDING_START) + lead) + 1

    lines = body.splitlines()
    out = [f"  {line}" for line in lines[:max_lines]]
    if len(lines) > max_lines:
        withheld = len(lines) - max_lines
        out.extend([
            "",
            f"  [CAP: showing the first {max_lines} of {len(lines)} lines between the",
            f"   markers; {withheld} lines withheld. Full text: {recovery_path}]",
        ])

    out.extend(_provenance_lines(
        recovery_path,
        f"between {PENDING_START} (line {text.count(chr(10), 0, start) + 1})\n"
        f"   and {PENDING_END} (line {text.count(chr(10), 0, end) + 1}), the region "
        "scripts/cdsfl_sv.py regenerates",
        body_first,
        body_first + len(lines) - 1,
        _scan_headings(lines, body_first),
    ))
    return out


def experiment_absence_lines(logs_dir: Path) -> list[str]:
    """Explain WHY latest_experiment() returned nothing.

    "(No experiment logs found)" was printed while 109 exp<N>_* directories
    existed — a parser failure rendered as a statement about the project.
    """
    if not logs_dir.exists():
        return [
            f"     (no {logs_dir} directory — no experiment has run in this checkout)",
        ]
    try:
        exp_dirs = [
            d for d in logs_dir.iterdir()
            if d.is_dir() and re.match(r"exp\d+", d.name)
        ]
    except OSError as exc:
        return [
            f"  !! LOOKUP FAILED: cannot list {logs_dir} ({exc}).",
            "     The latest experiment is UNKNOWN, not absent.",
        ]
    if not exp_dirs:
        return [
            f"     (no exp<N>_* directories under {logs_dir} — no experiment logs)",
        ]
    return [
        f"  !! LOOKUP FAILED: {len(exp_dirs)} exp<N>_* directories exist under",
        f"     {logs_dir}, but latest_experiment() (scripts/cdsfl_utils.py) parsed",
        "     none of them. The latest experiment is UNKNOWN, not absent —",
        "     inspect the newest directory by hand.",
    ]


def _last_number(seq: Any) -> Optional[float]:
    """Last element of a numeric series, or None if that is not what it is."""
    if not isinstance(seq, list) or not seq:
        return None
    value = seq[-1]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def gamma_lines(exp: dict[str, Any]) -> list[str]:
    """BOTH gammas, each named by the report key it came from.

    The script printed a bare "Gamma: 0.7738" — gamma_history[-1], the
    ALL-FINDINGS series. The two-sided gate reads gamma_critical_history,
    0.8293 on the same run. Project memory already records this confusion once
    ("0.240 = all-findings gamma, NOT the gate input"), so an unlabelled single
    number invites a third repeat. Gamma is an ACTIVE convergence condition
    (founder directive 2026-06-10, .claude/CLAUDE.md) — the labels must not
    imply either value is mere telemetry.
    """
    gate_note = [
        "     The two-sided gamma-alt gate reads the CRITICAL series, not the",
        "     all-findings one. It converges only when BOTH hold: gamma_critical >=",
        "     gamma_alt_threshold (default 0.30) AND K consecutive zero-new-critical",
        "     rounds (default 3). Gamma is an ACTIVE convergence condition — see",
        "     _check_gamma_alt_convergence in bench/reference_runner_v3.py.",
        "     It is not the only way a run can close: STATE_CONVERGED and",
        "     critical-quiescence are separate rules, and across all completed runs",
        "     they closed more of them than the gamma-alt gate did (measured",
        "     2026-08-04). Read 'Closed by' above to see which rule fired on THIS",
        "     run — do not infer it from the gamma values.",
    ]

    log_dir = Path(str(exp.get("log_dir", "")))
    report: Optional[Path] = None
    try:
        reports = sorted(log_dir.glob("exp*_report.json"))
        report = reports[0] if reports else None
    except OSError:
        report = None

    if report is None:
        carried = exp.get("gamma")
        return [
            f"  !! LOOKUP FAILED: no exp*_report.json under {log_dir or '(no log dir)'},",
            "     so gamma_critical — the convergence gate's input — is UNKNOWN, not zero.",
            f"     cdsfl_utils.latest_experiment() carried one value, {carried}, whose",
            "     series is NOT identified here. Do not read it as the gate input.",
        ] + gate_note

    try:
        data = json.loads(report.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [
            f"  !! LOOKUP FAILED: cannot parse {report} ({exc}).",
            "     Both gammas are UNKNOWN, not zero.",
        ] + gate_note

    g_all = _last_number(data.get("gamma_history"))
    g_crit = _last_number(data.get("gamma_critical_history"))
    out: list[str] = []

    if g_all is None:
        out.append("  !! Gamma (all findings): gamma_history absent or non-numeric")
        out.append(f"     in {report.name} — UNKNOWN, not zero.")
    else:
        out.append(f"  Gamma, all findings   (gamma_history[-1]):          {g_all:.4f}")

    if g_crit is None:
        out.append("  !! Gamma (critical, THE GATE INPUT): gamma_critical_history absent or")
        out.append(f"     non-numeric in {report.name} — the gate's input is UNKNOWN, not zero.")
    else:
        out.append(
            f"  Gamma, critical only  (gamma_critical_history[-1]): {g_crit:.4f}"
            "   <-- THE GATE INPUT"
        )
    return out + gate_note


def target_lines(exp: dict[str, Any], root: Path) -> list[str]:
    """The reviewed artefact, existence-checked like the KEY FILES list.

    The script printed the report's target_file verbatim. On the current
    latest experiment that path no longer resolves — the directory holds a
    different file now — and an unchecked path printed as fact is the same
    defect as a KEY FILES entry printed without its '!! MISSING' marker.
    """
    raw = str(exp.get("target") or "").strip()
    if not raw:
        return [
            "  !! Target: the report carries no target_file. The reviewed artefact",
            "     is UNKNOWN, not absent.",
        ]
    resolved = Path(raw).expanduser()
    if not resolved.is_absolute():
        resolved = root / resolved
    if resolved.exists():
        return [f"  Target: {raw}"]
    shown = f"  !! MISSING: Target: {raw}"
    out = [shown]
    if str(resolved) != raw:
        out.append(f"     (checked: {resolved})")
    out.append("     That path does not resolve on disk now. The artefact the run")
    out.append("     reviewed is not there today — do not assume the file named in")
    out.append("     the report is the file you would read.")
    return out


# ── What is running RIGHT NOW ────────────────────────────────────────────────
# Standing detached-launch rule (founder directive 2026-07-29): runners launch
# via bench/detached_launch.sh, which writes a pidfile beside its log. Nothing
# in the documented recovery path checked for one, so a recovering agent could
# not answer "is an experiment running" from any step — and could launch a
# duplicate against a live checkpoint.
RUNNER_PATTERN = re.compile(r"reference_runner_v3|detached_launch|launch_exp")
PIDFILE_GLOBS = ("exp*.pid", "exp*_launch_*.pid")


def _read_ps() -> str:
    """Raw `ps` table. Raises on any failure — a failed scan is not an empty one."""
    proc = subprocess.run(
        ["ps", "-Ao", "pid=,etime=,args="],
        capture_output=True, text=True, timeout=20,
    )
    if proc.returncode != 0:
        raise OSError(f"ps exited {proc.returncode}: {proc.stderr.strip()[:120]}")
    return proc.stdout


def _parse_ps(raw: str) -> dict[int, tuple[str, str]]:
    """pid -> (elapsed, argv). Empty result means the parse failed, and the
    caller treats it as a failure — `ps` always lists at least itself."""
    table: dict[int, tuple[str, str]] = {}
    for line in raw.splitlines():
        parts = line.split(maxsplit=2)
        if len(parts) != 3 or not parts[0].isdigit():
            continue
        table[int(parts[0])] = (parts[1], parts[2])
    return table


def running_experiment_lines(
    pid_dir: Optional[Path] = None,
    ps_reader: Callable[[], str] = _read_ps,
) -> list[str]:
    """Three states, never conflated: running / nothing running / check failed."""
    pid_dir = Path("/tmp") if pid_dir is None else pid_dir
    failures: list[str] = []
    notes: list[str] = []
    running: list[str] = []

    # 1. Live process scan.
    table: Optional[dict[int, tuple[str, str]]] = None
    try:
        raw = ps_reader()
    except Exception as exc:  # subprocess, OS, timeout — all mean UNKNOWN
        failures.append(f"process scan FAILED ({type(exc).__name__}: {exc})")
    else:
        parsed = _parse_ps(raw)
        if not parsed:
            failures.append(
                "process scan returned no parseable rows — `ps` lists at least "
                "itself, so this is a parse failure, not an empty machine"
            )
        else:
            table = parsed

    matched: dict[int, tuple[str, str]] = {}
    if table is not None:
        me = os.getpid()
        matched = {
            pid: v for pid, v in table.items()
            if pid != me and RUNNER_PATTERN.search(v[1])
        }
        notes.append(
            f"{len(table)} process(es) scanned against "
            f"/{RUNNER_PATTERN.pattern}/"
        )
        for pid, (elapsed, argv) in sorted(matched.items()):
            running.append(f"  >> RUNNING: PID {pid}, elapsed {elapsed}")
            running.append(f"     {_clip(argv, 100)}")

    # 2. Pidfiles.
    if not pid_dir.is_dir():
        failures.append(f"{pid_dir} is not a directory — pidfile scan could not run")
    else:
        try:
            pidfiles = sorted({p for g in PIDFILE_GLOBS for p in pid_dir.glob(g)})
        except OSError as exc:
            pidfiles = []
            failures.append(f"cannot list {pid_dir} ({exc}) — pidfile scan incomplete")
        else:
            stale = 0
            for pf in pidfiles:
                try:
                    pid = int(pf.read_text(encoding="utf-8").strip())
                except (OSError, ValueError) as exc:
                    failures.append(
                        f"{pf} holds no readable PID ({exc}) — whether that run is "
                        f"alive is UNKNOWN"
                    )
                    continue
                if table is not None:
                    alive = pid in table
                else:
                    try:
                        os.kill(pid, 0)
                        alive = True
                    except ProcessLookupError:
                        alive = False
                    except PermissionError:
                        alive = True          # exists, owned by another user
                    except OSError as exc:
                        failures.append(
                            f"{pf}: cannot test PID {pid} ({exc}) — UNKNOWN"
                        )
                        continue
                if not alive:
                    stale += 1
                    notes.append(f"stale pidfile {pf} (PID {pid} is not running)")
                elif pid in matched:
                    running.append(f"     pidfile {pf} names this PID {pid}")
                else:
                    elapsed = table[pid][0] if table is not None and pid in table else "unknown"
                    argv = table[pid][1] if table is not None and pid in table else ""
                    running.append(
                        f"  >> RUNNING (from pidfile {pf}): PID {pid}, elapsed {elapsed}"
                    )
                    if argv:
                        running.append(f"     {_clip(argv, 100)}")
            notes.append(
                f"{len(pidfiles)} pidfile(s) under {pid_dir} matching "
                f"{', '.join(PIDFILE_GLOBS)} ({stale} stale)"
            )

    out: list[str] = []
    if running:
        out.extend(running)
        # What was checked is a COMMAND-LINE MATCH, and that is all this may
        # claim: a shell tailing an experiment log or an editor with
        # detached_launch.sh open matches too. The bias is deliberate — a
        # false positive costs one glance at the argv printed above, a false
        # negative costs a duplicate launch against a live checkpoint — but
        # the wording must say which of the two this is.
        out.append("     Each line above MATCHES the runner pattern; the full command")
        out.append("     line is printed so a monitoring shell or editor can be told")
        out.append("     apart from a runner. Read it first, then:")
        out.append("     Do NOT launch another runner against the same checkpoint.")
    if failures:
        out.append("  !! CHECK INCOMPLETE — whether an experiment is running is UNKNOWN.")
        for f in failures:
            out.append(f"     {f}")
        out.append("     Check by hand:")
        out.append(f"       ps -Ao pid,etime,args | grep -E '{RUNNER_PATTERN.pattern}'")
        out.append(f"       ls {'  '.join(str(pid_dir / g) for g in PIDFILE_GLOBS)}")
    elif not running:
        out.append("     (nothing running — no matching process and no live pidfile.")
        out.append("      This is a completed check, not a failed one.)")
    for n in notes:
        out.append(f"     scanned: {n}" if not n.startswith("stale") else f"     {n}")
    return out


def _record_recovery_ran() -> None:
    """Record that a full restore actually happened.

    THE COMPACTION ALARM ASKS "HAS THE RESTORE BEEN RUN?", SO THE RESTORE SHOULD
    ANSWER IT. Until 2026-09-08 the alarm cleared on a TEXT PATTERN -- any "rs"
    token in the prompt -- which made it both too loose and too tight in turn.
    Too loose: the founder wrote "so I can run `rs` as needed" while ASKING why
    the alarm had never reached him, and that sentence silenced it. Too tight,
    after the repair: "a, d (Do the rs first.)" was rejected for containing a
    7-character token, so a genuine invocation went unrecorded.

    Both failures come from inferring an event from prose. This records the event
    itself, so the alarm reflects whether context was restored rather than
    whether two letters were typed.
    """
    try:
        d = pathlib.Path.home() / ".claude" / ".compaction_watch"
        d.mkdir(parents=True, exist_ok=True)
        # `datetime` here is the CLASS -- line 22 is `from datetime import date,
        # datetime, timezone` -- so `datetime.datetime.now()` is wrong. A first
        # version wrote exactly that; a second "fixed" it to `timezone.utc`
        # without importing `timezone`. Both raised, and a blanket
        # `except Exception: pass` reported success either way.
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        (d / "last_recovery").write_text(stamp, encoding="utf-8")
        # ★ AND AN APPEND-ONLY HISTORY, added 2026-10-24 on his ruling. He asked
        # "Has that ever happened? Does it work as it should?" and `last_recovery`
        # could not answer him: it is ONE overwritten value, so it records WHEN
        # LAST and never HOW OFTEN. On 2026-10-23 the honest answer was "it ran on
        # the 19th, and I cannot tell you it has run every time" -- a gap in the
        # record, not in the mechanism. The log makes the question answerable.
        #
        # APPEND-ONLY AND NEVER ROTATED HERE. One line is about 30 bytes, so a
        # restore every hour for a year is under 0.3 MB; pruning it would recreate
        # the defect it exists to fix, and his standing rule is point, never prune.
        with (d / "recovery_log").open("a", encoding="utf-8") as fh:
            fh.write(f"{stamp}\t{pathlib.Path.cwd()}\n")
    except OSError as exc:
        # An unwritable HOME is environmental and must not break a recovery run,
        # but it must not read as success either. Programming errors are NOT
        # caught here: they are the ones that hid twice already.
        print(f"  !! could not record the restore marker: {exc}", file=sys.stderr)

def main() -> None:
    parser = argparse.ArgumentParser(description="CDSFL Recovery — rebuild working context")
    parser.add_argument("--full", action="store_true", help="Include live test count")
    parser.add_argument(
        "--record-restore", action="store_true",
        help=("Record that a REAL context restore happened, clearing the "
              "compaction alarm. Implies --full. Omit it when testing or "
              "inspecting: --full alone deliberately records nothing."),
    )
    args = parser.parse_args()
    if args.record_restore:
        args.full = True          # recording a restore means a full one happened

    root = repo_root()
    print(f"CDSFL Recovery — {timestamp_iso()}")
    print(f"Repository: {root}")
    print("=" * 70)

    # --- FIRST READ ---
    print("\n## FIRST READ\n")
    for line in first_read_lines(root):
        print(line)

    # --- WHAT IS RUNNING (live — printed early because a duplicate launch
    #     against a live checkpoint is the expensive mistake here) ---
    print("\n## RUNNING NOW (live process + pidfile check)\n")
    for line in running_experiment_lines():
        print(line)

    # --- GIT STATE (live — printed BEFORE the saved snapshot below, which is
    #     one commit behind by construction and contradicts it) ---
    print("\n## GIT STATE (live, measured now — authoritative)\n")
    gs = git_state()
    # A git that is not answering returns empty strings, and an empty
    # `git status --porcelain` reads as "clean" — a failure rendered as a
    # confident success. The commit hash is the reliable liveness signal; an
    # empty branch alone is a detached HEAD, which is not a failure.
    git_ok = gs["last_hash"] not in ("", "unknown")
    if not git_ok:
        print("  !! LOOKUP FAILED: git returned no commit.")
        print("     The values below are NOT trustworthy. Check `git status` by hand.")
    print(f"  Branch: {gs['branch'] or '(none — detached HEAD or git failed)'}")
    print(f"  Last commit: {gs['last_hash']} {gs['last_message']}")
    print(f"  Committed: {gs['last_date']}")
    print(f"  Remote: {gs['remote_sync']}")
    # `status_known` is the DIRECT signal, added 2026-10-07, and it replaces the
    # `git_ok` PROXY for this one line. The proxy reads `last_hash`, so it misses
    # the case where `git log` answers and only `git status` fails: `git_ok` is
    # then True, and before `git_state` read the status return code this branch
    # printed "Working tree: clean" for a tree it had not managed to inspect.
    # Measured 2026-10-07 by failing only `git status` against the live function.
    # The proxy is KEPT for the other lines, where a missing commit is what it
    # genuinely detects.
    status_known = gs.get("status_known", git_ok)
    if status_known:
        print(f"  Working tree: {'clean' if gs['clean'] else 'DIRTY'}")
    else:
        print("  Working tree: UNKNOWN — 'clean' here would be a guess, because a")
        print("                git that answers nothing looks exactly like a clean tree.")
    if not gs["clean"]:
        total = len(gs["uncommitted"])
        print(f"  Uncommitted ({total} file(s)):")
        for f in gs["uncommitted"][:20]:
            print(f"    {f}")
        # A count printed above a shorter list reads as the whole list. The
        # remainder must be named, or a reader concludes the tree holds only
        # what is shown -- the same silent-truncation fault this report
        # already guards against in its RECOVERY.md [CAP: ...] blocks.
        if total > 20:
            print(f"    ... and {total - 20} more not shown "
                  f"(run `git status --short` for the full list)")

    # --- RECENT COMMITS ---
    print("\n## RECENT COMMITS\n")
    if gs["recent_log"]:
        for entry in gs["recent_log"]:
            print(f"  {entry}")
    else:
        print("  !! LOOKUP FAILED: git log returned no commits.")
        print("     That is a git failure, not an empty history.")

    # --- SAVED SNAPSHOT ---
    print("\n## SAVED SNAPSHOT — docs/CURRENT_STATE.md (NOT current truth)\n")
    print("  Written by scripts/cdsfl_sv.py BEFORE that save's own commit, so its git")
    print("  block names the PARENT commit and lists the about-to-be-committed files")
    print("  as uncommitted. Where it disagrees with GIT STATE above, GIT STATE wins.")
    print("  THE SAME APPLIES TO EVERY OTHER SECTION IT ECHOES. Its own 'Latest")
    print("  Experiment', 'Tests' and 'Recent Commits' blocks are as of the last save,")
    print("  and the live sections of this report — above and below — supersede them.")
    print("  Kept because it carries prose the live check does not.\n")
    current_state = root / "docs" / "CURRENT_STATE.md"
    if current_state.exists():
        print(current_state.read_text(encoding="utf-8"))
    else:
        # Fallback: extract from ONBOARDING.md
        print("  (docs/CURRENT_STATE.md not present — run scripts/cdsfl_sv.py to")
        print("   generate it. Falling back to resources/ONBOARDING.md.)\n")
        onboarding = root / "resources" / "ONBOARDING.md"
        if not onboarding.exists():
            print("  !! LOOKUP FAILED: resources/ONBOARDING.md does not exist either.")
            print("     Saved state is UNKNOWN, not empty.")
        else:
            section = read_section(onboarding, "## Current State", "\n## ")
            if section:
                # Print first 40 lines to avoid overwhelming output
                lines = section.splitlines()
                for line in lines[:40]:
                    print(line)
                if len(lines) > 40:
                    print(f"  ... ({len(lines) - 40} more lines in ONBOARDING.md)")
            else:
                print("  !! LOOKUP FAILED: resources/ONBOARDING.md exists but has no")
                print("     '## Current State' section. Saved state is UNKNOWN, not empty.")

    # --- NEWEST RUN (by date), BEFORE the numbered-experiment block ---
    #
    # A RECOVERING AGENT ASKS "WHAT RAN LAST", AND UNTIL 2026-10-06 THIS REPORT
    # ANSWERED A DIFFERENT QUESTION. `latest_experiment()` selects the highest
    # experiment NUMBER among directories matching `exp(\d+)`, so on 2026-10-05 a
    # restore named exp55_v3_control from 23 August while study_run1b from 3
    # October sat on disk -- 6-week-old state read as current. Measured: 37 of 81
    # run directories carrying a report or runner_state are invisible to that
    # picker, 45.6790%, Wilson [35.2733%, 56.4760%]. Both are printed now, because
    # both are real: the newest run is what you were doing, the numbered experiment
    # is the formal arc.
    _newest = newest_run()
    print("\n## NEWEST RUN (by modification date -- what ran LAST)\n")
    if _newest:
        print(f"  Run: {_newest['name']}")
        print(f"  Modified: {_newest['modified']}")
        print(f"  Carries runner_state.json: {_newest['has_runner_state']}")
        print(f"  Log dir: {_newest['log_dir']}")
        if not _newest["is_numbered_experiment"]:
            print("  NOTE: this is NOT an exp<N> directory, so the LATEST EXPERIMENT")
            print("        block below CANNOT see it. The 2 blocks answer different")
            print("        questions and may legitimately name different runs.")
    else:
        print("  (no run directory carries a report or runner_state.json)")

    # --- LATEST EXPERIMENT ---
    print("\n## LATEST EXPERIMENT (highest exp<N>, NOT necessarily the newest)\n")
    exp = latest_experiment()
    if exp:
        print(f"  Experiment: {exp['name']}")
        print(f"  Number: {exp['number']}")
        print(f"  Status: {exp['status']}")
        # cdsfl_utils computes convergence_reason and the script never printed
        # it. Without it "Status: CONVERGED" beside a gamma value invites the
        # reader to assume the gamma-alt gate fired, which on exp49 it did not.
        reason = (exp.get("reason") or "").strip()
        if reason:
            print(f"  Closed by: {reason}")
        else:
            print("  !! Closed by: UNKNOWN — neither completion_signal.reason nor")
            print("     convergence_reason is present in the report. Not 'no reason'.")
        print(f"  Topology: {exp['topology']}")
        for line in target_lines(exp, root):
            print(line)
        print(f"  Rounds: {exp['total_rounds']}")
        print(f"  Findings: {exp['total_findings']}")
        for line in gamma_lines(exp):
            print(line)
        print(f"  Models: {', '.join(exp['models'])}")
        if exp["per_model"]:
            print("  Per model:")
            for model, count in sorted(exp["per_model"].items(), key=lambda x: -x[1]):
                print(f"    {model}: {count}")
        print(f"  Logs: {exp['log_dir']}")
        # .get(): tolerates cdsfl_utils versions without this key.
        skipped = exp.get("skipped_higher") or []
        if skipped:
            names = ", ".join(f"exp{n}" for n in skipped)
            print("  !! NOT the highest experiment on disk. Higher-numbered runs with")
            print(f"     no parseable report: {names}. Those runs are UNREPORTED,")
            print("     not absent.")
    else:
        for line in experiment_absence_lines(root / "bench" / "logs"):
            print(line)

    # --- TEST COUNT ---
    if args.full:
        print("\n## TESTS\n")
        count = test_count()
        if count is not None:
            print(f"  {count} tests collected (collection count, NOT a pass count)")
        else:
            print("  !! LOOKUP FAILED: pytest collection returned no parseable count.")
            print("     The test count is UNKNOWN, not zero. Run it by hand:")
            print("     python3 -m pytest bench/tests/ --co -q")

    # --- RECOVERY.md, ABOVE THE MARKERS ---
    # Printed as its own section, immediately before the marked region, so the
    # two can be compared. sv regenerates only the region below; this one is
    # hand-written and was never read.
    print("\n## RECOVERY.md — STATE BLOCKS ABOVE THE sv PENDING-WORK MARKERS\n")
    for line in recovery_head_lines(root / "resources" / "RECOVERY.md"):
        print(line)

    # --- PENDING WORK (the sv-regenerated region only) ---
    print("\n## PENDING WORK (sv-regenerated region of RECOVERY.md only)\n")
    #: ★ THE NEWEST SESSION-STATE BLOCK FIRST, because it says READ THIS FIRST
    #: and because the SV:PENDING region below can be months older -- it was
    #: 2026-06-03 against 2026-11-30 on 2026-12-07, which is what made `rs`
    #: return stale state.
    print("\n## NEWEST SESSION STATE\n")
    for line in newest_session_state_lines(root / "resources" / "RECOVERY.md"):
        print(line)

    for line in pending_work_lines(root / "resources" / "RECOVERY.md"):
        print(line)

    # --- KEY FILES ---
    print("\n## KEY FILES\n")
    key_files = [
        ("resources/ONBOARDING.md", "Full project context and experiment history"),
        ("resources/RECOVERY.md", "Pending work and recovery protocol"),
        ("docs/GLOSSARY.md", "Term definitions and acronyms"),
        ("docs/ARCHITECTURE.md", "System components and data flow"),
        ("docs/REPRODUCING.md", "How to replicate experiments"),
        ("docs/CURRENT_STATE.md", "Machine-generated state snapshot"),
        ("bench/experiment_11_orchestrator.py", "Model dispatch and configuration"),
        ("bench/runner_core.py", "Shared runner infrastructure"),
        ("bench/insect_brain.py", "Central relay and checkpoint management"),
        ("bench/immune_agents.py", "Immune pipeline (6 cell types)"),
        ("bench/evidence.py", "Evidence layer"),
        ("bench/endocrine.py", "Endocrine layer"),
        ("bench/cdsfl_registry/composer.py", "Per-model directive composition"),
        ("docs/MATHEMATICAL_APPENDIX.md", "Mathematical framework"),
    ]
    for path, desc in key_files:
        full = root / path
        if full.exists():
            print(f"     {path} — {desc}")
        else:
            print(f"  !! MISSING: {path} — {desc}")


if __name__ == "__main__":
    main()
    # THE MARKER NOW NEEDS EXPLICIT INTENT (2026-09-08, founder-directed).
    #
    # WHAT WENT WRONG, MEASURED. `--full` alone used to write the marker. On
    # 2026-09-08 a compaction landed at 01:25:08Z; between 01:26:22 and 01:29:37
    # this script was run 3 times as a P-PASS OF THE MARKER ITSELF, absorbing
    # nothing; the marker landed at 01:28:04Z, 175 seconds after the compaction.
    # The hook's predicate `ran >= compaction` then read True and the alarm was
    # never raised. Verified by replaying the real hook in a sandboxed HOME: with
    # no marker it fires, with that marker it does not.
    #
    # THE ROOT CAUSE IS NOT THE TEST, IT IS THE EVENT BEING RECORDED. The marker
    # answered "did this script execute?" while the alarm asks "has context been
    # restored?" -- a proxy standing in for the thing. A test run and a real
    # restore execute identical code, so nothing intrinsic separates them and the
    # only honest discriminator is a statement of intent.
    #
    # FAIL-SAFE BY CONSTRUCTION: forgetting the flag leaves the alarm SOUNDING,
    # never silent. The old default failed the other way.
    #
    # The automated tests were never the hazard -- they redirect HOME. Manual
    # invocation during development was, and is what happened here.
    if "--record-restore" in sys.argv:
        _record_recovery_ran()
    elif "--full" in sys.argv:
        print("  (restore NOT recorded: pass --record-restore when this is a real "
              "restore rather than a test or an inspection)", flush=True)
