#!/usr/bin/env python3
"""CDSFL State Save Script — generates CURRENT_STATE.md, updates ONBOARDING.md,
RECOVERY.md, and timestamps.

Usage: python3 scripts/cdsfl_sv.py [--dry-run]

  --dry-run   Print what would change without writing files

Reads git state, test count, and experiment logs to produce a
machine-generated state snapshot. Auto-updates the latest experiment
entry in ONBOARDING.md and the pending work section in RECOVERY.md.

The goal: anyone cloning this repo can read ONBOARDING.md and pick up
the project from its exact last state without any further context.

---

Protocol note for Claude operators preparing sv input:

This script does NOT read ONBOARDING.md, RECOVERY.md, MATHEMATICAL_APPENDIX.md,
PAPER.md or memory files itself — the OPERATOR's qualitative updates must be
prepared before the script runs. Those canonical documents are now large
enough that a single parallel read across them inflates context without
improving understanding and raises the risk of API overload.

Read them sequentially — top to bottom, one section or chunk at a time.
Absorb each chunk, decide if it needs a qualitative update, then move on to
the next. Do NOT fetch several large documents in parallel just to "have
them all loaded". Carefully considered section-by-section updates produce
better recovery docs than bulk ingestion of everything at once.

This protocol is mirrored in .claude/CLAUDE.md and ~/.claude/CLAUDE.md.
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import importlib.util
import re
import signal
import statistics
import subprocess
import sys
import textwrap
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cdsfl_utils import (
    git_state,
    latest_experiment,
    repo_root,
    test_count,
    timestamp_iso,
    timestamp_now,
)

import sv_postconditions  # noqa: E402 — needs the sys.path line above


# ── Experiment summary for ONBOARDING.md ──────────────────────────────────

_ONBOARDING_MARKER_START = "<!-- SV:LATEST_EXP_START -->"
_ONBOARDING_MARKER_END = "<!-- SV:LATEST_EXP_END -->"


def _format_experiment_summary(exp: dict, root: Path) -> str:
    """Generate a structured experiment summary block for ONBOARDING.md.

    This covers the mechanical/quantitative data that can be extracted
    from the experiment report JSON. Qualitative observations (model
    reasoning behaviour, immune system highlights, mid-experiment fixes)
    should be added manually below the auto-generated block.
    """
    ts = timestamp_now()
    status = exp["status"]
    n = exp["number"]
    target = exp.get("target", "unknown")
    topology = exp.get("topology", "unknown")
    rounds = exp.get("total_rounds", 0)
    findings = exp.get("total_findings", 0)
    gamma = exp.get("gamma", 0.0)
    models = exp.get("models", [])
    per_model = exp.get("per_model", {})
    reason = exp.get("reason", "")
    log_dir = exp.get("log_dir", "")

    # Gamma interpretation
    if gamma >= 0.45:
        gamma_desc = "strong depletion"
    elif gamma >= 0.30:
        gamma_desc = "moderate depletion"
    else:
        gamma_desc = "productive"

    # Per-model line
    per_model_str = ", ".join(
        f"{m} {c}" for m, c in sorted(per_model.items(), key=lambda x: -x[1])
    ) if per_model else "unavailable"

    # Canonical count: prefer pre-computed from latest_experiment(), fallback to report
    canonical_count = exp.get("canonical_count", findings)
    gamma_history = []
    per_round = []
    elapsed_s = 0
    report_path = Path(log_dir) / f"exp{n}_report.json" if log_dir else None
    # Also try the name-prefixed report path (e.g. exp38_ouroboros_report.json)
    if report_path and not report_path.exists() and log_dir:
        name = exp.get("name", f"exp{n}")
        report_path = Path(log_dir) / f"{name}_report.json"
    if report_path and report_path.exists():
        try:
            rdata = json.loads(report_path.read_text())
            gamma_history = rdata.get("gamma_history", [])
            per_round = rdata.get("per_round_counts", [])
            if not per_round:
                # Try completion_signal (embedded or separate file)
                comp = rdata.get("completion_signal", {})
                if not comp:
                    cs_path = Path(log_dir) / "completion_signal.json"
                    if cs_path.exists():
                        try:
                            comp = json.loads(cs_path.read_text())
                        except (json.JSONDecodeError, OSError):
                            comp = {}
                per_round = comp.get("per_round_counts", [])
            elapsed_s = rdata.get("total_elapsed_s", 0)
        except (json.JSONDecodeError, OSError):
            pass

    elapsed_str = f"{elapsed_s:.0f}s (~{elapsed_s/60:.0f} min)" if elapsed_s else "unknown"

    lines = [
        f"- **EXP {n} {status} ({ts}):**",
        f"  Target: `{target}`, {topology} topology, {len(models)} models.",
        f"  {rounds} rounds, {elapsed_str}. **{status}**"
        + (f" — {reason}" if reason else "") + ".",
        f"  {findings} raw findings → {canonical_count} canonical entries.",
        f"  γ final={gamma:.3f} ({gamma_desc}).",
        f"  Per model: {per_model_str}.",
    ]

    if log_dir:
        # Make path relative to repo root for portability
        try:
            rel = Path(log_dir).relative_to(root)
            lines.append(f"  Logs: `{rel}/`")
        except ValueError:
            lines.append(f"  Logs: `{log_dir}`")

    if per_round:
        lines.append(f"  Per round: {per_round}")

    if gamma_history:
        lines.append(f"  γ history: [{', '.join(f'{g:.3f}' for g in gamma_history)}]")

    lines.append("")
    lines.append("  **Qualitative observations** (add manually after sv):")
    lines.append("  <!-- Add: model reasoning behaviour, immune highlights,")
    lines.append("       mid-experiment fixes, key design findings -->")

    return "\n".join(lines)


_ONBOARDING_PLACEHOLDER = "add manually after sv"


def _has_manual_content(text: str, start_marker: str, end_marker: str, placeholder: str) -> bool:
    """Return True if the section between markers contains manual (non-auto) content.

    Detection: auto-generated blocks contain a placeholder string (e.g.
    'add manually after sv'). If that placeholder is absent, the content
    was manually written and should be preserved.
    """
    start = text.find(start_marker)
    end = text.find(end_marker)
    if start == -1 or end == -1 or end <= start:
        return False
    section = text[start + len(start_marker):end]
    # If placeholder is absent and there's substantial content, it's manual
    return placeholder not in section and len(section.strip()) > 50


def update_onboarding_experiment(
    onboarding_path: Path, exp: dict, root: Path, dry_run: bool = False,
) -> bool:
    """Insert or update the latest experiment summary in ONBOARDING.md.

    Uses marker comments to identify the auto-generated block. If markers
    exist and contain manual content (no placeholder text), the section is
    preserved — only the timestamp is updated. If markers contain auto-
    generated content or don't exist, replaces/inserts the full block.
    """
    if not onboarding_path.exists():
        return False

    text = onboarding_path.read_text(encoding="utf-8")

    # Check for manual content — if present, skip regeneration
    if _has_manual_content(text, _ONBOARDING_MARKER_START, _ONBOARDING_MARKER_END,
                           _ONBOARDING_PLACEHOLDER):
        return False  # Preserved — timestamp update handled separately

    summary = _format_experiment_summary(exp, root)
    block = f"{_ONBOARDING_MARKER_START}\n{summary}\n{_ONBOARDING_MARKER_END}"

    if _ONBOARDING_MARKER_START in text:
        # Replace existing block
        pattern = re.escape(_ONBOARDING_MARKER_START) + r".*?" + re.escape(_ONBOARDING_MARKER_END)
        new_text = re.sub(pattern, block, text, flags=re.DOTALL)
    else:
        # Insert after "## Current State" header
        marker = "## Current State (update after each major milestone)"
        idx = text.find(marker)
        if idx == -1:
            marker = "## Current State"
            idx = text.find(marker)
        if idx == -1:
            return False
        # Find end of the header line
        eol = text.find("\n", idx)
        if eol == -1:
            eol = len(text)
        insert_point = eol + 1
        new_text = text[:insert_point] + "\n" + block + "\n\n" + text[insert_point:]

    if new_text != text:
        if not dry_run:
            onboarding_path.write_text(new_text, encoding="utf-8")
        return True
    return False


# ── Pending work for RECOVERY.md ──────────────────────────────────────────

_RECOVERY_MARKER_START = "<!-- SV:PENDING_START -->"
_RECOVERY_MARKER_END = "<!-- SV:PENDING_END -->"


def _format_pending_work(
    exp: dict, gs: dict, tests: int | None, root: Path,
) -> str:
    """Generate a pending work block for RECOVERY.md from current state."""
    ts = timestamp_now()
    n = exp["number"] if exp else "?"
    status = exp["status"] if exp else "UNKNOWN"

    lines = [
        f"## Current Pending Work ({ts})",
        "",
        # Do NOT write "tests pass" here: `tests` comes from `pytest --co`, which is a
        # collection count and carries no pass/fail information. Mislabelling it as a
        # pass count is how the retracted "1121 non-network pass" figure propagated.
        f"Experiments 12–{n} ALL COMPLETE. {tests or '?'} tests collected at {ts} "
        f"(collection count, not a pass count — see docs/CURRENT_STATE.md).",
        "",
    ]

    if exp:
        target = exp.get("target", "unknown")
        topology = exp.get("topology", "unknown")
        rounds = exp.get("total_rounds", 0)
        findings = exp.get("total_findings", 0)
        gamma = exp.get("gamma", 0.0)
        reason = exp.get("reason", "")
        log_dir = exp.get("log_dir", "")

        lines.extend([
            f"EXP {n} {status} ({ts}):",
            f"  Target: {target}, {topology}, {rounds} rounds.",
            f"  {findings} findings, γ={gamma:.3f}."
            + (f" {reason}." if reason else ""),
        ])
        if log_dir:
            try:
                rel = Path(log_dir).relative_to(root)
            except ValueError:
                rel = Path(log_dir)
            lines.append(f"  Logs: {rel}/")
            lines.append(f"  Report: {rel}/exp{n}_report.json")

    # Uncommitted changes
    if not gs["clean"]:
        lines.extend(["", "Uncommitted changes in working tree:"])
        # Group by directory for readability
        for f in gs["uncommitted"][:20]:
            lines.append(f"  {f}")
        if len(gs["uncommitted"]) > 20:
            lines.append(f"  ... and {len(gs['uncommitted']) - 20} more")
    else:
        lines.extend(["", "Working tree: clean."])

    # Remote sync
    lines.extend(["", f"Remote: {gs['remote_sync']}."])

    lines.extend([
        "",
        "NEXT: <!-- Add next steps manually after sv -->",
    ])

    return "\n".join(lines)


_RECOVERY_PLACEHOLDER = "Add next steps manually"


def update_recovery_pending(
    recovery_path: Path,
    exp: dict | None,
    gs: dict,
    tests: int | None,
    root: Path,
    dry_run: bool = False,
) -> bool:
    """Update the pending work section in RECOVERY.md.

    Uses marker comments. If markers exist and contain manual content
    (no placeholder text), the section is preserved. Otherwise replaces
    between markers or inserts a new block.
    """
    if not recovery_path.exists():
        return False

    text = recovery_path.read_text(encoding="utf-8")

    # Check for manual content — if present, skip regeneration
    if _has_manual_content(text, _RECOVERY_MARKER_START, _RECOVERY_MARKER_END,
                           _RECOVERY_PLACEHOLDER):
        return False  # Preserved — timestamp update handled separately

    pending = _format_pending_work(exp, gs, tests, root)
    block = f"{_RECOVERY_MARKER_START}\n{pending}\n{_RECOVERY_MARKER_END}"

    if _RECOVERY_MARKER_START in text:
        pattern = re.escape(_RECOVERY_MARKER_START) + r".*?" + re.escape(_RECOVERY_MARKER_END)
        new_text = re.sub(pattern, block, text, flags=re.DOTALL)
    else:
        # Find existing "## Current Pending Work" and replace to next ##
        cpw = text.find("## Current Pending Work")
        if cpw == -1:
            # Append
            new_text = text.rstrip() + "\n\n" + block + "\n"
        else:
            # Find next ## heading after this one
            next_heading = text.find("\n## ", cpw + 1)
            if next_heading == -1:
                # Replace to end of file
                new_text = text[:cpw] + block + "\n"
            else:
                new_text = text[:cpw] + block + "\n\n" + text[next_heading + 1:]

    if new_text != text:
        if not dry_run:
            recovery_path.write_text(new_text, encoding="utf-8")
        return True
    return False


# ── CURRENT_STATE.md ────────────────────────────────────

def generate_current_state(
    gs: dict,
    tests: int | None,
    exp: dict | None,
    root: Path,
    will_commit: bool = False,
) -> str:
    """Generate the CURRENT_STATE.md content.

    ``will_commit`` says an sv commit will be created immediately after this
    file is written, i.e. this file is ABOUT TO BE COMMITTED. The git snapshot
    below is therefore taken BEFORE that commit exists and can never describe
    it. Rather than pretend otherwise (a post-commit regenerate + amend just
    moves the lie: amending changes the hash again), the block says plainly
    what it is a snapshot of. See REPAIR S2, 2026-08-05.
    """
    ts = timestamp_now()
    iso = timestamp_iso()

    lines = [
        "# CDSFL Current State",
        f"",
        f"Generated: {ts} ({iso})",
        "",
        "---",
        "",
        "## Git",
        "",
    ]

    if will_commit:
        lines.extend([
            "> **SNAPSHOT TAKEN IMMEDIATELY BEFORE THE sv COMMIT — NOT CURRENT TRUTH.**",
            "> This file is generated first and committed second, so it cannot describe",
            "> the commit that carries it. Read the block below as follows:",
            "> **\"Last commit\" is the PARENT** of the commit containing this file, and",
            "> **the uncommitted list is the working tree at snapshot time — it is NOT",
            "> that commit's file list.** The two differ in both directions: sv rewrites",
            "> docs/CURRENT_STATE.md, resources/ONBOARDING.md and resources/RECOVERY.md",
            "> *after* this snapshot, and it stages only whitelisted paths. For the",
            "> commit this file actually lives in and its real contents, run",
            "> `git log -1 --stat -- docs/CURRENT_STATE.md`.",
            "",
        ])

    parent_label = (
        "Last commit (the PARENT of the commit containing this file)"
        if will_commit else "Last commit"
    )
    remote_label = "Remote (as of the snapshot, before the sv push)" if will_commit else "Remote"
    tree_label = "Working tree at snapshot time" if will_commit else "Working tree"
    dirty_text = (
        "DIRTY — snapshot-time working tree listed below (NOT the sv commit's file list)"
        if will_commit else "DIRTY — uncommitted changes present"
    )

    lines.extend([
        f"- **Branch:** {gs['branch']}",
        f"- **{parent_label}:** `{gs['last_hash']}` {gs['last_message']}",
        f"- **Committed:** {gs['last_date']}",
        f"- **{remote_label}:** {gs['remote_sync']}",
        f"- **{tree_label}:** {'clean' if gs['clean'] else dirty_text}",
    ])

    if not gs["clean"]:
        lines.append("")
        if will_commit:
            lines.append(
                "Uncommitted files at snapshot time — the working tree as it stood "
                "before the sv commit, NOT that commit's file list:"
            )
        else:
            lines.append("Uncommitted files:")
        shown = gs["uncommitted"][:15]
        for f in shown:
            lines.append(f"- `{f}`")
        # The list is capped. Saying so is the whole point: an undisclosed
        # truncation under a heading that reads as complete is the same defect
        # class this repair set exists to remove.
        hidden = len(gs["uncommitted"]) - len(shown)
        if hidden > 0:
            lines.append(
                f"- … and {hidden} more, not shown (list capped at 15 of "
                f"{len(gs['uncommitted'])} — run `git status --porcelain` for the full set)"
            )

    lines.extend(["", "---", "", "## Tests", ""])
    if tests is not None:
        tree = "" if gs["clean"] else " + uncommitted working tree"
        lines.extend([
            f"**{tests} tests collected** at {ts}, HEAD `{gs['last_hash']}`{tree} "
            f"(`python3 -m pytest bench/tests/ --co -q`)",
            "",
            "This is a COLLECTION count, not a pass count, and it says nothing about "
            "whether the run was offline. Quote it only with the timestamp and commit "
            "above. The total is not stable: `bench/tests/test_immune_memory_consumption.py` "
            "parametrises over the timestamped run directories under `bench/logs/`, so it "
            "grows whenever an experiment archives, and new test files land between saves.",
            "",
            "For a pass count, run the suite offline and record the result with its own date "
            "and command: `python3 -m pytest bench/tests/ -q --netguard-strict`. The suite is "
            "offline by default via `bench/tests/conftest.py`; see docs/REPRODUCING.md. "
            "Figures labelled \"non-network\" before 2026-07-31 were hand-curated exclusions "
            "and included live model dispatch — do not quote them as offline results.",
        ])
    else:
        lines.append("Test count unavailable (pytest collection failed or timed out)")

    lines.extend(["", "---", "", "## Latest Experiment", ""])
    if exp:
        lines.extend([
            f"- **Experiment:** {exp['name']} (#{exp['number']})",
            f"- **Status:** {exp['status']}",
            f"- **Topology:** {exp['topology']}",
            f"- **Target:** `{exp['target']}`",
            f"- **Rounds:** {exp['total_rounds']}",
            f"- **Total findings:** {exp['total_findings']}",
            f"- **Gamma:** {exp['gamma']:.4f}",
            f"- **Models:** {', '.join(exp['models'])}",
        ])
        if exp.get("per_model"):
            lines.append("- **Per model:**")
            for model, count in sorted(exp["per_model"].items(), key=lambda x: -x[1]):
                lines.append(f"  - {model}: {count}")
        lines.append(f"- **Logs:** `{exp['log_dir']}`")
    else:
        lines.append("No experiment logs found.")

    # Recent commits
    lines.extend(["", "---", "", "## Recent Commits", ""])
    for entry in gs["recent_log"][:10]:
        lines.append(f"- `{entry}`")

    lines.append("")
    return "\n".join(lines)


def update_timestamp(
    filepath: Path, dry_run: bool = False, *, body_regenerated: bool = True,
) -> bool:
    """Update the 'Last updated:' line, saying WHAT was refreshed.

    This line used to be rewritten unconditionally on every sv, while the
    body update returned early whenever hand-written prose sat between the
    markers. The stamp therefore recorded when sv last RAN, not when anything
    was WRITTEN — and because sv stamps and commits in the same run, it always
    matched HEAD's commit time, so the false signal looked independently
    corroborated. A 2026-08-07 cold-start drill scored the resume path 1 of 5
    and named this as its first wrong turn: a reader trusts the date, treats a
    five-day-old body as current, and has no way to detect the difference.

    So the line now distinguishes the two cases. When the auto-generated block
    really was rewritten it reads as before; when the body was preserved it
    says so, and points at the dated entries that ARE the record of recency.
    """
    if not filepath.exists():
        return False

    text = filepath.read_text(encoding="utf-8")
    ts = timestamp_now()
    if not body_regenerated:
        ts += (" — state files only; the narrative below is hand-maintained "
               "and carries its own dates. This stamp is NOT a content date.")
    new_text = re.sub(
        r"(Last updated:\s*).*",
        rf"\g<1>{ts}",
        text,
        count=1,
    )

    if new_text != text:
        if not dry_run:
            filepath.write_text(new_text, encoding="utf-8")
        return True
    return False


# ── Atomic commit + push ────────────────────────────────────────────────

_SENSITIVE_PATTERNS = (".env", "credentials", "secret", ".key", ".pem", ".p12")

# Directories whose untracked, non-gitignored files are safe to auto-stage
# during an sv commit. Top-level ad-hoc files and dotfile caches are
# deliberately excluded — they must be staged manually by the operator if
# they are intended for the commit.
_SAFE_STAGING_DIRS: tuple[str, ...] = (
    "bench/",
    "configs/",
    "docs/",
    "examples/",
    "experimental_notes/",
    "logs/",
    "resources/",
    "scripts/",
)

# Regex for extracting file paths from commit-message prose. Requires a
# leading whitelisted directory + '/' so bare filenames and embedded
# substrings (e.g. '…/bench/foo.py' inside a longer path) do not match.
# The final group captures: <whitelist-dir>/<path-chars>.<extension>.
_MESSAGE_PATH_RE = re.compile(
    r"(?<![\w/])("
    + r"(?:" + "|".join(re.escape(d) for d in _SAFE_STAGING_DIRS) + r")"
    + r"[\w./-]+\.[A-Za-z0-9]+)"
)


def _co_author_trailer() -> Optional[str]:
    """Return the ``Co-Authored-By:`` trailer for an sv commit, or None.

    REPAIR S1 (2026-08-05). This was the literal string "Claude Opus 4.8".
    A hardcoded model version cannot know which model actually ran; it rots at
    the next model change and then stamps a false attribution onto every
    commit — the same provenance failure the project documents elsewhere
    ("a result attributed to a model that never produced it is
    indistinguishable, downstream, from a fabricated result"). It had already
    rotted: the session was Opus 5.

    So nothing is hardcoded. The trailer states only what this process can
    actually verify, in order of preference:

      1. ``CDSFL_SV_CO_AUTHOR`` — explicit operator-supplied identity, wins
         outright (e.g. ``CDSFL_SV_CO_AUTHOR="Claude Opus 5"``).
      2. ``ANTHROPIC_MODEL`` — the model id the running session was told to
         use. Named exactly as given, not paraphrased.
      3. ``CLAUDECODE=1`` and nothing more: the commit was produced through
         Claude Code, but this environment exposes NO model version. Say that
         much and assert no version.
      4. None of the above — sv was run by a human at a shell. No AI
         co-author trailer at all; claiming one would be fabrication.
    """
    override = os.environ.get("CDSFL_SV_CO_AUTHOR", "").strip()
    if override:
        return f"Co-Authored-By: {override} <noreply@anthropic.com>"

    model = os.environ.get("ANTHROPIC_MODEL", "").strip()
    if model:
        return f"Co-Authored-By: Claude Code ({model}) <noreply@anthropic.com>"

    if os.environ.get("CLAUDECODE") == "1":
        return "Co-Authored-By: Claude Code <noreply@anthropic.com>"

    return None


#: A line that looks like a git trailer: `Token: value`, token being letters,
#: digits and hyphens. RFC-ish rather than exact, which is all this needs.
_TRAILER_LINE = re.compile(r"^[A-Za-z][A-Za-z0-9-]*:\s")


def _append_co_author(message: str, trailer: str) -> str:
    """`message` with `trailer` appended, unless its trailer block already has it.

    ★ WHY THIS EXISTS, with a live instance. The call site below appended the
    trailer unconditionally. The harness's own attribution rule tells the
    author to END a commit message with `Co-Authored-By: ...`, so following
    that rule and committing through `sv` produced the trailer TWICE. Commit
    `4a802768` of 2026-11-14 carries 2 identical trailers, which is how this
    was found rather than supposed.

    ★ AND WHY IT COMPARES THE TRAILER BLOCK AND NOT THE WHOLE MESSAGE. A
    substring test (`trailer in message`) is defeated in the direction that
    SUPPRESSES a real trailer: a commit message whose BODY quotes
    `Co-Authored-By:` -- for example one describing this very defect -- would
    match, and the commit would then carry no attribution at all. Losing an
    attribution is worse than duplicating one, so the test is scoped to the
    message's LAST paragraph, and only when every non-empty line in that
    paragraph is trailer-shaped. A prose paragraph that merely mentions a
    trailer is not a trailer block and does not suppress anything.
    """
    body = (message or "").rstrip()
    if not trailer:
        return body
    para = body.rsplit("\n\n", 1)[-1] if "\n\n" in body else body
    lines = [ln.strip() for ln in para.splitlines() if ln.strip()]
    is_trailer_block = bool(lines) and all(_TRAILER_LINE.match(ln) for ln in lines)
    if is_trailer_block and trailer.strip() in lines:
        return body
    return f"{body}\n\n{trailer}"


#: Seconds `sv` will wait for a `git commit`, which runs the pre-commit hook.
#: FLOOR, not the whole story -- `commit_timeout()` sizes it against the hook's
#: own recorded duration.
COMMIT_TIMEOUT_FLOOR = 300
#: How much headroom over the hook's measured duration. 4x covers a loaded
#: machine: the 2026-10-17 measurement was 143 s on an idle run of 1,001 tests
#: and the same set has been seen at over 200 s while a panel was dispatching.
COMMIT_TIMEOUT_HEADROOM = 4
#: Where `hooks/pre-commit` records how long it took. Scratch, not committed.
#: ★ IT RECORDS EVERY RUN, INCLUDING AN EARLY REFUSAL, which is the defect
#: `recorded_hook_seconds` below exists to correct -- see its docstring.
HOOK_SECONDS_FILE = ".cdsfl_tmp/precommit_seconds"
#: The same hook APPENDS every run here, so unlike the single number above this
#: is a history and a short refusal cannot hide a long board. Built for B81 on
#: 2026-11-08; nothing read it to size this timeout until 2026-11-10.
HOOK_LEDGER_FILE = ".cdsfl_tmp/precommit_durations.jsonl"
#: How many trailing ledger rows the timeout is sized from. Bounded so a board
#: set that has since been split does not keep an old worst case alive forever.
COMMIT_TIMEOUT_LEDGER_ROWS = 10


def recorded_hook_seconds(root: Path | None = None) -> tuple[int, str]:
    """The hook duration to size the commit timeout from, and its provenance.

    ★ THE DEFECT THIS CORRECTS, AND IT IS THE ROOT CAUSE OF THE 2026-11-10
    FAILURE RATHER THAN A TIDY-UP. `hooks/pre-commit` writes
    `.cdsfl_tmp/precommit_seconds` from its EXIT trap on EVERY run, so an
    EARLY REFUSAL overwrites the number with the cost of refusing rather than
    the cost of a board. The ledger shows exactly that on the night in
    question: a note-lint refusal at 06:44:12Z recorded **66** seconds, while
    the completed boards around it ran 1,635, 1,853, 1,925 and 2,023 seconds.
    `max(300, 4 x 66) = 300`, the floor -- so `sv --commit` then waited 300 s
    for a board that needed 1,769, timed out, and (before the group reap added
    the same day) left that board running orphaned on his machine.

    SO THE SIGNAL WAS NOT A MEASUREMENT. A 66 there is a 66 OF a refusal, not
    of a board, and this project has already written that rule down: the
    ledger's own producer NAMES AND EXCLUDES a 12 s run at exit 1 because
    *an infrastructure refusal is not an observation of what a board costs*.
    The exclusion existed in the ANALYSIS and had never reached the CONSUMER.

    THE RULE, AND IT NEEDS NO THRESHOLD TO TUNE. Take the MAXIMUM over the
    last `COMMIT_TIMEOUT_LEDGER_ROWS` ledger rows. A refusal exits EARLIER
    than a completed board by construction, so it can never be the maximum
    unless every recent row is a refusal -- in which case the floor applies
    and the behaviour is exactly what it was. No duration threshold, no exit
    code to interpret, nothing to go stale.

    NEVER WORSE THAN WHAT IT REPLACES. The scratch number is still read and
    the larger of the 2 wins, so a fresh checkout with no ledger behaves as
    before and a ledger that is unreadable costs nothing.

    THE TRADE-OFF IS RECORDED RATHER THAN RESOLVED. Sizing from a recent
    maximum and then multiplying by `COMMIT_TIMEOUT_HEADROOM` is generous:
    against a 2,023 s row it waits about 8,000 s, where the old formula
    against a 745 s run waited 2,980. That lengthens how long a GENUINE hang
    goes undetected, and shortening the headroom would be removing margin,
    which `additive-standard` requires a measurement for. The failure being
    traded away is certain and recurring; the one being lengthened is rare and
    observed by a human monitoring the run, so correctness wins here and the
    headroom is left alone.
    """
    base = Path(root) if root else repo_root()
    scratch = 0
    try:
        scratch = int((base / HOOK_SECONDS_FILE).read_text().strip())
    except (OSError, ValueError):
        scratch = 0
    scratch = max(0, scratch)

    ledger_max = 0
    try:
        rows = (base / HOOK_LEDGER_FILE).read_text().splitlines()
    except OSError:
        rows = []
    for line in rows[-COMMIT_TIMEOUT_LEDGER_ROWS:]:
        line = line.strip()
        if not line:
            continue
        try:
            secs = int(json.loads(line).get("seconds", 0))
        except (ValueError, TypeError, AttributeError):
            continue             # a half-written row costs a row, not a commit
        ledger_max = max(ledger_max, secs)

    if ledger_max >= max(scratch, 1):
        return ledger_max, f"ledger max over {COMMIT_TIMEOUT_LEDGER_ROWS} rows"
    if scratch > 0:
        return scratch, "last recorded run"
    return 0, "no record"


def commit_timeout(root: Path | None = None) -> int:
    """How long to wait for a commit, DERIVED from the hook's own duration.

    THE DEFECT THIS REPLACES. `sv` committed with a fixed 60-second timeout. On
    2026-10-17 the set of tests `hooks/pre-commit` runs had grown to 1,001,
    taking 143
    seconds, so every `sv --commit` died with `subprocess.TimeoutExpired` and
    state could not be saved at all. The failure read as a git problem rather
    than as a guard set that had outgrown its waiter.

    A LARGER TYPED NUMBER WOULD ONLY MOVE THE DATE OF THE NEXT FAILURE, which is
    the objection he raised on 2026-10-13 and 2026-10-14 to a cap with no
    measurement behind it. So the hook records its own elapsed seconds and this
    reads them. With no record -- a fresh checkout, or a commit made with
    `--no-verify` -- the floor applies.
    """
    recorded, _why = recorded_hook_seconds(root)
    if recorded <= 0:
        return COMMIT_TIMEOUT_FLOOR
    return max(COMMIT_TIMEOUT_FLOOR, COMMIT_TIMEOUT_HEADROOM * recorded)


#: Seconds given to an abandoned process group between SIGTERM and SIGKILL, and
#: again after the SIGKILL. The grace exists so `hooks/pre-commit`'s EXIT trap
#: and pytest's own teardown get a chance to run rather than leaving half-written
#: artefacts under `.cdsfl_tmp`; it is short because nothing waits on it.
GIT_REAP_GRACE_SECONDS = 2.0


def _reap_process_group(
    proc: "subprocess.Popen[str]",
    grace: float = GIT_REAP_GRACE_SECONDS,
) -> list[int]:
    """SIGTERM then SIGKILL the process group a timed-out child leads.

    Returns the signal numbers actually delivered, so a caller and a test can
    see what was done rather than inferring it.

    ★ B81 HALF 2, the half that needed no ruling to be a defect. `subprocess`
    kills only the DIRECT child on a timeout. `sv` runs `git commit`, `git`
    runs `hooks/pre-commit`, and the hook runs a pytest board, so on
    2026-11-10 at 06:42 and again at 06:46 the 300 s timeout killed `git` and
    left a 1,791 s board running ORPHANED, reparented to pid 1, burning a core
    it could never produce a commit with -- and then competing with the retry
    for this machine's 8 cores. His machine is a fixed resource of 8 cores and
    8 GiB (ruling, 2026-10-11), so a timeout that abandons its own work
    running is a leak against that resource.

    MEASURED, NOT READ (`scripts/the_commit_timeout_left_the_board_running_2026-11-10.py`):
    today's `proc.kill()` leaves the grandchild alive, `start_new_session=True`
    ALONE also leaves it alive -- which is the discrimination control, because
    it shows the session is not the fix -- and only the group kill reaps it.

    ★ IT REFUSES TO SIGNAL THIS PROCESS'S OWN GROUP. If `start_new_session`
    were ever absent or ineffective, the child would share `sv`'s group and a
    `killpg` would take `sv`, its parent shell and any sibling work with it.
    That refusal is why the group is created deliberately rather than assumed.
    """
    sent: list[int] = []
    try:
        pgid = os.getpgid(proc.pid)
    except OSError:                      # already reaped, or no such process
        pgid = None
    if pgid is not None and pgid != os.getpgid(0):
        for sig in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(pgid, sig)
            except OSError:              # group already gone
                break
            sent.append(int(sig))
            try:
                proc.wait(timeout=grace)
                break
            except subprocess.TimeoutExpired:
                continue
    # The direct child last, unconditionally, so this is never WORSE than the
    # behaviour it replaces even when the group route did nothing.
    try:
        proc.kill()
    except OSError:
        pass
    try:
        proc.wait(timeout=grace)
    except subprocess.TimeoutExpired:
        pass
    return sent



def _git_streamed(
    *args: str,
    root: Path | None = None,
    timeout: int = 30,
    check: bool = True,
) -> str:
    """`_git` with the child's output echoed line by line as it arrives.

    Separate function rather than a branch tangled through `_git`, so the
    non-streaming path a reader is checking stays exactly the 20 lines it was.
    Returns the SAME value `_git` returns -- the accumulated text, stripped --
    so a caller swapping `stream=True` in loses nothing.

    `stderr=STDOUT` because a board interleaves both and a watcher wants them in
    the order they happened, not in 2 separate blocks after the fact.
    """
    import time as _time
    proc = subprocess.Popen(
        ["git", *args],
        cwd=root or repo_root(),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        start_new_session=True,
    )
    deadline = _time.monotonic() + timeout
    lines: list[str] = []
    try:
        assert proc.stdout is not None
        for line in proc.stdout:
            lines.append(line)
            sys.stdout.write(line)
            sys.stdout.flush()
            if _time.monotonic() > deadline:
                raise subprocess.TimeoutExpired(["git", *args], timeout)
        proc.wait(timeout=max(1.0, deadline - _time.monotonic()))
    except subprocess.TimeoutExpired:
        sent = _reap_process_group(proc)
        names = ", ".join(signal.Signals(s).name for s in sent) or "none"
        print(
            f"  git {args[0]}: timed out after {timeout}s — reaped the whole "
            f"process group (signals sent: {names}), so no board is left "
            f"running orphaned.",
            file=sys.stderr,
            flush=True,
        )
        raise subprocess.TimeoutExpired(["git", *args], timeout) from None
    finally:
        if proc.stdout is not None:
            proc.stdout.close()
    out = "".join(lines)
    if check and proc.returncode != 0:
        raise RuntimeError(
            f"git {args[0]} failed (rc={proc.returncode}): {out.strip()[-800:]}")
    return out.strip()


def _git(
    *args: str,
    root: Path | None = None,
    timeout: int = 30,
    check: bool = True,
    stream: bool = False,
) -> str:
    """Run a git command. Raises RuntimeError on failure if check=True.

    On a timeout the WHOLE process group is reaped and `TimeoutExpired` is
    re-raised unchanged, so every existing caller keeps the contract it had.

    `start_new_session=True` detaches the child from this terminal. Checked
    before adopting it rather than after: `commit.gpgsign` is unset, so no
    pinentry prompt exists, and the remote is HTTPS behind the `osxkeychain`
    credential helper, which answers without a tty. Where a credential ever
    did need one, the call would FAIL LOUDLY instead of hanging on a prompt
    nobody can see, which is the better of the 2 failures.

    ★ `stream=True` MAKES THE CHILD WATCHABLE WHILE IT RUNS. ENTRY B195.
    His standing directive is to keep a terminal showing the full current tail
    of any running process. For the commit board -- the longest-running thing in
    this project -- that was UNSATISFIABLE, and the cause is 2 lines here:
    `communicate()` owns both pipes and returns only at exit, so not 1 byte of a
    board is observable until the board is over. Measured 2026-11-14 by driving
    both arms of `scripts/the_board_is_unwatchable_2026-11-14.py` against a
    child printing 10 lines over 3 s: today's mechanism showed **0 of 10** lines
    before exit across 11 watcher wake-ups; a line-buffered reader showed
    **10 of 10**, the first at 0.02 s, with the full text still recoverable.

    ★ WHY A PARAMETER AND NOT A CHANGE TO `_git` ITSELF. There are 24 call
    sites. 23 of them -- branch reads, status probes, rev-list counts -- want
    the captured string and would be harmed by 30 minutes of streamed output.
    The default is False, so **0 of those 23 change behaviour**, which is the
    measurement the additive standard asks of this repair.

    ★ WHAT MUST SURVIVE, AND DOES. The timeout-and-reap block below is
    load-bearing: it reaps the whole process group and SAYS what it abandoned,
    which is the `a swallowed exception is not a record` repair. The streaming
    path enforces the same deadline across its read loop and calls the same
    reaper, rather than inheriting `communicate`'s.
    """
    if stream:
        return _git_streamed(*args, root=root, timeout=timeout, check=check)
    proc = subprocess.Popen(
        ["git", *args],
        cwd=root or repo_root(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        sent = _reap_process_group(proc)
        # A SWALLOWED REAP IS NOT A RECORD. Say what was abandoned and what was
        # done about it, on stderr, before the exception leaves this frame.
        names = ", ".join(signal.Signals(s).name for s in sent) or "none"
        print(
            f"  git {args[0]}: timed out after {timeout}s — reaped the whole "
            f"process group (signals sent: {names}), so no board is left "
            f"running orphaned.",
            file=sys.stderr,
            flush=True,
        )
        raise subprocess.TimeoutExpired(["git", *args], timeout) from None
    if check and proc.returncode != 0:
        stderr = (err or "").strip()
        raise RuntimeError(f"git {args[0]} failed (rc={proc.returncode}): {stderr}")
    return (out or "").strip()


# ── Operational-tracker mirror parity (REPAIR S5) ─────────────────────────
#
# Policy says the two tracker copies are kept in step, but nothing enforced
# it, so it was an unenforced habit. The function below is the DETECTOR: it
# reports whether they agree, which is newer, and how they differ, and it
# never writes. It is retained here as the backstop inside _commit_and_push.
#
# WHICH SIDE WINS is a separate question, and it is now answered: the founder
# ruled on 2026-08-05 that the REPO copy is CANONICAL and the Desktop copy is
# the mirror. That direction is applied by _reconcile_tracker() further down,
# not here. The words "canonical" and "mirror" inside this detector's own
# messages predate that ruling and describe the OLD roles — the detector says
# so on screen rather than quietly printing a stale label.

_TRACKER_DESKTOP = Path.home() / "Desktop" / "CDSFL_Agent_Operational_Plan.md"
_TRACKER_MIRROR_REL = "experimental_notes/CDSFL_Agent_Operational_Plan.md"


def _tracker_warn(lines: list[str]) -> None:
    """Print an unmissable tracker-mirror warning to stderr."""
    # stdout is block-buffered when sv is piped or redirected, stderr is not.
    # Without this flush the warning surfaces detached from the output it
    # refers to — an unmissable warning nobody can place is half a warning.
    sys.stdout.flush()
    bar = "!" * 74
    print(bar, file=sys.stderr)
    print("  OPERATIONAL TRACKER OUT OF SYNC", file=sys.stderr)
    for line in lines:
        print(f"  {line}", file=sys.stderr)
    print("  This detector never copies. sv applies the direction separately:", file=sys.stderr)
    print("  the REPO copy is canonical (founder ruling, 2026-08-05), so a save", file=sys.stderr)
    print(f"  refreshes {_TRACKER_DESKTOP} from it —", file=sys.stderr)
    print("  and REFUSES if the Desktop copy is the newer of the two.", file=sys.stderr)
    print(bar, file=sys.stderr)


def _tracker_diff(
    from_lines: list[str], to_lines: list[str], fromfile: str, tofile: str,
) -> list[str]:
    """Return only the added/removed lines of a unified diff, no headers."""
    return [
        line for line in difflib.unified_diff(
            from_lines, to_lines,
            fromfile=fromfile, tofile=tofile,
            lineterm="", n=0,
        )
        if line[:1] in "+-" and not line.startswith(("+++", "---"))
    ]


def _check_tracker_mirror(root: Path, desktop: Path | None = None) -> bool:
    """Compare the canonical Desktop tracker with the repo mirror.

    Returns True if they are byte-identical (or neither exists, meaning this
    is not a CDSFL working tree). Returns False and prints a LOUD warning
    naming which side is newer and how they differ. Never writes.
    """
    desk = _TRACKER_DESKTOP if desktop is None else desktop
    mirror = root / _TRACKER_MIRROR_REL

    if not desk.exists() and not mirror.exists():
        return True

    if not mirror.exists():
        _tracker_warn([
            f"Repo mirror is MISSING: {mirror}",
            f"Canonical Desktop copy exists: {desk}",
            "The mirror is what survives a machine loss. Nothing is backed up.",
        ])
        return False

    if not desk.exists():
        _tracker_warn([
            f"Canonical Desktop copy is MISSING: {desk}",
            f"Repo mirror exists: {mirror}",
            "The canonical tracker is the first read after compaction.",
        ])
        return False

    try:
        desk_bytes = desk.read_bytes()
    except (PermissionError, OSError) as exc:
        # CONTENT IS UNREADABLE BUT METADATA IS NOT. Measured 2026-08-25: on this
        # machine ~/Desktop denied read() on 2026-08-25 (6 of 6 attempts) while
        # stat() and write() both succeed. Content comparison was the ONE operation
        # unavailable, and both this check and _reconcile_tracker were built on it.
        #
        # Falling back to size gives a determinate answer rather than an unknown one,
        # and it would have caught the real drift this check exists for: on
        # 2026-08-24 the RUNWAY mirror was 326 lines against the repo's 453, which is
        # a large size difference, not a subtle one. Equal size is weaker evidence
        # than equal bytes and is reported as such rather than as parity.
        try:
            desk_size = desk.stat().st_size
        except (PermissionError, OSError):
            _tracker_warn([
                f"Tracker parity NOT MEASURED: {type(exc).__name__} on read AND stat.",
                f"{desk} is present but wholly inaccessible to this process.",
                "The REPO copy is canonical and unaffected. Parity is UNKNOWN.",
            ])
            return True
        try:
            mirror_size = mirror.stat().st_size
        except OSError:
            return True
        if desk_size == mirror_size:
            print("  Tracker mirror: sizes match (content unreadable — weaker than "
                  "byte parity, but consistent with it).")
            return True
        _tracker_warn([
            f"Tracker mirror SIZE MISMATCH: repo {mirror_size} bytes, "
            f"Desktop {desk_size} bytes.",
            "Content could not be compared (read denied); size says they differ.",
            "The REPO copy is canonical (founder ruling 2026-08-06) — refresh the "
            "Desktop copy from it, never the reverse.",
        ])
        return True
    mirror_bytes = mirror.read_bytes()
    if desk_bytes == mirror_bytes:
        print("  Tracker mirror: in sync with the Desktop canonical copy.")
        return True

    desk_mtime = datetime.fromtimestamp(desk.stat().st_mtime)
    mirror_mtime = datetime.fromtimestamp(mirror.stat().st_mtime)
    newer = "Desktop canonical" if desk_mtime >= mirror_mtime else "repo mirror"

    desk_lines = desk_bytes.decode("utf-8", "replace").splitlines()
    mirror_lines = mirror_bytes.decode("utf-8", "replace").splitlines()
    diff = _tracker_diff(
        desk_lines, mirror_lines, "Desktop (canonical)", "repo mirror",
    )
    only_desk = sum(1 for line in diff if line.startswith("-"))
    only_mirror = sum(1 for line in diff if line.startswith("+"))

    detail = [
        f"Desktop canonical: {desk}",
        f"  {len(desk_lines)} lines, {len(desk_bytes)} bytes, modified {desk_mtime:%Y-%m-%d %H:%M:%S}",
        f"Repo mirror:       {mirror}",
        f"  {len(mirror_lines)} lines, {len(mirror_bytes)} bytes, modified {mirror_mtime:%Y-%m-%d %H:%M:%S}",
        f"NEWER BY MTIME: {newer}",
        "  ^ the two labels above are this detector's PRE-RULING names for the",
        "    files. Since 2026-08-05 the REPO copy is canonical and the Desktop",
        "    copy is the mirror. Read them as file locations, not as authority.",
        f"Differing lines: {only_desk} only on Desktop, {only_mirror} only in the mirror.",
    ]
    if diff:
        detail.append("First differing lines:")
        detail.extend(f"    {line}" for line in diff[:10])
        if len(diff) > 10:
            detail.append(f"    ... and {len(diff) - 10} more differing line(s)")
    _tracker_warn(detail)
    return False


def _discover_untracked_in_whitelist(root: Path) -> list[str]:
    """Return repo-relative paths of untracked, non-gitignored files under
    the safe-staging whitelist.

    Uses ``git ls-files --others --exclude-standard`` so global gitignore,
    repo .gitignore, and .git/info/exclude are all honoured automatically.
    The whitelist adds defense-in-depth against stray top-level or dotfile
    content that is not gitignored but shouldn't be swept into an sv commit.
    """
    out = _git("ls-files", "--others", "--exclude-standard", root=root)
    if not out:
        return []
    return [
        line for line in out.splitlines()
        if line and any(line.startswith(d) for d in _SAFE_STAGING_DIRS)
    ]


def _extract_paths_from_message(message: str) -> list[str]:
    """Extract file paths mentioned in a commit message.

    Only paths rooted at a whitelisted directory with a file extension are
    returned; bare filenames, shell commands, and prose are ignored. Paths
    are deduplicated in first-seen order. Trailing ``:<digits>`` line-number
    suffixes are stripped.
    """
    found: list[str] = []
    seen: set[str] = set()
    for m in _MESSAGE_PATH_RE.finditer(message):
        path = re.sub(r":\d+$", "", m.group(1))
        if path not in seen:
            seen.add(path)
            found.append(path)
    return found


def _validate_message_paths(
    message: str,
    staged: set[str],
    root: Path,
) -> list[str]:
    """Return paths the commit message names that are neither staged nor
    already tracked.

    A path that is staged (present in ``git diff --cached --name-only``)
    passes. A path that is tracked but unchanged also passes — this is a
    legitimate prose reference to an existing file. Only paths that are
    *both* unstaged *and* absent from the repo fail, which is exactly the
    defect class that produced commit f29d0e9 on 2026-04-15.
    """
    missing: list[str] = []
    for path in _extract_paths_from_message(message):
        if path in staged:
            continue
        tracked = _git("ls-files", "--", path, root=root, check=False)
        if not tracked:
            missing.append(path)
    return missing


def _commit_and_push(
    message: str,
    push: bool = False,
    root: Path | None = None,
    auto_stage: bool = True,
    validate_message: bool = True,
) -> bool:
    """Stage sv-related files, commit, optionally push.

    Returns True if a commit was created, False if nothing to commit.
    Runs as a single function call — if launched via subprocess from CC,
    the entire commit+push completes even if the conversation compacts.

    auto_stage: if True, discover untracked files under whitelisted project
        directories (see ``_SAFE_STAGING_DIRS``) and stage them. Defaults on
        because silent exclusion of untracked files is the defect this fix
        addresses. Pass False to require manual pre-staging.
    validate_message: if True, abort before commit if the message names a
        path that is neither staged nor tracked. Defaults on.
    """
    root = root or repo_root()

    # 0a. WORKING BRANCH GUARD (2026-08-15). Founder ruling: main is the only
    #     branch that gets updated, unless there is a stated reason to open a
    #     new experimental branch.
    #
    #     This exists because the ruling was made once and then silently
    #     decayed. A milestone merge to main was made on 28 July 2026, and work
    #     continued on exp39-experimental from 19:11 that same evening, for a
    #     further 107 commits over 18 days. Nothing was lost — main was brought
    #     current on 15 August and every path was verified against it — but for
    #     that fortnight the public repository showed a project 16 days stale
    #     while the real work sat on a branch nobody outside would think to read.
    #
    #     The cause was mechanical: this function pushes to whatever branch is
    #     checked out and had no concept of main. An agreement nobody wired into
    #     the tooling is an agreement that lasts until the next distraction.
    #
    #     WARNS, never aborts. A deliberate experimental branch is legitimate;
    #     drifting onto one by accident is not. The distinction is whether
    #     anyone noticed, so this makes it impossible not to.
    try:
        _branch = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=str(root), capture_output=True, text=True, timeout=10,
        ).stdout.strip()
        if _branch and _branch != "main":
            print()
            print("=" * 74)
            print(f"  NOT ON main — committing to '{_branch}'")
            print("  Founder ruling: main is the only branch that gets updated,")
            print("  unless there is a stated reason to open an experimental branch.")
            print("  If this branch is deliberate, carry on. If it is drift, stop:")
            print("      git checkout main")
            print("  Drift is what left main 16 days stale in August 2026.")
            print("=" * 74)
            print()
    except (OSError, subprocess.SubprocessError):
        pass  # never let the guard block a save

    # 0. Operational-tracker mirror parity, BEFORE staging (REPAIR S5).
    #    Warn only, never copy. Gated on this being the real CDSFL working
    #    tree — the tracker policy names those two specific files, so the
    #    comparison is meaningless in a synthetic repo. In every real sv run
    #    main() passes root=repo_root(), so this always fires.
    #    It WARNS; it must never abort a commit, so an unreadable file is
    #    itself reported rather than raised.
    if root.resolve() == repo_root().resolve():
        try:
            _check_tracker_mirror(root)
        except OSError as err:
            _tracker_warn([f"Mirror comparison could not run: {err}"])

    # 1. Stage core sv outputs
    for path in ("resources/ONBOARDING.md", "resources/RECOVERY.md", "docs/CURRENT_STATE.md"):
        if (root / path).exists():
            _git("add", path, root=root)

    # 2. Stage all modifications to already-tracked files
    _git("add", "-u", root=root)

    # 3. Stage untracked files under whitelisted project directories.
    #    Honours .gitignore via ``git ls-files --others --exclude-standard``
    #    and further restricts to _SAFE_STAGING_DIRS as defense-in-depth.
    if auto_stage:
        untracked = _discover_untracked_in_whitelist(root)
        if untracked:
            print(f"  Auto-staging {len(untracked)} untracked file(s) under whitelist:")
            for rel in untracked:
                _git("add", "--", rel, root=root, check=False)
                print(f"    + {rel}")

    # 4. Check what's staged
    staged = _git("diff", "--cached", "--name-only", root=root)
    if not staged.strip():
        return False

    # 5. Safety check — unstage anything sensitive
    for f in staged.splitlines():
        f = f.strip()
        if any(s in f.lower() for s in _SENSITIVE_PATTERNS):
            _git("reset", "HEAD", "--", f, root=root)
            print(f"  WARNING: Unstaged sensitive file: {f}")

    # Re-check after unstaging
    staged = _git("diff", "--cached", "--name-only", root=root)
    if not staged.strip():
        return False

    staged_set = set(staged.splitlines())
    n_files = len(staged_set)

    # 6. Validate that every path named in the commit message is either
    #    staged or already tracked. Closes the defect class of commits
    #    whose message references files absent from the tree (f29d0e9).
    if validate_message:
        missing = _validate_message_paths(message, staged_set, root)
        if missing:
            joined = "\n    ".join(missing)
            raise RuntimeError(
                "Commit message references paths that are neither staged "
                "nor tracked:\n    " + joined
                + "\n  Stage them, remove them from the message, or pass "
                "--no-validate-message to override."
            )

    # 7. Onboarding-script wiring sanity check.
    #    cdsfl_onboard.py reads project prose from ONBOARDING.md and the
    #    MC reference from REPRODUCING.md at runtime. If either file has
    #    drifted out of sync (missing SV markers, missing canonical
    #    section headings), the --dry-run fails and we abort before
    #    committing so the defect does not land in origin.
    onboard_script = root / "scripts" / "cdsfl_onboard.py"
    if onboard_script.exists():
        try:
            dry = subprocess.run(
                [sys.executable, str(onboard_script), "--dry-run"],
                capture_output=True,
                text=True,
                cwd=str(root),
                timeout=30,
            )
        except (subprocess.TimeoutExpired, OSError) as err:
            raise RuntimeError(
                f"cdsfl_onboard.py --dry-run could not be executed: {err}. "
                "Fix the script or pass --skip-onboard-check to override."
            ) from err
        if dry.returncode != 0:
            raise RuntimeError(
                "cdsfl_onboard.py --dry-run FAILED — aborting commit.\n"
                f"stderr:\n{dry.stderr.strip()}\n"
                "Canonical-doc wiring has drifted. Repair ONBOARDING.md / "
                "REPRODUCING.md before committing."
            )

    # 8. Commit
    trailer = _co_author_trailer()
    if trailer is None:
        full_msg = message
        print("  NOTE: no AI co-author trailer — sv was not run from a Claude Code session.")
    else:
        full_msg = _append_co_author(message, trailer)
        print(f"  {trailer}")
        if not (os.environ.get("CDSFL_SV_CO_AUTHOR", "").strip()
                or os.environ.get("ANTHROPIC_MODEL", "").strip()):
            print("         (no model version recorded — this environment exposes "
                  "none; set ANTHROPIC_MODEL or CDSFL_SV_CO_AUTHOR)")
    #: ★ THE 1 CALL SITE THAT STREAMS, AND THE ONLY ONE. ENTRY B195.
    #: `git commit` runs the pre-commit hook, so the board's whole output
    #: arrives through this child -- about 29 minutes of it, and until now not 1
    #: byte was observable until it ended. His standing directive is to keep a
    #: terminal showing the full current tail of any running process, and this
    #: is the call that made that unsatisfiable.
    #:
    #: THE OTHER 23 `_git` CALLS ARE UNTOUCHED: `stream` defaults to False, and
    #: `bench/tests/test_the_commit_board_can_be_watched_2026-11-17.py` holds
    #: that default executably rather than in prose. Both arms were driven
    #: against real git and return the SAME string, and the timeout-and-reap
    #: block bites on both. 5 of 5 mutations turn that guard red
    #: (`scripts/the_watchable_board_mutations_2026-11-17.py`).
    _git("commit", "-m", full_msg, root=root, timeout=commit_timeout(root),
         stream=True)

    new_hash = _git("log", "--oneline", "-1", root=root)
    print(f"  Committed: {new_hash} ({n_files} files)")

    # 9. Push
    if push:
        branch = _git("branch", "--show-current", root=root)
        _git("push", "origin", branch, root=root, timeout=120)
        print(f"  Pushed to origin/{branch}")
        # Do not take the push command's exit code as the answer. Measure.
        _print_sync_verdict(_verify_remote_sync(root))

    return True



def _print_suite_citation(root) -> None:
    """Print the last full-suite measurement as a citable sentence. Never raises.

    The sentence comes from `scripts/suite_record.py`, which holds the commit,
    the counts, the exit code, the wall clock and the exact pytest command. sv
    does not re-run the suite: a save is a save, not a health check, and the
    2026-09-19 save that re-ran it took 23 minutes to produce a number that was
    already true at the previous commit.

    The staleness line is printed beside it rather than hidden, because a record
    taken 6 commits ago is still a fact about a tree that has since moved, and
    the reader is entitled to see how far.
    """
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import suite_record                                        # noqa: PLC0415
        is_stale, why = suite_record.stale()
        print(f"  Suite: {suite_record.cite()}")
        print(f"         Record currency: {'STALE — ' if is_stale else 'current — '}{why}")
    except Exception as exc:                                       # noqa: BLE001
        print(f"  Suite: citation UNAVAILABLE ({type(exc).__name__}: {exc}). "
              "That is a failed lookup, NOT a statement about the suite.")


def _run_postcondition_gate(root, *, push: bool) -> int:
    """Re-take every reading sv printed, and let it DECIDE. Returns 1 on failure.

    FOUNDER, 2026-09-20: *"Can't you devise a permanent, definitive fix so it
    can do exactly as it was originally intended to do, and so that you don't
    need to keep hand implementing corrections after it runs?"*

    7 of the 13 repairs this script has needed since 2026-08-01 share 1 shape:
    a reading was taken, printed, and then not acted on, so the exit code said
    the save succeeded while the printed text said otherwise. `scripts/
    sv_repair_rate_2026-09-20.py` produces that count and lists every subject.

    The gate runs AFTER the commit is in the object store, so a failure here
    cannot cost work. What it withdraws is the claim that the save did what it
    reports.
    """
    print()
    results = sv_postconditions.check_all(root, pushed=push)
    print(sv_postconditions.report(results))
    failed = [getattr(r, "name", repr(r)) for r in results if r.failed]
    #: ★ OPTION 1 OF B29, on his ruling of 2026-10-29. The outcome is RECORDED
    #: here rather than inferred later by `_check_memory_updated`, which is the
    #: whole substance of the option: it replaces an inference with a committed
    #: fact. Recorded on success as well as on failure, because a record that
    #: only ever says "failed" cannot distinguish a clean save from an
    #: unrecorded one.
    sha = _git("rev-parse", "HEAD", root=root, check=False).strip()
    if sha:
        where = record_sv_completion(root, sha, clean=not failed, failed=failed)
        if where is not None:
            print(f"  sv completion recorded: {sha[:7]} "
                  f"{'clean' if not failed else 'FAILED ' + ', '.join(failed)}"
                  f" -> {where.relative_to(root)}")
    return 1 if failed else 0


def _print_final_state(root, push: bool) -> None:
    """The ONE block that describes the state sv actually finished in.

    Everything printed before the commit is a pre-commit reading. This runs
    after the commit and, if requested, after the push, and it re-measures
    rather than restating. Never raises: sv has already succeeded by the time
    this runs, and a traceback here would turn a completed save into a failure.
    """
    bar = "=" * 74
    try:
        head = _git("log", "--oneline", "-1", root=root, check=False) or "unknown"
        branch = _git("branch", "--show-current", root=root, check=False) or "unknown"
        dirty = _git("status", "--porcelain", root=root, check=False)
    except (subprocess.SubprocessError, OSError):
        head, branch, dirty = "unknown", "unknown", ""
    print(bar)
    print("  SV COMPLETE — state AFTER the save, re-measured:")
    print(f"    Commit:       {head}")
    print(f"    Branch:       {branch}")
    print(f"    Working tree: {'clean' if not dirty else 'DIRTY (' + str(len(dirty.splitlines())) + ' path(s) still uncommitted)'}")
    if not push:
        print("    Remote:       NOT PUSHED (no --push). Local is ahead of the remote.")
        print(bar)
        return
    try:
        sy = _verify_remote_sync(root)
    except Exception as exc:
        print(f"    Remote:       NOT VERIFIED ({type(exc).__name__}) — this is a "
              "failed measurement, not evidence the push worked.")
        print(bar)
        return
    if sy["error"] and sy["upstream_ahead"] is None:
        print(f"    Remote:       NOT VERIFIED — {sy['error']}")
        print("                  A failed check is NOT evidence the push worked.")
    elif sy["in_sync"]:
        print(f"    Remote:       origin/{sy['branch']} == HEAD. Fully in sync.")
    else:
        print(f"    Remote:       NOT IN SYNC — origin/{sy['branch']} is "
              f"{sy['upstream_ahead']} behind, {sy['upstream_behind']} ahead.")
    if sy.get("main_behind"):
        print(f"    PUBLIC main:  {sy['main_behind']} COMMITS BEHIND this branch. "
              "The public repository does NOT show this work.")
    print(bar)


def _sync_sentence(root, gs, pushed: bool) -> str:
    """The summary's one sentence about sync, MEASURED after the push."""
    try:
        sy = _verify_remote_sync(root)
    except Exception as exc:  # never raise: sv has already succeeded by now
        return (f"Branch: {gs['branch']}. Pushed: {'yes' if pushed else 'no'}. "
                f"Post-push sync NOT VERIFIED ({type(exc).__name__}).")
    head = f"Branch: {sy['branch'] or gs['branch']}. Pushed: {'yes' if pushed else 'no'}."
    if sy["error"] and sy["upstream_ahead"] is None:
        body = f" Remote sync NOT VERIFIED: {sy['error']}."
    elif sy["in_sync"]:
        body = f" Remote AFTER this sv: origin/{sy['branch']} == HEAD, fully in sync."
    else:
        body = (f" Remote AFTER this sv: NOT in sync -- origin/{sy['branch']} is "
                f"{sy['upstream_ahead']} behind, {sy['upstream_behind']} ahead.")
    if sy.get("main_behind"):
        body += f" Public main is {sy['main_behind']} commits behind this branch."
    return head + body


def _verify_remote_sync(root) -> dict:
    """Re-MEASURE local vs remote after a push. Never raises.

    FOUNDER INSTRUCTION 2026-08-26, verbatim: "a push/commit should cause both
    local and remote to be *fully* in sync. Surely that is the point of the
    entire exercise? Whatever you are doing that might be preventing this, you
    should fix it." And: sv must complete with "zero errors and zero ambiguity
    about the completed sv state".

    THE DEFECT THIS REPLACES. The session summary said "Remote before this sv:
    <N ahead>" and "Pushed: yes", and stopped. Both statements were true and
    neither answered the only question being asked, because the before-state
    plus a boolean is not an after-state -- a push that silently pushed nothing,
    or pushed a branch nobody reads, produced the same two lines as a push that
    worked. The remedy is not better wording. It is to measure again afterwards.

    Returns keys: branch, upstream_ahead, upstream_behind, in_sync,
    main_behind (how far public main trails this branch), error.
    """
    out = {"branch": "", "upstream_ahead": None, "upstream_behind": None,
           "in_sync": False, "main_behind": None, "error": ""}
    try:
        out["branch"] = _git("branch", "--show-current", root=root, check=False) or ""
        b = out["branch"]
        if not b:
            out["error"] = "detached HEAD: no branch to compare"
            return out
        # Refresh the remote-tracking refs, or the counts describe a stale view.
        _git("fetch", "origin", "--quiet", root=root, check=False, timeout=60)
        ref = f"origin/{b}"
        exists = _git("rev-parse", "--verify", "--quiet", ref, root=root, check=False)
        if not exists:
            out["error"] = f"{ref} does not exist: this branch has never been pushed"
        else:
            a = _git("rev-list", "--count", f"{ref}..HEAD", root=root, check=False)
            d = _git("rev-list", "--count", f"HEAD..{ref}", root=root, check=False)
            out["upstream_ahead"] = int(a) if a.isdigit() else None
            out["upstream_behind"] = int(d) if d.isdigit() else None
            out["in_sync"] = out["upstream_ahead"] == 0 and out["upstream_behind"] == 0
        if b != "main":
            m = _git("rev-list", "--count", "origin/main..HEAD", root=root, check=False)
            out["main_behind"] = int(m) if m.isdigit() else None
    except (subprocess.SubprocessError, OSError, ValueError) as exc:
        out["error"] = f"{type(exc).__name__}: {exc}"
    return out


def _print_sync_verdict(sync: dict) -> None:
    """One unambiguous line about where the work now is. Loud when it is not
    where the founder expects it."""
    print()
    print("=" * 74)
    if sync["error"] and sync["upstream_ahead"] is None:
        print(f"  REMOTE SYNC: NOT VERIFIED -- {sync['error']}")
        print("  This is a failed measurement, NOT evidence that the push worked.")
    elif sync["in_sync"]:
        print(f"  REMOTE SYNC: origin/{sync['branch']} == local HEAD. Fully in sync.")
    else:
        print(f"  REMOTE SYNC: NOT IN SYNC -- origin/{sync['branch']} is "
              f"{sync['upstream_ahead']} behind and {sync['upstream_behind']} ahead "
              "of local HEAD.")
    if sync.get("main_behind"):
        print(f"  PUBLIC main IS {sync['main_behind']} COMMITS BEHIND this branch.")
        print(f"  Pushing '{sync['branch']}' does NOT update main. Anyone reading the")
        print("  public repository sees main, not this branch. Merge to update it.")
    elif sync["branch"] and sync["branch"] != "main":
        print(f"  Public main is level with this branch.")
    print("=" * 74)
    print()


# ── Open Brain session capture (REPAIR S3) ────────────────────────────────
#
# The sv spec in ~/.claude/CLAUDE.md and resources/ONBOARDING.md both name
# "Open Brain session summary" FIRST, and this script contained no Open Brain
# code of any kind — which is why the store's last session_summary was
# 2026-08-02 while substantial sessions ran on 08-04 and 08-05.
#
# Canonical install: /Users/georgejackson/Developer_Projects/OpenBrain/ (pip
# editable). Invoked as `<this python> -m open_brain.cli`, which resolves via
# the editable install — deliberately NO PYTHONPATH, so it cannot be captured
# by the stale fork at Project_Genesis/open_brain/.
#
# It must never break sv: capture failure is loud, not fatal.

_OPEN_BRAIN_PROJECT = "CDSFL"
_OPEN_BRAIN_TIMEOUT = 180


def _open_brain_command(summary: str) -> list[str]:
    """Build the Open Brain capture command.

    ``--project`` is set explicitly: rows written without it are invisible to
    the project filter.
    """
    return [
        sys.executable, "-m", "open_brain.cli", "capture",
        "--agent", "cc",
        "--type", "session_summary",
        "--project", _OPEN_BRAIN_PROJECT,
        summary,
    ]


def _open_brain_warn(reason: str, summary: str) -> None:
    """Print an unmissable warning that the Open Brain capture did NOT land."""
    bar = "!" * 74
    print(bar, file=sys.stderr)
    print("  OPEN BRAIN CAPTURE FAILED — THE COMMIT LANDED, THE MEMORY DID NOT.", file=sys.stderr)
    print("  Open Brain is now BEHIND this commit. Recovery from the store alone", file=sys.stderr)
    print("  will not see this session.", file=sys.stderr)
    print(f"  Reason: {reason}", file=sys.stderr)
    print("  Capture it by hand with:", file=sys.stderr)
    print(
        "    python3 -m open_brain.cli capture --agent cc --type session_summary "
        f"--project {_OPEN_BRAIN_PROJECT} \\", file=sys.stderr,
    )
    print(f"      {summary!r}", file=sys.stderr)
    print(bar, file=sys.stderr)


def _open_brain_capture(
    summary: str,
    root: Path,
    timeout: int = _OPEN_BRAIN_TIMEOUT,
    runner=subprocess.run,
) -> bool:
    """Capture one session summary to Open Brain. Returns True on success.

    Never raises: sv has already committed and pushed by the time this runs,
    and a memory-store outage must not turn a good commit into a traceback.
    Every failure path prints the loud warning above — there is no silent skip.
    """
    cmd = _open_brain_command(summary)
    try:
        result = runner(
            cmd, capture_output=True, text=True, timeout=timeout, cwd=str(root),
        )
    except Exception as err:  # noqa: BLE001 — deliberately total; see docstring
        _open_brain_warn(f"{type(err).__name__}: {err}", summary)
        return False

    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "").strip()
        _open_brain_warn(
            f"`open_brain.cli capture` exited {result.returncode}: {detail[:400]}",
            summary,
        )
        return False

    stored = (result.stdout or "").strip()
    print(f"  Open Brain: session summary captured (project={_OPEN_BRAIN_PROJECT}). {stored}")
    return True


def _open_brain_summary(
    message: str,
    gs: dict,
    tests: int | None,
    exp: dict | None,
    root: Path,
    pushed: bool,
) -> str:
    """Build the session-summary text from state sv has already measured.

    Runs AFTER the commit and push have landed, so it must not be able to
    raise: a git hiccup here would produce a traceback and a non-zero exit for
    a state save that actually succeeded.
    """
    try:
        head = _git("log", "--oneline", "-1", root=root, check=False)
    except (subprocess.SubprocessError, OSError):
        head = ""
    parts = [
        f"CDSFL sv {timestamp_now()}. {message.splitlines()[0] if message else ''}".strip(),
        f"Commit: {head}." if head else "Commit: unknown.",
        _sync_sentence(root, gs, pushed),
        f"Tests collected: {tests if tests else 'unknown'} "
        "(collection count, NOT a pass count).",
    ]
    if exp:
        parts.append(
            f"Latest experiment: {exp['name']} (#{exp['number']}) {exp['status']}, "
            f"{exp.get('total_rounds', 0)} rounds, gamma {exp.get('gamma', 0.0):.3f}."
        )
    else:
        parts.append("Latest experiment: none found in bench/logs/.")
    return " ".join(parts)


# ── Save-completeness pre-flight (founder rulings 3, 4 and 7, 2026-08-05) ─
#
# RULING 4, verbatim: "Refuse and print an alert if the task is not fully
# completed. Why these things are slipping through the net to begin with is
# genuinely mysterious. If an alert is sounded, presumably this would present
# us with an opportunity to look at why and fix it?"
#
# The second sentence is the important half. An alert that only says
# "something is missing" wastes the opportunity. Every check below therefore
# reports four things — what was checked, what it expected, what it actually
# observed, and where to look — plus the flag that overrides it when the
# omission is deliberate. A check that cannot be performed does NOT pass:
# unverified and verified-complete are different states and are reported as
# different states.
#
# The checks run only on a real committing run (and on --check-save, which is
# the rehearsal). A dry run performs none of them, because a dry run cannot
# produce the incomplete save they exist to prevent.

_MEMORY_DIR = (
    Path.home() / ".claude" / "projects"
    / "-Users-georgejackson-Developer-Projects" / "memory"
)
_MEMORY_INDEX_NAME = "MEMORY.md"

# The loader reads at most this many CHARACTERS of the index. Past it the
# newest entries — the ones a recovering session needs most — are dropped
# with no error anywhere. Characters, not bytes: this file is full of ★, γ
# and em-dashes, and conflating the two units would itself be a silent
# wrong answer.
_MEMORY_INDEX_LIMIT_CHARS = 25_000

# THE SECOND TRUNCATION TRIGGER, added 2026-09-01. The loader truncates on
# EITHER of two conditions and this file guarded only one of them, so a save
# could pass every check while the index was being cut on line count. Both
# constants are read out of the installed binary rather than assumed:
#
#   $ python3 -c "...re.finditer(rb'PRe=\\d+', data)..."   -> PRe=25000
#   $ python3 -c "...re.finditer(rb'fie=\\d+', data)..."   -> fie=200
#   /opt/homebrew/lib/node_modules/@anthropic-ai/claude-code/bin/claude.exe
#   v2.1.220, re-confirmed 2026-09-01 (first extracted in the 2026-08-05
#   recovery-resource audit, same values).
#
# The enforcing function is:
#   function Rtr(e,t="index"){let{trimmed:r,lineCount:n,byteCount:o}=EDt(e),
#                             i=n>fie, s=o>PRe; ...}
#   function EDt(e){let t=e.trim();
#                   return{trimmed:t,lineCount:au(t,'\\n')+1,byteCount:t.length}}
#
# Two details of EDt are load-bearing and were both measured wrongly here
# before: it TRIMS first, and `t.length` is the JavaScript UTF-16 length, not
# UTF-8 bytes and not Python code points. Those three units differ on this
# file — 24,451 UTF-8 bytes against 24,040 code points — so a guard written in
# bytes fires roughly 400 characters early, and one written in code points
# agrees with the loader only while the index stays free of astral characters
# (an emoji in a memory title would silently break the equivalence).
_MEMORY_INDEX_LIMIT_LINES = 200
#: The shape both index-writing mechanisms use for their timestamped backup.
#: Declared once so the ORPHAN SCAN can recognise one. Until 2026-10-29 it could
#: not: `on_disk` subtracted only `MEMORY.md`, so each backup was reported as a
#: memory that "appears nowhere in the index" -- 3 of the 12 orphans on that date
#: were backups, and `group_dated_index_entries` adds another on every run that
#: merges, so the report would have degraded steadily as the mechanism worked.
#: A backup is a copy of the index, not a memory, and cannot be pointed at.
_MEMORY_BACKUP_PREFIX = "MEMORY.backup-"

#: ★ RAISED 0.95 -> 0.98 ON HIS RULING OF 2026-11-08, decision 28 option 1:
#: *"Raise the character limit and leave each retirement judgement to you as it
#: arises."* It buys 750 characters, about 2 index entries at the measured
#: median.
#:
#: AND THE LIMIT HE NAMED IS NOT THE ONE THAT MOVED, WHICH HE NEEDS TO KNOW.
#: The entry told him the limit is "a loader budget rather than a physical
#: constraint". `_MEMORY_INDEX_LIMIT_CHARS` is neither ours nor a preference:
#: it is read out of the installed binary that enforces it, and re-extracted
#: 2026-11-08 from v2.1.220 at `/opt/homebrew/lib/node_modules/@anthropic-ai/
#: claude-code/bin/claude.exe` it is STILL `PRe=25000`, with `fie=200` and the
#: enforcing function `Rtr` both unchanged. Raising OUR constant above the
#: loader's would not enlarge the index; it would let the loader TRUNCATE it
#: silently, which is the failure the constant exists to prevent. So the only
#: limit that is ours is this reserve, and that is what the ruling moved.
#:
#: THE RESERVE IS ONLY SAFE TO SHRINK BECAUSE THE RUNWAY REPORT IS NOW HONEST.
#: `headroom` measured against the LOADER's limit while the save refuses at this
#: fraction of it, so every runway figure overstated by exactly the reserve --
#: 1,326 characters and room for 11 entries reported where 76 characters and 0
#: remained. Shrinking the reserve without fixing that would have made a thin
#: margin invisible as well as thin. The 2 changes are deliberately in 1 commit.
_MEMORY_INDEX_REFUSE_FRACTION = 0.98
_MEMORY_ENTRY_ONE_LINE_CHARS = 150

# Canonical Open Brain install. Named explicitly because a stale fork of the
# same package exists elsewhere on this machine, and an import that resolves
# to it writes session summaries into the wrong store while reporting success.
_OPEN_BRAIN_ROOT = Path.home() / "Developer_Projects" / "OpenBrain"

_PREFLIGHT_TIMEOUT = 30

_FLAG_ALLOW_INCOMPLETE = "--allow-incomplete-save"
_FLAG_OVERWRITE_DESKTOP = "--overwrite-newer-desktop-tracker"

# THE BLIND SPOT, 2026-09-01. This pattern required the "[" to follow the
# bullet directly, so every entry written as `- **[Title](file.md)**` was not an
# entry at all as far as this audit was concerned. Measured on the live index:
# 15 of 132 entries invisible (11.4%, Wilson [7.0%, 17.9%]) -- and ALL 15 were
# over the 150-character one-line rule, carrying 4,050 characters of excess
# against 1,135 in the 117 entries the audit could see. The check built to
# catch over-long entries was blind to the longest ones in the file, which were
# also the newest, because bold is what a session note reaches for to mark
# itself important. Entry counts, the median, headroom-in-entries and the
# over-long report were all computed off the smaller set.
_MEMORY_ENTRY_RE = re.compile(r"^\s*[-*]\s+\*{0,2}\[([^\]]+)\]\(([^)]+)\)")

# THE BLIND SPOT RECURRED IN A SECOND FORM, 2026-10-01. The 2026-09-01 repair
# above taught the audit about `- **[Title](file.md)**`, and a GROUPED line --
# `- **1 Oct 2026** — [A](a.md) gloss; [B](b.md) gloss` -- still matched
# nothing, because `.match()` requires the link to follow the bullet directly.
# Measured on the live index: 22 of 161 pointers invisible (13.6646%, Wilson
# [9.2001%, 19.8226%]), across 5 lines. THREE holes, not the one visible
# symptom:
#
#   1. Those 22 .md files were reported as ORPHANS -- "name appears in the
#      index text, but not as an entry" -- which is the warning the founder
#      asked about. Cosmetic.
#   2. `audit.broken` could not see them, so a grouped line could point at a
#      DELETED memory file and this audit would say nothing. Not cosmetic.
#   3. `audit.over_long` could not see them either, so a grouped line could
#      carry unbounded prose and evade the rule that REFUSES the save.
#
# THE UNIT IS THE POINTER, NOT THE LINE, and that choice is what makes the fix
# non-harmful rather than blocking. All 5 grouped lines run 159 to 655
# characters, so charging the whole line to each pointer would put 5 of 5 over
# the 150-character rule and refuse EVERY future save -- forcing the lines
# apart at a cost in lines the index does not have. Charging each pointer its
# own span gives 22 of 22 under the limit, longest 137. That is also the more
# faithful reading of the rule's own stated purpose below: what is limited is
# how much prose a POINTER carries, since detail belongs in the file it points
# at. A bloated pointer on a grouped line still fails, which is what keeps this
# a guard rather than an exemption.
_MEMORY_BULLET_RE = re.compile(r"^\s*[-*]\s+")
_MEMORY_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


#: ★ AN INTERIOR BOLD SUB-HEADING IS SHARED TEXT, AND CHARGING IT TO THE POINTER
#: IN FRONT OF IT IS THE SAME ERROR `_memory_index_group_preamble` BELOW ALREADY
#: RECORDS -- "charging shared text to one pointer makes the longest pointer an
#: artefact of where it sits in the line." That fix covered a heading at the
#: START of a line. The Feedback grouper also merges groups so that a heading
#: lands in the MIDDLE, and that case was never covered.
#:
#: MEASURED 2026-11-12, on the save this closed. The entry "3 failed predicates
#: means STOP" was charged 186 characters, of which its own link and hook are
#: 143 and the remaining 43 are `· **MY INSTRUMENTS ARE THE WEAK POINT.** ·`, a
#: heading shared by the 38 pointers that follow it. 15 other entries on that
#: line were genuinely over and were shortened; this 1 was an artefact, and the
#: only way to shorten it enough would have been to DELETE its hook, losing
#: information to satisfy a measure that was wrong.
#:
#: SPLITTING THE LINE DOES NOT WORK AND THAT WAS TRIED FIRST. The grouper owns
#: the line: it re-merges separate lines that share a heading, so a split is
#: undone on the next save. Proven by running the grouper on a copy of the
#: index, which reported 0 merges only because the split had ALREADY been undone.
#:
#: THE HEADING IS NOT CHARGED TO NOBODY, which the docstring below names as the
#: other error: `_memory_index_interior_headings` returns each one and the audit
#: holds it to the same limit in its own right.
#: ★ NO UPPER BOUND, and the first version had one. `{4,120}` let a heading
#: LONGER than the limit escape the pattern entirely, so it was measured by
#: nothing -- the exact opposite error the preamble note names. Caught by
#: `test_an_over_long_interior_heading_IS_caught`, which is why that test
#: exists. `[^*\n]` cannot cross another `**`, so the bound bought nothing.
_MEMORY_INTERIOR_HEADING = re.compile(r"\*\*[^*\n]{4,}\*\*")
_MEMORY_INTERIOR_HEADING_TAIL = re.compile(
    r"(?:\s*·)?\s*\*\*[^*\n]{4,}\*\*\s*(?:·\s*)?$")


def _memory_index_interior_headings(line: str) -> list[tuple[str, int]]:
    """Bold sub-headings that sit INSIDE a merged line, with their own lengths.

    The first heading on a bulleted line is the line's own preamble and is
    measured by `_memory_index_group_preamble`; only the later ones are returned
    here, so no heading is measured twice and none is measured by nothing.
    """
    if not _MEMORY_BULLET_RE.match(line):
        return []
    first_link = _MEMORY_LINK_RE.search(line)
    if first_link is None:
        return []
    out: list[tuple[str, int]] = []
    for m in _MEMORY_INTERIOR_HEADING.finditer(line):
        if m.start() < first_link.start():
            continue                 # the line's own preamble, measured there
        out.append((m.group(0).strip("* "), len(m.group(0))))
    return out


def _memory_index_pointers(line: str) -> list[tuple[str, str, int]]:
    """Every pointer on one index line, with the length the one-line rule charges.

    A single pointer opening its own line is charged the whole line, exactly as
    before this function existed, so no previously-seen entry changes length.
    """
    if not _MEMORY_BULLET_RE.match(line):
        return []
    links = list(_MEMORY_LINK_RE.finditer(line))
    if not links:
        return []
    if len(links) == 1 and _MEMORY_ENTRY_RE.match(line):
        m = links[0]
        return [(m.group(1), m.group(2), len(line))]
    bounds = [m.start() for m in links] + [len(line)]
    out: list[tuple[str, str, int]] = []
    for i, m in enumerate(links):
        seg = line[bounds[i]:bounds[i + 1]].rstrip(" ;,")
        #: Shared heading text belongs to no single pointer. See the note above.
        seg = _MEMORY_INTERIOR_HEADING_TAIL.sub("", seg).rstrip(" ;,·").rstrip()
        out.append((m.group(1), m.group(2), len(seg)))
    return out


def _memory_index_group_preamble(line: str) -> tuple[str, int] | None:
    """The shared preamble of a grouped line -- `- **Late Aug 2026 sessions** - `.

    MEASURED AS ITS OWN ITEM, and the first version of this fix got it wrong.
    That version charged the whole preamble to the FIRST pointer, which put
    `31st` at 156 characters -- 125 of its own prose plus 31 of a date heading
    shared by 4 pointers -- and so would have refused the save over text that
    pointer does not own. Charging shared text to one pointer makes the longest
    pointer an artefact of where it sits in the line.

    Charging it to NOBODY is the other error: a line could then grow an
    unbounded preamble measured by nothing, which is the hole this fix exists
    to close. So the preamble is held to the same limit in its own right.
    """
    if not _MEMORY_BULLET_RE.match(line):
        return None
    links = list(_MEMORY_LINK_RE.finditer(line))
    if len(links) < 2 and (not links or _MEMORY_ENTRY_RE.match(line)):
        return None
    if not links:
        return None
    pre = line[:links[0].start()].rstrip(" -—:;,")
    label = pre.lstrip("-*# ").strip("* ")
    return (label or "(unlabelled group)", len(pre))


@dataclass
class _Check:
    """One completeness check and the evidence behind its verdict."""

    name: str
    passed: bool
    why: str
    expected: str
    observed: str
    look_at: str = ""
    override: str = _FLAG_ALLOW_INCOMPLETE
    # Any file this check WROTE while running, or "" if it wrote nothing. The
    # alert reports what actually happened rather than asserting that nothing
    # did: the tracker reconciliation (ruling 3) can legitimately refresh the
    # Desktop mirror in the same pre-flight that a later check then refuses.
    wrote: str = ""


@dataclass
class _MemoryIndexAudit:
    """Read-only audit of the persistent-memory index (RULING 7)."""

    path: Path
    error: str = ""
    chars: int = 0
    lines: int = 0
    byte_len: int = 0
    entries: list[tuple[str, str, int]] = field(default_factory=list)
    broken: list[str] = field(default_factory=list)
    orphans_unmentioned: list[str] = field(default_factory=list)
    orphans_mentioned: list[str] = field(default_factory=list)
    over_long: list[tuple[int, str]] = field(default_factory=list)
    # Kept SEPARATE from over_long on purpose. A preamble is not an entry, and
    # folding it in would make "N of M entries exceed" count a non-entry in its
    # numerator against a denominator that excludes it -- a corrupted
    # denominator, which is this project's single most repeated defect.
    over_long_preambles: list[tuple[int, str]] = field(default_factory=list)
    median_entry: int = 0

    @property
    def refuse_chars(self) -> int:
        """The character count at which THIS TOOL refuses, not the loader's cut."""
        return int(_MEMORY_INDEX_LIMIT_CHARS * _MEMORY_INDEX_REFUSE_FRACTION)

    @property
    def refuse_lines(self) -> int:
        return int(_MEMORY_INDEX_LIMIT_LINES * _MEMORY_INDEX_REFUSE_FRACTION)

    @property
    def headroom(self) -> int:
        """★ MEASURED AGAINST THIS TOOL'S OWN REFUSAL, fixed 2026-11-08.

        It returned `_MEMORY_INDEX_LIMIT_CHARS - chars`, the distance to the
        point at which the LOADER truncates, while `_check_memory_index_size`
        refuses at a FRACTION of that. So every runway figure overstated by
        exactly the reserve, and `entries_left` inherited it through its own
        character branch. With the index at 23,674 this reported 1,326
        characters and room for 11 more entries where 76 characters and 0
        entries remained before its own refusal -- the overstatement being
        1,250 of 25,000 and 10 of 200, the signature of the cause rather than a
        coincidence. The instrument built to warn about the limit was the thing
        hiding it.
        """
        return self.refuse_chars - self.chars

    @property
    def lines_headroom(self) -> int:
        """Against this tool's own refusal, for the reason given on `headroom`."""
        return self.refuse_lines - self.lines

    @property
    def entries_left(self) -> int:
        """How many more entries fit, bounded by WHICHEVER budget binds first.

        Each entry costs its own line plus the newline that terminates it.

        THE `+ 1` CHARGES THAT NEWLINE AGAINST THE CHARACTER BUDGET AND, UNTIL
        2026-10-29, AGAINST NOTHING ELSE -- so this returned the chars-only
        answer while the loader truncates on EITHER condition. Measured that
        day on the live index: 34 reported against a true 11, and 1 entry
        before `_check_memory_index_size` refuses a save. The docstring above
        already said an entry costs a LINE; the arithmetic never did.

        Which budget binds is not fixed, so neither bound may be dropped. The
        2 cross where the median entry reaches headroom/lines_headroom - 1
        chars (SymPy: 3548/11 = 322.5 on the 2026-10-29 index). The character
        budget bound in 3 of 5 archived index snapshots and the LINE budget in
        2, the crossover arriving during October as entries were compressed to
        one-liners. z3 proves `min` cannot overrun either budget: asserting
        either overrun is `unsat`.

        Producer: scripts/the_line_budget_is_the_binding_one_2026-10-29.py
        """
        if self.median_entry <= 0:
            return -1  # unknown: nothing parsed to take a median of
        by_chars = max(0, self.headroom) // (self.median_entry + 1)
        by_lines = max(0, self.lines_headroom)
        return min(by_chars, by_lines)


#: Entry lines in `Project State` carry a bold date; the index ALREADY groups
#: several pointers onto one such line (12 Oct and 11 Oct PM both do), using
#: "; " between them. This pattern reads that shape.
_MEMORY_DATED_ENTRY = re.compile(r'^- \*\*(\d{1,2} \w+(?: [AP]M)?)\*\* — (.*)$')

#: Only this section is grouped. See the docstring for why the others are not.
_MEMORY_GROUPABLE_SECTION = "Project State"


def group_dated_index_entries(mem_dir: Path, dry_run: bool = False) -> dict:
    """Merge same-date `Project State` lines onto 1 line. Loses no pointer.

    WHY THIS EXISTS, AND WHY IT IS NOT THE TRIM AGAIN. The loader truncates the
    index on characters OR lines, and on 2026-10-29 the LINE budget was the
    binding one with **1 line** left before `_check_memory_index_size` refuses.
    `archive_stale_memory_entries` could free nothing -- its dry run reported
    "nothing older than 30 days in Project State" -- because the month had been
    productive and every ageable entry was recent. So the save was about to be
    refused for a condition the existing mechanism could not clear, which is the
    shape this file's own comment names at commit f269453.

    AND THE PRESSURE IS NOT SELF-CORRECTING, MEASURED. The trim reaches only
    dated `Project State` entries: **116 of 149 entry-lines, 77.8523%, can never
    be moved by it**, the largest block being `Feedback` at 78 lines, which is
    standing guidance and ages by design never.

    SO WHY ONLY `Project State`? Because grouping must follow a SEMANTIC key, not
    proximity. A date is a key the index already groups on, and merging 2 lines
    that share one preserves each pointer's own note verbatim. `Feedback` has no
    such key -- 0 of its 78 lines carry a date -- so compacting it would mean
    merging by position, which is the mechanical-transformation failure the
    record names: a regex cannot produce a composition that needs judgement.
    `Feedback`'s monotonic growth is therefore raised for a ruling, not quietly
    regexed away.

    WHAT IT BUYS, AND WHY IT KEEPS BUYING IT. On the 2026-10-29 index: lines
    **189 -> 174**, chars **21,441 -> 21,231**, refuse headroom **1 -> 16 lines**,
    pointers **185 -> 185** with 0 lost and 0 over-long entries or preambles
    created. It also stops the growth at source: a session's new entries carry
    today's date, so they merge into today's line and cost 0 further lines.

    Section-aware on purpose. A global merge would move an entry across a section
    boundary if 2 sections shared a date. 0 of 18 dates do so today, so the 2
    forms agree on this file -- but that is a property of today's file, not of
    the mechanism.

    NOTHING IS DELETED and nothing is reworded. A timestamped backup is written
    before any change, exactly as the trim does.

    Returns a report dict; ``dry_run=True`` computes it and writes nothing.
    """
    index = mem_dir / _MEMORY_INDEX_NAME
    report = {"ok": False, "merged": 0, "freed_lines": 0, "freed_chars": 0,
              "backup": None, "reason": "", "dates": []}
    if not index.is_file():
        report["reason"] = f"no index at {index}"
        return report
    try:
        text = index.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as err:
        report["reason"] = f"index unreadable — {type(err).__name__}: {err}"
        return report

    out: list[str] = []
    first_line_of: dict[str, int] = {}
    section: str | None = None
    merged = 0
    for line in text.split("\n"):
        if line.startswith("## "):
            section = line[3:].strip()
            # REDUNDANT TODAY AND KEPT DELIBERATELY, which is stated here so it
            # is not read as doing work it is not. The section guard below skips
            # every line outside `_MEMORY_GROUPABLE_SECTION`, so nothing can
            # survive to merge across a boundary and deleting this reset turns
            # no test red -- measured as mutation 6 of 6 on 2026-10-29. It is
            # retained because it becomes load-bearing the moment more than 1
            # section is groupable, and 1 line of defence is cheaper than the
            # defect it would then prevent. An unreached line with an honest
            # comment is not the same fault as one whose comment overstates it.
            first_line_of = {}
        match = _MEMORY_DATED_ENTRY.match(line)
        if match is None or section != _MEMORY_GROUPABLE_SECTION:
            out.append(line)
            continue
        date, rest = match.group(1), match.group(2)
        if date in first_line_of:
            out[first_line_of[date]] = out[first_line_of[date]].rstrip() + "; " + rest
            merged += 1
            report["dates"].append(date)
        else:
            first_line_of[date] = len(out)
            out.append(line)

    if merged == 0:
        report["ok"] = True
        report["reason"] = (f"no two {_MEMORY_GROUPABLE_SECTION} entries share a date")
        return report

    new_text = "\n".join(out)
    report["merged"] = merged
    report["freed_lines"] = text.strip().count("\n") - new_text.strip().count("\n")
    report["freed_chars"] = len(text) - len(new_text)

    # EVERY POINTER MUST SURVIVE. Checked with the audit's own parser, not a
    # private regex, and checked BEFORE the write so a merge that would lose one
    # is refused rather than reported.
    def _pointers(t: str) -> list[str]:
        return sorted(tgt for ln in t.splitlines()
                      for _ti, tgt, _n in _memory_index_pointers(ln))
    if _pointers(text) != _pointers(new_text):
        report["reason"] = ("REFUSED: grouping would change the pointer set; "
                            "the index is unchanged")
        return report

    if dry_run:
        report["ok"] = True
        return report
    try:
        stamp = datetime.now().strftime("%Y%m%dT%H%M%S")
        backup = mem_dir / f"{_MEMORY_BACKUP_PREFIX}{stamp}.md"
        backup.write_text(text, encoding="utf-8")
        index.write_text(new_text, encoding="utf-8")
    except OSError as err:
        report["reason"] = f"write failed — {type(err).__name__}: {err}"
        return report
    report["ok"] = True
    report["backup"] = backup.name
    return report


#: The section whose bullets are merged under their own bold sub-headings.
#: Chosen because `Feedback` is the block the trim can never reach -- standing
#: guidance ages by design never -- and it was 78 of the 149 entry-lines.
_MEMORY_HEADED_SECTION = "Feedback (applies to all work)"

#: A bold sub-heading on its own line: `**EVIDENCE DISCIPLINE — ...**`. This is
#: the SEMANTIC KEY the grouping follows, which is the whole reason this is not
#: the merge-by-position that `group_dated_index_entries` refuses to do for this
#: section. The headings are already in the file and already express the
#: composition; nothing is invented.
_MEMORY_BOLD_HEADING = re.compile(r"^\*\*(.+?)\*\*\s*$")

#: The separator the index ALREADY uses between pointers on a shared line, e.g.
#: `[Read the clock](...) never TYPE a timestamp · [Proactive QC](...)`. Reusing
#: it rather than introducing a second convention.
_MEMORY_POINTER_JOIN = " · "


def group_feedback_index_entries(mem_dir: Path, dry_run: bool = False) -> dict:
    """Merge the `Feedback` bullets under the bold sub-headings they already sit beneath.

    HIS RULING, 2026-10-29, annotation 7 of
    `Responses/Decisions_Awaiting_You_2026-10-29.txt`: *"Group them as you
    suggest. fr"*, against the recommendation to *"Group the Feedback entries
    under the bold sub headings the index already carries in places, joined by
    the middle dot separator it already applies elsewhere."*

    WHY THIS IS NOT THE MERGE-BY-POSITION THAT `group_dated_index_entries`
    REFUSES. That function's own docstring states the reason it leaves `Feedback`
    alone: grouping must follow a semantic key, and 0 of the section's 78 lines
    carry a date. **The key it does carry is the bold sub-heading**, and there
    are 8 of them plus an unheaded leading block. A heading is a composition the
    founder's own index already asserts, so merging the bullets beneath one does
    not invent a grouping -- it collapses a grouping that is already written
    down. Position is used only WITHIN a heading, where the order is the index's
    own and is preserved exactly.

    WHAT IT BUYS. On the 2026-10-29 index, 78 bullets under 9 groups become 9
    lines, freeing 69 and taking the refuse headroom from 25 lines to 94.

    NOTHING IS DELETED, nothing is reworded, and no pointer may be lost: the
    pointer set is compared with the audit's own parser BEFORE the write, and a
    merge that would change it is refused with the index untouched. A timestamped
    backup is written first, exactly as the trim and the dated grouper do.

    Returns a report dict; ``dry_run=True`` computes it and writes nothing.
    """
    index = mem_dir / _MEMORY_INDEX_NAME
    report = {"ok": False, "merged": 0, "freed_lines": 0, "freed_chars": 0,
              "backup": None, "reason": "", "groups": []}
    if not index.is_file():
        report["reason"] = f"no index at {index}"
        return report
    try:
        text = index.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as err:
        report["reason"] = f"index unreadable — {type(err).__name__}: {err}"
        return report

    out: list[str] = []
    section: str | None = None
    heading: str = ""
    first_line_of: dict[str, int] = {}
    merged = 0
    for line in text.split("\n"):
        if line.startswith("## "):
            section = line[3:].strip()
            # A HEADING DOES NOT CROSS A SECTION BOUNDARY. Unlike the dated
            # grouper's equivalent reset this one is reachable: the bold-heading
            # convention appears in more than one section of the index, so
            # without this a `Feedback` heading could claim a bullet from the
            # section that follows it.
            heading = ""
            first_line_of = {}
            out.append(line)
            continue
        if section != _MEMORY_HEADED_SECTION:
            out.append(line)
            continue
        head_match = _MEMORY_BOLD_HEADING.match(line.strip())
        if head_match is not None:
            heading = head_match.group(1).strip()
            out.append(line)
            continue
        if not _MEMORY_BULLET_RE.match(line):
            out.append(line)
            continue
        key = heading or "(unheaded leading block)"
        if key in first_line_of:
            rest = line.lstrip()[2:].strip()
            if not rest:
                out.append(line)
                continue
            out[first_line_of[key]] = (
                out[first_line_of[key]].rstrip() + _MEMORY_POINTER_JOIN + rest)
            merged += 1
            report["groups"].append(key)
        else:
            first_line_of[key] = len(out)
            out.append(line)

    if merged == 0:
        report["ok"] = True
        report["reason"] = (
            f"no two {_MEMORY_HEADED_SECTION} bullets share a bold sub-heading")
        return report

    new_text = "\n".join(out)
    report["merged"] = merged
    report["freed_lines"] = text.strip().count("\n") - new_text.strip().count("\n")
    report["freed_chars"] = len(text) - len(new_text)

    def _pointers(t: str) -> list[str]:
        return sorted(tgt for ln in t.splitlines()
                      for _ti, tgt, _n in _memory_index_pointers(ln))
    before, after = _pointers(text), _pointers(new_text)
    if before != after:
        lost = sorted(set(before) - set(after))
        report["reason"] = (
            f"REFUSED: grouping would change the pointer set "
            f"({len(before)} -> {len(after)}); the index is unchanged. "
            f"missing: {lost[:5]}")
        return report

    if dry_run:
        report["ok"] = True
        return report
    try:
        stamp = datetime.now().strftime("%Y%m%dT%H%M%S")
        backup = mem_dir / f"{_MEMORY_BACKUP_PREFIX}{stamp}.md"
        backup.write_text(text, encoding="utf-8")
        index.write_text(new_text, encoding="utf-8")
    except OSError as err:
        report["reason"] = f"write failed — {type(err).__name__}: {err}"
        return report
    report["ok"] = True
    report["backup"] = backup.name
    return report


def _audit_memory_index(mem_dir: Path) -> _MemoryIndexAudit:
    """Audit the memory index. READS ONLY — never writes under mem_dir."""
    index = mem_dir / _MEMORY_INDEX_NAME
    audit = _MemoryIndexAudit(path=index)

    if not mem_dir.is_dir():
        audit.error = f"persistent-memory folder does not exist: {mem_dir}"
        return audit
    if not index.is_file():
        audit.error = f"index file does not exist: {index}"
        return audit
    try:
        raw = index.read_bytes()
        text = raw.decode("utf-8")
    except (OSError, UnicodeDecodeError) as err:
        audit.error = f"index unreadable — {type(err).__name__}: {err}"
        return audit

    audit.byte_len = len(raw)
    # EDt trims before measuring, and counts UTF-16 code units. Mirrored
    # exactly so this audit and the loader cannot disagree about the same file.
    trimmed = text.strip()
    audit.chars = sum(2 if ord(ch) > 0xFFFF else 1 for ch in trimmed)
    audit.lines = trimmed.count("\n") + 1 if trimmed else 0

    # Parse per line. A multiline regex would let ``\s`` swallow newlines and
    # silently mis-measure entry lengths.
    for line in text.splitlines():
        audit.entries.extend(_memory_index_pointers(line))
        pre = _memory_index_group_preamble(line)
        if pre is not None and pre[1] > _MEMORY_ENTRY_ONE_LINE_CHARS:
            audit.over_long_preambles.append((pre[1], pre[0]))
        #: ★ AND THE INTERIOR HEADINGS, held to the same limit so that removing
        #: them from a pointer's charge does not leave them measured by nothing.
        for label, n in _memory_index_interior_headings(line):
            if n > _MEMORY_ENTRY_ONE_LINE_CHARS:
                audit.over_long_preambles.append((n, label))
    audit.over_long_preambles.sort(reverse=True)

    targets = {t for _title, t, _n in audit.entries if t.endswith(".md")}
    # THE ARCHIVE'S POINTERS COUNT AS POINTERS (2026-10-04). `archive_stale_memory_entries`
    # moves aged session entries into MEMORY_ARCHIVE.md, and without this the 18 it
    # moved on its first run were all reported as "name appears nowhere in the index"
    # — a false orphan each, growing by every future archive pass. The file is still
    # pointed at, just from the sibling the index itself links to. Reading the archive
    # here keeps the orphan check honest: a genuinely unreferenced memory still shows.
    # GENERALISED 2026-11-21 from the archive alone to every sibling the index
    # links to, because `relieve_memory_index_pressure` added a second one and a
    # special case written twice is a special case that drifts.
    for _sib_name in _MEMORY_POINTER_SIBLINGS:
        _sib = mem_dir / _sib_name
        if not _sib.is_file():
            continue
        try:
            for _ln in _sib.read_text(encoding="utf-8",
                                      errors="replace").splitlines():
                for _t, _tgt, _n in _memory_index_pointers(_ln):
                    if _tgt.endswith(".md"):
                        targets.add(_tgt)
        except OSError:
            pass          # an unreadable sibling must not break the audit
    audit.broken = sorted(t for t in targets if not (mem_dir / t).is_file())

    # glob() returns [] on a permission denial instead of raising, which
    # would report every indexed file as missing. Enumerate explicitly.
    try:
        on_disk = {p.name for p in _memory_files(mem_dir)
                   if p.name.endswith(".md")
                   and not p.name.startswith(_MEMORY_BACKUP_PREFIX)
                   } - {_MEMORY_INDEX_NAME}
    except MemoryUnreadable as exc:
        audit.error = str(exc)
        return audit
    for name in sorted(on_disk - targets):
        # A name that appears in the prose but not as an index entry is a
        # weaker fault than one that appears nowhere, so they are separated
        # rather than lumped together under a single scary heading.
        if name in text:
            audit.orphans_mentioned.append(name)
        else:
            audit.orphans_unmentioned.append(name)

    audit.over_long = sorted(
        ((n, title) for title, _t, n in audit.entries
         if n > _MEMORY_ENTRY_ONE_LINE_CHARS),
        reverse=True,
    )
    lengths = sorted(n for _title, _t, n in audit.entries)
    audit.median_entry = int(statistics.median(lengths)) if lengths else 0
    return audit


def _memory_ledger_section(text: str, heading: str) -> str:
    """Return a top-level markdown section from ``heading`` to the next ``##``."""
    start = text.index(heading)
    end = text.find("\n## ", start + len(heading))
    return text[start:] if end == -1 else text[start:end]


def _memory_ledger_bucket_names(section: str) -> set[str]:
    """Names counted by the public exclusion ledger.

    This intentionally mirrors ``bench/tests/test_recovery_memory_doc_repairs.py``:
    uppercase ``MEMORY.md`` prose mentions are not bucket entries, while the
    lower-case private memory filenames are.
    """
    return set(re.findall(r"`([a-z0-9_.-]+\.md)`", section))


def _replace_memory_ledger_count_row(text: str, label: str, count: int) -> str:
    pattern = re.compile(
        rf"(\|[^|\n]*{re.escape(label)}[^|\n]*\|\s*)(\**)\d+(\**)(\s*\|)"
    )

    def repl(match: re.Match[str]) -> str:
        return f"{match.group(1)}{match.group(2)}{count}{match.group(3)}{match.group(4)}"

    return pattern.sub(repl, text, count=1)


class MemoryUnreadable(Exception):
    """The private memory directory could not be READ, as distinct from absent.

    MEASURED mid-session on 2026-08-26, between 00:53 and 01:27 BST: this process
    lost read access to the memory directory while running. Under that state
    `exists()` and `is_dir()` both return True, `iterdir()` and `read_text()`
    raise PermissionError, and `glob()` returns an EMPTY LIST without raising.

    sv guarded every one of those sites with `is_dir()`, so the guard did not
    fire, and `_update_memory_exclusions_ledger` crashed sv outright with a
    traceback and exit 1. Earlier in the same window the same command exited 0,
    stamping the ledger 00:53.

    THE EXACT MINUTE IS NOT RECORDED, AND THAT IS ITSELF A DEFECT. Earlier drafts
    of this docstring said "01:45", and the test file said the crash was at
    "01:52". Both were typed rather than captured, and both were LATER than the
    clock actually read at the moment of writing. This project's rule is that a
    time is read from the clock and never typed; the hook that supplies it fires
    on user turns, and a long autonomous stretch has none, so `date` has to be
    run deliberately. It was not. The bracket above is what the evidence supports.

    Absent and unreadable must not share a code path: absent means there is
    nothing to count, unreadable means the count DID NOT HAPPEN. The second must
    never produce a fresh "counted <date>" stamp, because a stamp is a claim
    about when the number was last verified.
    """


def _memory_files(mem: Path) -> list:
    """Every file in the memory directory, or raise MemoryUnreadable.

    Never returns an empty list to mean "denied" -- that is the glob() defect
    this exists to remove.
    """
    try:
        return [p for p in mem.iterdir() if p.is_file()]
    except (PermissionError, OSError) as exc:
        raise MemoryUnreadable(
            f"{mem} cannot be enumerated: {type(exc).__name__}. The count did "
            "not happen; this is not evidence that the directory is empty."
        ) from exc


def _update_memory_exclusions_ledger(
    root: Path,
    *,
    mem_dir: Optional[Path] = None,
    dry_run: bool = False,
    counted_at: Optional[str] = None,
) -> bool:
    """Recount ``resources/MEMORY_EXCLUSIONS.md`` from the private memory dir.

    The ledger's recurring failure mode was not the check; it was relying on an
    author to bump the accounting table by hand after writing a memory file.
    ``sv`` already knows the private memory directory for its completeness
    checks, so the save path owns the recount.
    """
    ledger = root / "resources" / "MEMORY_EXCLUSIONS.md"
    mem = _MEMORY_DIR if mem_dir is None else mem_dir
    if not ledger.is_file() or not mem.is_dir():
        return False

    try:
        text = ledger.read_text(encoding="utf-8")
        excluded = _memory_ledger_bucket_names(
            _memory_ledger_section(text, "## Excluded Entries")
        )
        unclassified = _memory_ledger_bucket_names(
            _memory_ledger_section(text, "## Unclassified — awaiting review")
        )
    except (OSError, UnicodeDecodeError, ValueError):
        return False

    # Raises MemoryUnreadable rather than crashing sv or, worse, counting a
    # denial as an empty directory and writing 0 into the ledger.
    on_disk = sorted(p.name for p in _memory_files(mem))
    if _MEMORY_INDEX_NAME not in on_disk:
        return False

    #: ★ AN INDEX BACKUP IS NOT A MEMORY ENTRY, excluded 2026-10-29. Both the
    #: trim and `group_feedback_index_entries` write a timestamped snapshot of
    #: the index before changing it, so counting those as individual memory
    #: files made the accounting drift upward by 1 per run and
    #: `test_the_accounting_matches_the_directory` fail on every future save.
    #: It DID fail, caused by this session's own grouping run, and the FOLLOW
    #: trace for that edit is what found it. The orphan scan in
    #: `_audit_memory_index` already excludes the same prefix for the same
    #: reason, so this is 1 rule applied in both places rather than a new one.
    individual = [name for name in on_disk
                  if name != _MEMORY_INDEX_NAME
                  and not name.startswith(_MEMORY_BACKUP_PREFIX)]
    handoffs = {name for name in individual if name.startswith("handoff_")}
    mirrored = set(individual) - excluded - unclassified - handoffs

    counts = {
        "Mirrored (in summarised form) in `MEMORY.md`": len(mirrored),
        "Named as excluded, with a reason, below": len(excluded),
        "Session handoffs, declared in `MEMORY.md` as retained privately and deliberately not mirrored": len(handoffs),
        "Unclassified — neither mirrored nor previously declared": len(unclassified),
        "total": len(individual),
    }

    updated = re.sub(
        r"The directory holds \*\*\d+ files\*\*, of which one is `MEMORY\.md` itself\s*\n"
        r"\(the index\), leaving \*\*\d+ individual memory files\*\*\.",
        (
            f"The directory holds **{len(on_disk) - len([n for n in on_disk if n.startswith(_MEMORY_BACKUP_PREFIX)])} files**, of which one is `MEMORY.md` itself\n"
            f"(the index), leaving **{len(individual)} individual memory files**."
        ),
        text,
        count=1,
    )
    for label, count in counts.items():
        updated = _replace_memory_ledger_count_row(updated, label, count)

    #: ★ THE SAME FIGURES KEEP THEIR DATE, 2026-12-24. The time of the recount was
    #: written first, so the file differed after every commit although no figure had.
    #: A heading that holds no date is still given 1.
    if updated == text and re.search(r"\(counted \d{4}-\d\d-\d\d", text):
        return False
    stamp = counted_at or datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
    updated = re.sub(
        r"## Accounting \(counted [^)]+\)",
        f"## Accounting (counted {stamp})",
        updated,
        count=1,
    )
    if not dry_run:
        ledger.write_text(updated, encoding="utf-8")
    return True


def _print_memory_index_report(audit: _MemoryIndexAudit) -> None:
    """Print the RULING 7 reports. These inform; only size can refuse."""
    print(f"  Persistent-memory index: {audit.path}")
    if audit.error:
        print(f"    NOT AUDITED — {audit.error}")
        return

    pct = 100.0 * audit.chars / _MEMORY_INDEX_LIMIT_CHARS
    left = audit.entries_left
    left_str = (
        "unknown (no index entries parsed)" if left < 0
        else f"~{left} more entr{'y' if left == 1 else 'ies'} at the current "
             f"median entry size of {audit.median_entry} chars"
    )
    print(
        f"    Size: {audit.chars} of {_MEMORY_INDEX_LIMIT_CHARS} characters "
        f"({pct:.1f}% of the loader limit; the file is {audit.byte_len} bytes)"
    )
    print(f"    Headroom: {audit.headroom} characters — {left_str}.")
    print(f"    Entries: {len(audit.entries)} linked, {len(audit.broken)} broken.")
    for target in audit.broken:
        print(f"      BROKEN LINK: {target} — linked from the index, absent from disk")

    orphans = audit.orphans_unmentioned + audit.orphans_mentioned
    if not orphans:
        print("    Orphans: none — every .md file in the folder is linked.")
    else:
        print(
            f"    Orphans: {len(orphans)} .md file(s) exist but are not linked "
            "from the index, so they will never be recalled:"
        )
        for name in audit.orphans_unmentioned:
            print(f"      {name} — name appears nowhere in the index")
        for name in audit.orphans_mentioned:
            print(f"      {name} — name appears in the index text, but not as an entry")

    for n, label in audit.over_long_preambles:
        print(f"      GROUP PREAMBLE over the one-line rule: {n} chars — {label[:52]}")
    if not audit.over_long:
        print(f"    One-line rule: all {len(audit.entries)} pointers are within "
              f"{_MEMORY_ENTRY_ONE_LINE_CHARS} chars.")
    else:
        shown = audit.over_long[:5]
        print(
            f"    One-line rule: {len(audit.over_long)} of {len(audit.entries)} "
            f"entries exceed {_MEMORY_ENTRY_ONE_LINE_CHARS} chars "
            f"(longest {audit.over_long[0][0]}):"
        )
        for n, title in shown:
            print(f"      {n:5d}  {title[:64]}")
        if len(audit.over_long) > len(shown):
            print(
                f"      … and {len(audit.over_long) - len(shown)} more, not shown "
                f"(capped at {len(shown)})"
            )


_MEMORY_ARCHIVE_NAME = "MEMORY_ARCHIVE.md"

#: ★ THE OVERFLOW COMPANION, AND IT IS DELIBERATELY NOT THE ARCHIVE.
#: `MEMORY_ARCHIVE.md` holds entries that aged out of `Project State`, which is
#: history: a session summary from September is no longer true of today. A
#: STANDING LESSON does not become false by being pushed out of the loaded
#: window, so filing one under a heading that says "archive" would misdescribe
#: it to the next reader. This file's own heading says the opposite -- read it
#: in full on recovery -- and `rs` does.
_MEMORY_OVERFLOW_NAME = "MEMORY_FEEDBACK_OVERFLOW.md"

#: Siblings whose pointers COUNT as index pointers for the orphan scan. The
#: archive earned this on 2026-10-04, when the first 18 entries it moved were
#: each reported as a false orphan. The overflow companion has the identical
#: property, so the special case became a list rather than being written twice.
_MEMORY_POINTER_SIBLINGS = (_MEMORY_ARCHIVE_NAME, _MEMORY_OVERFLOW_NAME)

#: ★ THE RESERVE THE PRESSURE RELIEF AIMS AT, BELOW THE REFUSAL.
#: Measured 2026-11-21 by `scripts/the_index_can_never_stop_filling_2026-11-21.py`:
#: the index gains 5.6190 memory files/day over the trailing 21 days at 113.5988
#: characters a pointer, so 638.3173 characters a day. 1,500 characters is 2.35
#: days of that growth -- wide enough that an ordinary `sv` does not immediately
#: re-trigger the relief it just ran, narrow enough that the index still uses
#: nearly all of what the loader will actually read.
_MEMORY_RELIEF_RESERVE_CHARS = 1_500

#: ★ WHY A CAP AND NOT A BIGGER TRIM. z3, same producer: with the index growing
#: at a positive rate, `exists R . forall t >= 0 . total - R + rate*t <= refuse`
#: is UNSAT for every finite R -- freeing the ENTIRE index buys 38.38 days. So
#: no one-off relief can satisfy "it should never become full"; only a standing
#: bound can, and `forall t` drops out of the cap formulation entirely (SAT).
#: His instruction of 2026-11-21: *"sv should be trimming itself automatically
#: so it never becomes full."*
#:
#: EVICTION ORDER IS SALIENCE FIRST, THEN AGE -- and the composition is what
#: earns its place under `composability-requires-a-measurement`, measured on a
#: named property (days a 3-star lesson stays in the loaded window):
#:   age alone      15.31 days   -- evicts 3-star pointers from the first pass
#:   salience alone  8.25 days   -- then runs out of evictable mass entirely
#:   salience+age   19.43 days   <- dominates both, 1.2696x and 2.3545x
#: SymPy: C - A = low/(2*rate), positive whenever any low-salience mass exists,
#: so the composition dominates age alone unconditionally rather than on this
#: index's particular numbers.


#: The recent window the index keeps in full. The founder's description of what
#: MEMORY.md is for, verbatim 2026-10-03: "a resource that keeps all the most
#: recent and critical project information over a number of days, then trims out
#: any old/stale stuff before this period after a sv/commit ... its purpose is to
#: give you a clearer take on ongoing events than your summary often does."
#:
#: 30 DAYS IS CHOSEN FROM MEASUREMENT, NOT TASTE. Measured on the live index,
#: 2026-10-03: the Project State section held 44 non-blank lines, 33 of them
#: carrying a date in a pointer filename, ages 0 to 118 days, median 38. Window
#: sweep -- 14d and 21d both archive 19 lines and free 4,367 chars; 30d archives
#: 18 and frees 3,234; 45d frees 1,810; 60d frees 999. 30d was taken over the
#: tighter windows for a reason of SUBSTANCE: the 2026-09-06 entries are 27 days
#: old and carry founder ruling 23, which is under active discussion, so a 21-day
#: window would archive live material to save 1,133 chars. Size is not the only
#: variable.
_MEMORY_WINDOW_DAYS = 30

#: Only this section ages. Standing rules do not become stale by the calendar:
#: "Feedback (applies to all work)" is 73 lines and 9,066 characters of rules that
#: apply to every future turn, and archiving `feedback_no_model_voting` because it
#: is old would be a defect, not housekeeping. The dated session log is what grows
#: without bound, and it is what the founder described trimming.
_MEMORY_AGEING_SECTIONS = ("Project State",)

_MEMORY_PTR_RE = re.compile(r"\]\(([^)]+\.md)\)")
_MEMORY_DATE_IN_NAME_RE = re.compile(r"(20\d\d)-(\d\d)-(\d\d)")


def _memory_line_newest_date(line: str):
    """The newest date recoverable from this line's pointer FILENAMES, or None.

    The filename is used rather than the prose because it is machine-written and
    uniform, while the prose dates in this index appear as "30 Sep / 1 Oct 2026",
    "3 Oct" and "2026-09-30" in the same file. Measured 2026-10-03: 68 pointers
    carry a date in the filename and 106 do not.

    None means NO EVIDENCE OF AGE, and such a line is never archived. Guessing an
    age from position in the file would archive standing material on a hunch.
    """
    best = None
    for name in _MEMORY_PTR_RE.findall(line):
        m = _MEMORY_DATE_IN_NAME_RE.search(name)
        if not m:
            continue
        try:
            d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            continue          # 2026-13-45 in a filename is not a date
        if best is None or d > best:
            best = d
    return best


def archive_stale_memory_entries(mem_dir: Path, today=None,
                                 window_days: int = _MEMORY_WINDOW_DAYS,
                                 dry_run: bool = False,
                                 dormant_sections: tuple = ()) -> dict:
    """Move aged session entries out of the index into MEMORY_ARCHIVE.md.

    THIS IS THE FIRST FUNCTION IN THIS FILE THAT WRITES UNDER `mem_dir`, and the
    restraint is deliberate: `_audit_memory_index` carries "READS ONLY -- never
    writes under mem_dir" and keeps it. Until 2026-10-03 nothing trimmed the index
    at all. `_check_memory_index_size` could REFUSE a save, and the trim was then
    done by hand -- 2026-07-03 (26.3K to 17.6K) and 2026-08-06 under ruling 7
    (24,268 to 21,456 chars). 58 days then passed with no trim, 2026-10-01 bought
    headroom by GROUPING entries instead, and the index reached 23,255 chars
    against a 23,750 refuse line: 495 chars and 5 lines of runway. A manual step
    with no mechanism rots, which is the pattern this project has named repeatedly.

    NOTHING IS DELETED. Lines are appended to a sibling file inside the same
    memory folder, under a dated heading, so every pointer they carry still
    resolves and the loader can still be pointed at them. A timestamped backup of
    the index is written before any change.

    Returns a report dict; `dry_run=True` computes it and writes nothing.

    DORMANT SECTIONS, added 2026-11-06. Ageing is BY DATE and scoped to
    `_MEMORY_AGEING_SECTIONS`, which is `('Project State',)` alone. That
    leaves whole sections no mechanism can reach: on 2026-11-06 the index
    stood 47 characters over the 23,750 refuse line while `Session Handoffs`
    (March 2026, marked "read only if relevant") and `Metis` (a separate,
    blocked project) sat undated and so un-ageable, and a dry run at every
    window from 30 days down to 7 moved 0. Tightening the window to 5 days
    DID fire -- by proposing to archive the 2 FRESHEST session entries, which
    is the opposite of the point. Grouping cannot help either: it joins lines
    and ADDS separators, so it buys line headroom and costs characters.

    A section named here empties wholesale and its heading goes with it, since
    a heading left standing over nothing reads as a section whose entries were
    lost. Undated entries sort after dated ones. Nothing is deleted; both
    routes write the same backup and append to the same archive file.
    """
    today = today or date.today()
    index = mem_dir / _MEMORY_INDEX_NAME
    report = {"ok": False, "moved": 0, "freed_chars": 0, "kept_undated": 0,
              "archive": None, "backup": None, "reason": "", "moved_titles": []}
    if not index.is_file():
        report["reason"] = f"no index at {index}"
        return report

    try:
        text = index.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as err:
        report["reason"] = f"index unreadable — {type(err).__name__}: {err}"
        return report

    lines = text.splitlines()
    cutoff = today - timedelta(days=window_days)
    section = None
    keep, moved = [], []
    #: `head_at` remembers where a dormant section's heading was written, so
    #: the heading can be withdrawn if every bullet beneath it moved out.
    head_at, dormant_kept = None, 0
    for line in lines:
        if line.startswith("## "):
            if head_at is not None and dormant_kept == 0:
                del keep[head_at:]
            section = line[3:].strip()
            head_at = len(keep) if section in dormant_sections else None
            dormant_kept = 0
            keep.append(line)
            continue
        if section in dormant_sections:
            if _MEMORY_BULLET_RE.match(line):
                moved.append((None, line))
            else:
                keep.append(line)
                if line.strip():
                    dormant_kept += 1
            continue
        ageing = section in _MEMORY_AGEING_SECTIONS
        if not ageing or not _MEMORY_BULLET_RE.match(line):
            keep.append(line)
            continue
        when = _memory_line_newest_date(line)
        if when is None:
            report["kept_undated"] += 1
            keep.append(line)
            continue
        if when < cutoff:
            moved.append((when, line))
        else:
            keep.append(line)

    if head_at is not None and dormant_kept == 0:
        del keep[head_at:]

    def _order(item):
        when, line = item
        return (when is None, when or date.min, line)

    report["moved"] = len(moved)
    report["freed_chars"] = sum(len(l) + 1 for _w, l in moved)
    report["moved_titles"] = [
        (w.isoformat() if w is not None else "undated",
         (_MEMORY_LINK_RE.search(l).group(1)
          if _MEMORY_LINK_RE.search(l) else l[:40]))
        for w, l in sorted(moved, key=_order)]
    if not moved:
        report["ok"] = True
        scoped = ", ".join(_MEMORY_AGEING_SECTIONS)
        if dormant_sections:
            scoped += f"; and no bullets in {', '.join(dormant_sections)}"
        report["reason"] = (f"nothing older than {window_days} days in "
                            f"{scoped}")
        return report
    if dry_run:
        report["ok"] = True
        report["reason"] = "dry run — nothing written"
        return report

    archive = mem_dir / _MEMORY_ARCHIVE_NAME
    stamp = datetime.now().astimezone().isoformat(timespec="seconds")
    what = f"entries older than {window_days} days"
    if dormant_sections:
        what += f", and the dormant section(s) {', '.join(dormant_sections)}"
    header = (f"\n## Archived {today.isoformat()} — {what}\n\n"
              f"Moved out of {_MEMORY_INDEX_NAME} by `archive_stale_memory_entries`"
              f" at {stamp}. Nothing was deleted; every pointer below still "
              f"resolves in this folder.\n\n")
    body = "\n".join(l for _w, l in sorted(moved, key=_order)) + "\n"
    try:
        backup = index.with_suffix(
            f".backup-{datetime.now().strftime('%Y%m%dT%H%M%S')}.md")
        backup.write_text(text, encoding="utf-8")
        report["backup"] = str(backup)
        if archive.is_file():
            archive.write_text(archive.read_text(encoding="utf-8") + header + body,
                               encoding="utf-8")
        else:
            archive.write_text(
                f"# CDSFL Persistent Memory — ARCHIVE\n\n"
                f"Entries aged out of {_MEMORY_INDEX_NAME} by `sv`. This file is "
                f"NOT loaded automatically; it exists so the index can stay inside "
                f"the loader's limits without anything being lost. Every pointer "
                f"here resolves in this same folder.\n"
                + header + body, encoding="utf-8")
        report["archive"] = str(archive)
        # leave ONE pointer so a reader of the index knows the archive exists
        marker = f"- Older entries: [{_MEMORY_ARCHIVE_NAME}]({_MEMORY_ARCHIVE_NAME})"
        out = "\n".join(keep)
        if _MEMORY_ARCHIVE_NAME not in out:
            out = out.replace("## Project State",
                              f"## Project State\n{marker}", 1)
        index.write_text(out.rstrip() + "\n", encoding="utf-8")
    except OSError as err:
        report["reason"] = f"write failed — {type(err).__name__}: {err}"
        return report

    report["ok"] = True
    report["reason"] = f"moved {len(moved)} entry/entries — {what}"
    return report


def _memory_unit_salience(unit: str) -> int:
    """How many ★ the unit's own link titles carry. -1 means it carries no link.

    The star is the index's own salience marker and it is already written down,
    so reading it invents no ranking. A unit with no link is prose -- a bold
    sub-heading sharing a line with pointers -- and is never a candidate for
    eviction, which is what -1 encodes.
    """
    links = list(_MEMORY_LINK_RE.finditer(unit))
    if not links:
        return -1
    return max(m.group(1).count("\u2605") for m in links)


def _memory_unit_newest_date(unit: str):
    """The newest date in the unit's link TARGETS, or None when it has none.

    Scoped to targets, not to the whole unit, for the same reason
    `_memory_line_newest_date` is: a date inside a hook ("measured 2026-11-04")
    describes the finding, not the file, and ageing on it would move an entry
    because of a sentence rather than because of its own vintage.
    """
    best = None
    for m in _MEMORY_LINK_RE.finditer(unit):
        d = _MEMORY_DATE_IN_NAME_RE.search(m.group(2))
        if not d:
            continue
        try:
            when = date(int(d.group(1)), int(d.group(2)), int(d.group(3)))
        except ValueError:
            continue
        if best is None or when > best:
            best = when
    return best


def _memory_split_units(line: str) -> tuple[str, list[str]]:
    """A grouped index line as (bullet prefix, units), split on the join string.

    `group_feedback_index_entries` packs many pointers onto one line joined by
    `_MEMORY_POINTER_JOIN`, so the unit of eviction is a SEGMENT OF A LINE and
    not a line. Splitting on the same constant the grouper joins with is what
    keeps the two from disagreeing.
    """
    m = _MEMORY_BULLET_RE.match(line)
    prefix = m.group(0) if m else ""
    body = line[len(prefix):]
    return prefix, body.split(_MEMORY_POINTER_JOIN)


def _memory_render_units(prefix: str, units: list[str]) -> str:
    return prefix + _MEMORY_POINTER_JOIN.join(units)


def relieve_memory_index_pressure(mem_dir: Path, today=None,
                                  reserve_chars: int = _MEMORY_RELIEF_RESERVE_CHARS,
                                  dry_run: bool = False) -> dict:
    """Hold the index under its own refusal line by moving the least load-bearing
    `Feedback` pointers to `MEMORY_FEEDBACK_OVERFLOW.md`. Nothing is deleted.

    ★ THIS IS THE FOURTH RELIEF AND THE FIRST ONE THAT CAN REACH THE SECTION THE
    PRESSURE IS ACTUALLY IN. The founder's instruction of 2026-11-21: *"sv should
    be trimming itself automatically so it never becomes full. That was always the
    intent."* The trim HAS been automatic since 2026-10-03 and his memory of that
    is correct -- what was wrong is its SCOPE. Measured the same day: ageing is
    confined to `_MEMORY_AGEING_SECTIONS`, which reaches 1,566 of 24,486
    characters (0.063955, Wilson [0.060958, 0.067088]), while `Feedback` holds
    19,850 (0.810667, Wilson [0.805712, 0.815526]) and is excluded BY DESIGN and
    for a good reason -- a standing rule does not go stale by the calendar, and
    `test_standing_feedback_is_NEVER_moved_however_old` pins that. So all 3 earlier
    reliefs freed 0 characters on that date while the index sat 14 characters from
    refusing a save.

    ★ THE FIRST INTERVAL ABOVE READ [0.060936, 0.067066] UNTIL 2026-11-21 AND
    BELONGED TO A DIFFERENT MEASUREMENT. The repository-wide count/interval
    consistency guard dated 2026-09-07 refused the commit over it, reporting 1
    disagreement across 3,945 files scanned. Searched rather than guessed: the
    stated interval is the exact Wilson interval for 1,565 of 24,479, so a
    count taken at one moment was printed beside an interval computed 1
    character and 7 characters earlier. Both figures were real; the PAIR was
    not, which is why that guard's message says to correct BOTH rather than
    either. The `Feedback` interval in the same sentence was exact all along,
    so one computation here was stale and its neighbour was not -- which is
    the reason to recompute a pair rather than eyeball it. Recomputed on 2
    routes agreeing to 6.939e-18: statsmodels `proportion_confint` and a
    hand-rolled mpmath Wilson taking its quantile from `erfinv` at 40 digits.

    WHY A BOUND RATHER THAN A LARGER TRIM, and this is the part that makes the
    mechanism answer his instruction instead of postponing it. z3, in
    `scripts/the_index_can_never_stop_filling_2026-11-21.py`: no finite one-off
    relief satisfies "never full" under positive growth -- emptying the whole
    index buys 38.38 days at the measured 638.3173 characters/day. The same query
    in cap form is SAT and `forall t` drops out of it. So this function is not a
    bigger trim; it is a standing ceiling that re-asserts itself on every `sv`.

    WHAT IS GIVEN UP, STATED PLAINLY BECAUSE IT IS REAL. An evicted pointer is
    still reachable -- it is in the companion, the companion is linked from the
    index, `rs` reads it and the orphan scan counts its pointers -- but it is no
    longer in the window the loader injects on an ordinary turn. With unbounded
    lesson growth and a bounded window that loss is arithmetic, not a design
    choice: something must leave each time something arrives.

    EVICTION ORDER: lowest salience first, oldest first within a salience tier.
    The ★ count is the index's own marker, so the ranking is read rather than
    invented, and no 3-star pointer moves while any lower-starred one remains.
    The order's dominance over each half alone is measured in the constants block
    above under `composability-requires-a-measurement`.

    Returns a report dict; ``dry_run=True`` computes it and writes nothing.
    """
    today = today or date.today()
    index = mem_dir / _MEMORY_INDEX_NAME
    report = {"ok": False, "moved": 0, "freed_chars": 0, "target": 0,
              "before": 0, "after": 0, "overflow": None, "backup": None,
              "reason": "", "moved_titles": [], "kept_top_tier": 0}
    if not index.is_file():
        report["reason"] = f"no index at {index}"
        return report
    try:
        text = index.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as err:
        report["reason"] = f"index unreadable — {type(err).__name__}: {err}"
        return report

    refuse = int(_MEMORY_INDEX_LIMIT_CHARS * _MEMORY_INDEX_REFUSE_FRACTION)
    target = refuse - reserve_chars
    report["target"] = target
    report["before"] = len(text)
    if len(text) <= target:
        report["ok"] = True
        report["after"] = len(text)
        report["reason"] = (f"index is {target - len(text):,} chars inside its "
                            f"{target:,}-char target; nothing moved")
        return report

    overflow = mem_dir / _MEMORY_OVERFLOW_NAME
    try:
        old_overflow = (overflow.read_text(encoding="utf-8")
                        if overflow.is_file() else "")
    except (OSError, UnicodeDecodeError) as err:
        report["reason"] = f"overflow unreadable — {type(err).__name__}: {err}"
        return report

    #: Parse once into records so selection and rendering cannot disagree about
    #: what a unit is. kind: "line" (verbatim), "units" (an evictable bullet),
    #: "heading" (a bold sub-heading that may be withdrawn if it empties).
    records: list[dict] = []
    section: str | None = None
    for line in text.split("\n"):
        if line.startswith("## "):
            section = line[3:].strip()
            records.append({"kind": "line", "text": line, "section": section})
            continue
        if section != _MEMORY_HEADED_SECTION:
            records.append({"kind": "line", "text": line, "section": section})
            continue
        if _MEMORY_BOLD_HEADING.match(line.strip()) is not None:
            records.append({"kind": "heading", "text": line, "section": section})
            continue
        if not _MEMORY_BULLET_RE.match(line) or not _MEMORY_LINK_RE.search(line):
            records.append({"kind": "line", "text": line, "section": section})
            continue
        prefix, units = _memory_split_units(line)
        records.append({"kind": "units", "prefix": prefix,
                        "units": [{"text": u, "moved": False} for u in units],
                        "section": section})

    #: THE COMPANION'S OWN POINTER GOES IN FIRST, so its cost is inside the
    #: measurement rather than added after the target was already met.
    if _MEMORY_OVERFLOW_NAME not in text:
        for i, rec in enumerate(records):
            if rec["kind"] == "line" and rec["text"].startswith(
                    f"## {_MEMORY_HEADED_SECTION}"):
                records.insert(i + 1, {
                    "kind": "line", "section": _MEMORY_HEADED_SECTION,
                    "text": (f"- Lessons past the loaded window, every one still "
                             f"binding: [{_MEMORY_OVERFLOW_NAME}]"
                             f"({_MEMORY_OVERFLOW_NAME}) — READ IN FULL ON `rs`.")})
                break

    candidates: list[tuple[int, date, int, int, int]] = []
    for ri, rec in enumerate(records):
        if rec["kind"] != "units":
            continue
        for ui, unit in enumerate(rec["units"]):
            sal = _memory_unit_salience(unit["text"])
            if sal < 0:
                continue          # prose on a shared line is never evictable
            when = _memory_unit_newest_date(unit["text"])
            #: ★ AN UNDATED POINTER SORTS LAST WITHIN ITS TIER, NOT FIRST, and
            #: the first version of this used `date.min` and so evicted undated
            #: pointers FIRST. That inverted a rule this file already states:
            #: `_memory_line_newest_date` records that None means NO EVIDENCE OF
            #: AGE and such a line is never archived, because "guessing an age
            #: from position in the file would archive standing material on a
            #: hunch". Sorting undated to `date.min` is exactly that guess.
            #:
            #: IT MATTERS BECAUSE THE STAR AND THE DATE ARE THE SAME VARIABLE ON
            #: THIS INDEX, measured 2026-11-21: 98 of 102 three-star pointers are
            #: dated and 65 of 66 unstarred ones are undated, phi = 0.928321,
            #: Fisher exact p = 2.750833e-40, odds ratio 833. The star convention
            #: began partway through the index's life and was never applied
            #: backwards, so an UNSTARRED pointer is usually an OLD and
            #: FOUNDATIONAL one -- `Tool constraint box`, `2 tools per claim`,
            #: `Falsification gate`, `Read the clock` -- and not a minor one.
            #:
            #: THIS DOES NOT SOLVE THAT CONFOUND and must not be described as
            #: solving it. With only 99 characters of DATED unstarred mass against
            #: 1,486 that had to be freed, the undated pointers still move today;
            #: protecting them absolutely would force 3-star evictions instead,
            #: which is strictly worse. What this ordering fixes is the
            #: DIRECTION, so that every dated pointer in a tier leaves before any
            #: undated one in the same tier. Whether those foundational lessons
            #: should carry stars is a judgement about which lessons matter, and
            #: it is the founder's, not this function's.
            #: ★ THE REAL DATE TRAVELS BESIDE THE SORT KEY, never instead of
            #: it. The first version carried only the key and recovered the
            #: undated case by comparing against the sentinel, so changing
            #: the sentinel from `date.min` to `date.max` silently made every
            #: undated pointer report as "9999-12-31" in the line the founder
            #: reads. A sentinel is a sorting device and is not the value.
            candidates.append((sal, when or date.max, ri, ui, when))
    candidates.sort(key=lambda c: (c[0], c[1], c[2], c[3]))

    def _render() -> str:
        out: list[str] = []
        for rec in records:
            if rec["kind"] in ("line", "heading"):
                out.append(rec["text"])
                continue
            kept = [u["text"] for u in rec["units"] if not u["moved"]]
            if not kept:
                continue          # the whole line emptied: drop it
            out.append(_memory_render_units(rec["prefix"], kept))
        #: A HEADING LEFT STANDING OVER NOTHING READS AS ENTRIES LOST, which is
        #: the same reasoning `archive_stale_memory_entries` applies to a dormant
        #: section's heading. Withdraw it only when nothing with a pointer
        #: survives beneath it before the next heading or section.
        pruned: list[str] = []
        for i, line in enumerate(out):
            if (_MEMORY_BOLD_HEADING.match(line.strip()) is not None
                    and not line.startswith("## ")):
                has_child = False
                for nxt in out[i + 1:]:
                    if (nxt.startswith("## ")
                            or _MEMORY_BOLD_HEADING.match(nxt.strip()) is not None):
                        break
                    if _MEMORY_LINK_RE.search(nxt):
                        has_child = True
                        break
                if not has_child:
                    continue
            pruned.append(line)
        return "\n".join(pruned)

    moved: list[tuple[int, date | None, str]] = []
    for sal, _key, ri, ui, real_when in candidates:
        if len(_render()) <= target:
            break
        records[ri]["units"][ui]["moved"] = True
        moved.append((sal, real_when, records[ri]["units"][ui]["text"]))

    new_text = _render().rstrip() + "\n"
    report["after"] = len(new_text)
    report["moved"] = len(moved)
    report["freed_chars"] = len(text) - len(new_text)
    report["kept_top_tier"] = sum(
        1 for ri, rec in enumerate(records) if rec["kind"] == "units"
        for u in rec["units"]
        if not u["moved"] and _memory_unit_salience(u["text"]) >= 3)
    report["moved_titles"] = [
        (("undated" if w is None else w.isoformat()),
         f"{s}-star",
         (_MEMORY_LINK_RE.search(t).group(1) if _MEMORY_LINK_RE.search(t)
          else t[:40]))
        for s, w, t in moved]

    if not moved:
        report["reason"] = (
            f"index is {len(text) - target:,} chars over its {target:,}-char "
            f"target and NOTHING in {_MEMORY_HEADED_SECTION} could be moved — "
            f"0 evictable pointers found")
        return report

    #: ★ NO POINTER MAY BE LOST, checked with the audit's OWN parser across the
    #: index AND the companion together, because a pointer that left one and
    #: arrived in the other has not been lost. The grouper compares the index
    #: alone, which is right for a merge and would be wrong here.
    def _pointers(*texts: str) -> list[str]:
        #: ★ THE SIBLING FILES THEMSELVES ARE EXCLUDED, and the first version of
        #: this check did not exclude them and REFUSED ITS OWN FIRST RUN: adding
        #: the companion's navigation pointer to the index takes the set from
        #: 201 to 202, which a set comparison reads as a change. A pointer TO a
        #: sibling is navigation, not a lesson, so it is not part of the set
        #: being conserved. The refusal was the right failure mode -- it left
        #: the index untouched -- and it is what found this.
        return sorted(tgt for t in texts for ln in t.splitlines()
                      for _ti, tgt, _n in _memory_index_pointers(ln)
                      if tgt not in _MEMORY_POINTER_SIBLINGS)

    body = "\n".join(
        ("- " + t.lstrip() if not _MEMORY_BULLET_RE.match(t) else t)
        for _s, _w, t in moved) + "\n"
    before_set, after_set = _pointers(text, old_overflow), _pointers(new_text, old_overflow, body)
    if before_set != after_set:
        lost = sorted(set(before_set) - set(after_set))
        gained = sorted(set(after_set) - set(before_set))
        report["reason"] = (
            f"REFUSED: relief would change the pointer set "
            f"({len(before_set)} -> {len(after_set)}); the index is unchanged. "
            f"missing: {lost[:5]} unexpected: {gained[:5]}")
        return report

    if dry_run:
        report["ok"] = True
        report["reason"] = "dry run — nothing written"
        return report

    stamp = datetime.now().astimezone().isoformat(timespec="seconds")
    header = (f"\n## Moved out of the loaded window {today.isoformat()}\n\n"
              f"{len(moved)} pointer(s) moved by `relieve_memory_index_pressure` "
              f"at {stamp} to hold {_MEMORY_INDEX_NAME} under its "
              f"{target:,}-character target. Lowest salience first, oldest first "
              f"within a tier. **Every lesson below is still in force** — it is "
              f"out of the auto-loaded window, not withdrawn.\n\n")
    try:
        backup = mem_dir / f"{_MEMORY_BACKUP_PREFIX}{datetime.now().strftime('%Y%m%dT%H%M%S')}.md"
        backup.write_text(text, encoding="utf-8")
        report["backup"] = backup.name
        if old_overflow:
            overflow.write_text(old_overflow + header + body, encoding="utf-8")
        else:
            overflow.write_text(
                f"# CDSFL Persistent Memory — FEEDBACK PAST THE LOADED WINDOW\n\n"
                f"Standing lessons moved out of {_MEMORY_INDEX_NAME} so the index "
                f"stays inside the loader's limits. **Nothing here is retired.** "
                f"The loader injects only {_MEMORY_INDEX_LIMIT_CHARS:,} characters "
                f"of the index, and past that it silently drops the NEWEST "
                f"entries — the ones a recovering session needs most — so the "
                f"index is held below that by moving the least load-bearing "
                f"pointers here. **READ THIS FILE IN FULL ON `rs`.** Every "
                f"pointer below resolves in this same folder.\n"
                + header + body, encoding="utf-8")
        report["overflow"] = overflow.name
        index.write_text(new_text, encoding="utf-8")
    except OSError as err:
        report["reason"] = f"write failed — {type(err).__name__}: {err}"
        return report

    report["ok"] = True
    report["reason"] = (f"moved {len(moved)} pointer(s) to {_MEMORY_OVERFLOW_NAME}; "
                        f"{len(text):,} -> {len(new_text):,} chars against a "
                        f"{target:,} target")
    return report


def _check_memory_index_size(audit: _MemoryIndexAudit) -> _Check:
    """The one RULING 7 check that can refuse a save."""
    threshold = int(_MEMORY_INDEX_LIMIT_CHARS * _MEMORY_INDEX_REFUSE_FRACTION)
    # THE ORIGINAL RATIONALE HERE WAS FALSIFIED, 2026-09-01. It read: "the
    # index is truncated silently, and what is dropped is the END of the file
    # — the NEWEST entries ... Nothing reports that it happened." Three claims,
    # all wrong, and wrong in the alarming direction. The loader cuts at
    # `lastIndexOf('\\n', PRe)`, so the loss is the END of the file, but the end
    # of THIS file is the March 2026 handoffs the index itself labels
    # "historical, read only if relevant" — new entries are written near the
    # top. Measured 2026-09-01: the last six lines are dated 2026-03-19 to
    # 2026-03-23, the first fifteen are dated 2026-08-30 to 2026-08-31, and the
    # entry written that night landed at line 125 of 183. Nor is it silent:
    # Rtr appends a visible "MEMORY.md is N bytes (limit: 25000)" warning into
    # the context. The condition is real and worth refusing on, but it is
    # housekeeping with announced failure, not silent loss of the newest work,
    # and saying otherwise sends a reader hunting for the wrong remedy.
    why = (
        "the loader truncates the index on EITHER limit — over "
        f"{_MEMORY_INDEX_LIMIT_CHARS} characters or over {_MEMORY_INDEX_LIMIT_LINES} "
        "lines — and what it drops is the tail, which on this file is the "
        "oldest archival material. Truncation is announced by the loader, so "
        "this is housekeeping rather than silent loss; it still refuses, "
        "because a save should not be the thing that pushes the index over."
    )
    expected = (
        f"the index under {threshold} characters AND under "
        f"{int(_MEMORY_INDEX_LIMIT_LINES * _MEMORY_INDEX_REFUSE_FRACTION)} lines, i.e. below "
        f"{_MEMORY_INDEX_REFUSE_FRACTION:.0%} of both loader limits "
        f"({_MEMORY_INDEX_LIMIT_CHARS} characters, {_MEMORY_INDEX_LIMIT_LINES} lines)"
    )
    if audit.error:
        return _Check(
            name="memory-index-headroom", passed=False, why=why, expected=expected,
            observed=f"the index could not be measured — {audit.error}",
            look_at=str(audit.path),
        )
    # THE ONE-LINE RULE NOW REFUSES, 2026-09-01 (founder ruling: make it a
    # programmatic habit, not a preference). It was reported and not enforced,
    # and the report was blind to bold-titled entries, so the rule had no force
    # at all: 40 of 132 entries were over it, the worst at 686 characters, and
    # the excess was 5,801 characters -- a quarter of the whole index. Refusing
    # here is what makes terseness structural rather than dependent on the
    # founder having the energy to insist on it.
    if audit.over_long or audit.over_long_preambles:
        worst = (audit.over_long or audit.over_long_preambles)[0]
        if audit.over_long_preambles and (
                not audit.over_long or audit.over_long_preambles[0][0] > worst[0]):
            worst = (audit.over_long_preambles[0][0],
                     f"group preamble: {audit.over_long_preambles[0][1]}")
        return _Check(
            name="memory-index-entries-are-one-line", passed=False,
            why=("an index entry is a POINTER, not the memory. Detail belongs "
                 "in the file it points at, where it costs nothing. Every "
                 "character spent elaborating in the index is charged against "
                 "the loader budget and buys nothing a reader could not get by "
                 "opening the file."),
            expected=f"every entry within {_MEMORY_ENTRY_ONE_LINE_CHARS} characters",
            observed=(f"{len(audit.over_long)} entr"
                      f"{'y is' if len(audit.over_long) == 1 else 'ies are'} over"
                      + (f" and {len(audit.over_long_preambles)} group preamble(s)"
                         if audit.over_long_preambles else "")
                      + f": longest {worst[0]} chars — {worst[1][:60]}"),
            look_at=str(audit.path),
        )
    line_threshold = int(_MEMORY_INDEX_LIMIT_LINES * _MEMORY_INDEX_REFUSE_FRACTION)
    if audit.lines >= line_threshold:
        return _Check(
            name="memory-index-headroom", passed=False, why=why, expected=expected,
            observed=(
                f"{audit.lines} lines — {audit.lines_headroom} below the "
                f"{_MEMORY_INDEX_LIMIT_LINES}-line loader limit. The LINE limit is "
                f"the binding one here; the file is {audit.chars} characters "
                f"({audit.headroom} left). Consolidate entries before saving."
            ),
            look_at=str(audit.path),
        )
    if audit.chars >= threshold:
        return _Check(
            name="memory-index-headroom", passed=False, why=why, expected=expected,
            observed=(
                f"{audit.chars} characters — {audit.headroom} left, room for about "
                f"{max(audit.entries_left, 0)} more entries. Consolidate or prune "
                "entries before saving."
            ),
            look_at=str(audit.path),
        )
    return _Check(
        name="memory-index-headroom", passed=True, why=why, expected=expected,
        observed=(f"{audit.chars} characters ({audit.headroom} left), "
                  f"{audit.lines} lines ({audit.lines_headroom} left)"),
        look_at=str(audit.path),
    )


#: WHERE sv RECORDS WHETHER ITS OWN POSTCONDITIONS PASSED. Append-only, one
#: JSON object per line, written AFTER the commit it describes -- so it is
#: necessarily not inside that commit and is carried by the next save.
_SV_COMPLETIONS_REL = "bench/tickets/sv_completions.jsonl"


def _sv_completions_path(root: Path) -> Path:
    return root / _SV_COMPLETIONS_REL


def record_sv_completion(root: Path, sha: str, clean: bool,
                         failed: Iterable[str] = ()) -> Path | None:
    """Record, as a committed FACT, whether this save finished cleanly.

    HIS RULING, 2026-10-29, annotation 4 of
    `Responses/Decisions_Awaiting_You_2026-10-29.txt`: *"Build and implement
    option 1. fr"*. Option 1 as he was given it, from
    `experimental_notes/data/morning_report_decisions.json` key `task:B29`:
    *"Have the save record whether its own conditions passed, and have the
    memory check skip back to the last save that finished cleanly"*.

    WHY A RECORD AND NOT AN INFERENCE. `_check_memory_updated` asks whether this
    session's memory is newer than the previous save. For the FIRST save of a
    session that is sound. For a FOLLOW-UP it is wrong, because the save it
    measures against is the very save whose memory it is asking to see again --
    so the gate refuses a save for lacking memory that exists. Measured: 14 of
    89 consecutive sv pairs are follow-ups inside 15 minutes, 15.7303%, Wilson
    [9.6078%, 24.6888%], and 7 of those 14 name a postcondition in their own
    subject. Producers: `scripts/how_often_is_a_second_sv_refused_2026-10-17.py`
    and `scripts/do_options_three_and_one_compose_2026-10-29.py`.

    NEVER RAISES. A save that has already committed must not be turned into a
    failure by its own bookkeeping, so every error path returns None.
    """
    try:
        path = _sv_completions_path(root)
        path.parent.mkdir(parents=True, exist_ok=True)
        row = {
            "sha": str(sha)[:40],
            "clean": bool(clean),
            "failed": sorted(str(f) for f in failed),
            "recorded": datetime.now(timezone.utc).astimezone().isoformat(),
        }
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, sort_keys=True) + "\n")
        return path
    except (OSError, TypeError, ValueError):
        return None


def unclean_sv_commits(root: Path) -> set[str]:
    """Short shas of saves RECORDED as having failed their own postconditions.

    ABSENCE IS NOT UNCLEANLINESS, and that asymmetry is deliberate. The record
    began on 2026-10-29, so every save before it has none; treating a missing
    record as unclean would walk the baseline back over the whole history on the
    first run. Only an explicit ``clean: false`` causes a skip, which means the
    check can never become WEAKER than it was before this existed -- it can only
    become better informed.

    A later record for the same sha supersedes an earlier one, so a save that
    failed and was then verified clean stops being skipped.
    """
    path = _sv_completions_path(root)
    if not path.is_file():
        return set()
    state: dict[str, bool] = {}
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return set()
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        sha = str(row.get("sha", ""))[:7]
        if sha:
            state[sha] = bool(row.get("clean", True))
    return {sha for sha, clean in state.items() if not clean}


def _previous_sv_commit(root: Path,
                        require_clean: bool = False
                        ) -> Optional[tuple[str, str, datetime]]:
    """Return (short sha, subject, commit time) of the most recent sv commit.

    ``--grep`` matches anywhere in the message, so the subject is re-checked
    here: a body line beginning "sv:" must not be mistaken for an sv commit.

    ``require_clean`` skips any save RECORDED as having failed its own
    postconditions, which is option 1 of entry B29 on his ruling of 2026-10-29.
    A save with no record at all is NOT skipped, so the resolved baseline is
    identical to the pre-2026-10-29 behaviour wherever no failure was recorded.
    """
    skip = unclean_sv_commits(root) if require_clean else set()
    out = _git(
        "log", "--grep=^sv:", "--format=%H%x1f%cI%x1f%s", "-n", "50",
        root=root, check=False,
    )
    for line in out.splitlines():
        parts = line.split("\x1f")
        if len(parts) != 3:
            continue
        sha, iso, subject = parts
        if not subject.startswith("sv:"):
            continue
        if sha[:7] in skip:
            continue
        try:
            when = datetime.fromisoformat(iso)
        except ValueError:
            continue
        return sha[:7], subject, when
    return None


def _mtime(path: Path) -> datetime:
    """Timezone-aware local modification time."""
    return datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc).astimezone()


def _check_memory_updated(root: Path, mem_dir: Optional[Path] = None) -> _Check:
    """(a) At least one memory file changed since the previous sv commit."""
    mem = _MEMORY_DIR if mem_dir is None else mem_dir
    name = "memory-updated"
    why = (
        "an sv that commits code and documents but leaves the persistent-memory "
        "folder untouched saves the work and loses the session: the next "
        "recovery reads an index that has never heard of it."
    )

    if not mem.is_dir():
        return _Check(
            name, False, why=why,
            expected=f"a persistent-memory folder at {mem}",
            observed="no such folder — the check could not be performed",
            look_at=str(mem),
        )

    try:
        prev = _previous_sv_commit(root, require_clean=True)
    except (RuntimeError, OSError, subprocess.SubprocessError) as err:
        return _Check(
            name, False, why=why,
            expected="git to report the previous sv commit's timestamp",
            observed=f"git failed — {type(err).__name__}: {err}",
            look_at="git log --grep='^sv:'",
        )

    if prev is None:
        return _Check(
            name, False, why=why,
            expected="a commit on this branch whose subject starts with 'sv:', "
                     "to measure 'modified since' against",
            observed="none found in the last 50 matching commits, so there is no "
                     "reference time — the check could not be performed, which is "
                     "not the same as passing",
            look_at="git log --grep='^sv:' --format='%h %cI %s'",
        )

    sha, subject, when = prev
    newest: Optional[tuple[Path, datetime]] = None
    for path in mem.rglob("*.md"):
        if not path.is_file():
            continue
        stamp = _mtime(path)
        if newest is None or stamp > newest[1]:
            newest = (path, stamp)

    ref = f"{sha} \"{subject[:60]}\" at {when:%Y-%m-%d %H:%M:%S %z}"
    expected = f"at least one *.md under {mem} modified after {ref}"
    #: ★ REPORT THE RESOLUTION, NOT THE RECORD SET. The first version of these
    #: 4 lines read the unclean set and announced a skip whenever it was
    #: non-empty -- so it would have claimed a skip that had not happened, and
    #: mutation 4 of 6 proved it: disabling `require_clean` in the resolver left
    #: this message asserting the skip and all 10 tests green. A producer and a
    #: consumer that each describe themselves correctly and disagree with each
    #: other is the defect shape this project has measured most often, and it
    #: had reproduced inside the repair for it.
    try:
        _unconstrained = _previous_sv_commit(root)
    except (RuntimeError, OSError, subprocess.SubprocessError):
        _unconstrained = None
    if _unconstrained is not None and _unconstrained[0] != sha:
        _passed_over = unclean_sv_commits(root)
        expected += (
            f" — the baseline SKIPPED BACK from {_unconstrained[0]}, which is "
            f"recorded as having failed its own postconditions "
            f"({', '.join(sorted(_passed_over))}), because the memory a "
            f"follow-up save is asked to produce again is the memory written "
            f"for the save it is repairing")

    if newest is None:
        return _Check(
            name, False, why=why, expected=expected,
            observed="the folder contains no .md files at all",
            look_at=str(mem),
        )

    path, stamp = newest
    if stamp > when:
        return _Check(
            name, True, why=why, expected=expected,
            observed=f"{path.name} modified {stamp:%Y-%m-%d %H:%M:%S %z}",
            look_at=str(mem),
        )

    behind = when - stamp
    hours = behind.total_seconds() / 3600.0
    return _Check(
        name, False, why=why, expected=expected,
        observed=(
            f"nothing has changed. The newest file is {path.name}, modified "
            f"{stamp:%Y-%m-%d %H:%M:%S %z} — {hours:.1f} hours BEFORE the previous "
            "sv commit. Write this session's memory, then re-run."
        ),
        look_at=str(mem),
    )


def _check_open_brain(
    root: Path,
    runner: Callable[..., Any] = subprocess.run,
    expected_root: Optional[Path] = None,
    timeout: int = _PREFLIGHT_TIMEOUT,
) -> _Check:
    """(b) Pre-flight the Open Brain capture path. WRITES NOTHING.

    The capture itself happens after the commit, where a failure is already
    too late to act on — by then the commit has landed and the store is behind
    it. So the path is proved beforehand, with two read-only probes: that
    ``import open_brain`` resolves inside the canonical checkout rather than a
    stale fork, and that the store answers. ``open_brain.cli status`` opens a
    read connection and runs ``SELECT 1``; it stores nothing.
    """
    expected = _OPEN_BRAIN_ROOT if expected_root is None else expected_root
    name = "open-brain-reachable"
    why = (
        "the sv contract names the Open Brain session summary first, and the "
        "capture runs AFTER the commit — so if the path is broken, the commit "
        "lands and the memory does not. Proving it first is the only point at "
        "which the operator can still do something about it."
    )

    probe = [
        sys.executable, "-c",
        "import open_brain, os; "
        "print(os.path.dirname(os.path.abspath(open_brain.__file__)))",
    ]
    try:
        res = runner(probe, capture_output=True, text=True, timeout=timeout, cwd=str(root))
    except Exception as err:  # noqa: BLE001 — any launch failure is a failed check
        return _Check(
            name, False, why=why,
            expected=f"`import open_brain` to resolve inside {expected}",
            observed=f"the probe could not run — {type(err).__name__}: {err}",
            look_at=str(expected),
        )
    if res.returncode != 0:
        detail = (res.stderr or res.stdout or "").strip().splitlines()
        return _Check(
            name, False, why=why,
            expected=f"`import open_brain` to resolve inside {expected}",
            observed=f"import failed (exit {res.returncode}): "
                     f"{detail[-1] if detail else 'no output'}",
            look_at=str(expected),
        )

    resolved_text = (res.stdout or "").strip()
    if not resolved_text:
        return _Check(
            name, False, why=why,
            expected=f"`import open_brain` to resolve inside {expected}",
            observed="the probe printed nothing, so the install location is unknown",
            look_at=str(expected),
        )
    resolved = Path(resolved_text)
    # Compare literally AND with symlinks resolved. An install reached through
    # a symlink is still the canonical install, and refusing a good save is
    # worse than the defect this check exists to catch. Both forms are strict
    # against a genuinely different checkout, so accepting either is safe.
    inside = resolved.is_relative_to(expected)
    if not inside:
        try:
            inside = resolved.resolve().is_relative_to(expected.resolve())
        except OSError:
            inside = False
    if not inside:
        return _Check(
            name, False, why=why,
            expected=f"`import open_brain` to resolve inside {expected}",
            observed=f"it resolves to {resolved} — a different checkout. A capture "
                     "would be written to that install's store, not this one.",
            look_at=str(resolved),
        )

    status_cmd = [sys.executable, "-m", "open_brain.cli", "status"]
    try:
        st = runner(status_cmd, capture_output=True, text=True, timeout=timeout, cwd=str(root))
    except Exception as err:  # noqa: BLE001
        return _Check(
            name, False, why=why,
            expected="`open_brain.cli status` to report a live database",
            observed=f"the status probe could not run — {type(err).__name__}: {err}",
            look_at=str(resolved),
        )
    if st.returncode != 0:
        detail = (st.stderr or st.stdout or "").strip().splitlines()
        return _Check(
            name, False, why=why,
            expected="`open_brain.cli status` to report a live database",
            observed=f"the store did not answer (exit {st.returncode}): "
                     f"{detail[-1] if detail else 'no output'}",
            look_at=str(resolved),
        )

    first = (st.stdout or "").strip().splitlines()
    return _Check(
        name, True, why=why,
        expected=f"`import open_brain` inside {expected}, and a live store",
        observed=f"resolved to {resolved}; {first[0] if first else 'store answered'}",
        look_at=str(resolved),
    )


def _atomic_write_bytes(target: Path, payload: bytes) -> None:
    """Replace ``target`` atomically, so an interrupted sync cannot truncate it."""
    tmp = target.with_name(target.name + ".sv-tmp")
    tmp.write_bytes(payload)
    os.replace(tmp, target)


def _reconcile_tracker(
    root: Path,
    desktop: Optional[Path] = None,
    *,
    apply: bool = True,
    allow_overwrite: bool = False,
) -> _Check:
    """(c) Make the two operational-tracker copies agree — RULING 3.

    The founder inverted the direction on 2026-08-05: the REPO copy is
    canonical, the Desktop copy is the mirror. So sv refreshes the Desktop
    copy from the repo.

    The Desktop copy has been the hand-edited one for months, which makes a
    blind repo -> Desktop copy a data-loss mechanism — the exact class of
    failure this programme exists to remove. So the sync is one-directional
    AND conditional: it runs only when the repo copy is the newer of the two
    (or they already agree). If the DESKTOP copy is newer it is left alone and
    the save is refused, because the only safe reading of "newer on the mirror"
    is "somebody edited the mirror and the edit is not in the repo yet".

    Which case fired is printed every time. ``apply=False`` reports the case
    without writing anything.
    """
    desk = _TRACKER_DESKTOP if desktop is None else desktop
    repo = root / _TRACKER_MIRROR_REL
    name = "tracker-copies-agree"
    why = (
        "the tracker is the first thing read after a compaction. If the two "
        "copies disagree, the next session's resume pointer depends on which "
        "file it happens to open."
    )
    expected = f"{repo} (canonical) and {desk} (mirror) byte-identical"
    mode = "" if apply else " [check only — nothing written]"

    def say(case: str, detail: str) -> None:
        print(f"  Tracker: {case}{mode} — {detail}")

    if not repo.exists() and not desk.exists():
        say("NEITHER-PRESENT", "no tracker on either side; not a CDSFL working tree")
        return _Check(
            name, True, why=why, expected=expected,
            observed="neither copy exists", look_at=str(repo),
        )

    if not repo.exists():
        say("CANONICAL-MISSING", f"the canonical copy is absent: {repo}")
        return _Check(
            name, False, why=why, expected=expected,
            observed=(
                f"the canonical repo copy is missing while the Desktop mirror "
                f"exists ({desk}). sv will NOT promote the mirror into the repo "
                "for you — that would commit unreviewed content. Copy it in and "
                "stage it yourself."
            ),
            look_at=str(repo),
        )

    repo_bytes = repo.read_bytes()

    if not desk.exists():
        if apply:
            desk.parent.mkdir(parents=True, exist_ok=True)
            _atomic_write_bytes(desk, repo_bytes)
            say("MIRROR-CREATED", f"wrote {len(repo_bytes)} bytes to {desk} from the canonical copy")
        else:
            say("MIRROR-MISSING", f"would create {desk} from the canonical copy")
        return _Check(
            name, True, why=why, expected=expected,
            observed=f"Desktop mirror was absent; {'created' if apply else 'would be created'} from {repo}",
            look_at=str(desk),
            wrote=str(desk) if apply else "",
        )

    try:
        desk_bytes = desk.read_bytes()
    except (PermissionError, OSError) as exc:
        # Content unreadable, metadata available — see _check_tracker_mirror. This
        # reconciler exists to REFRESH the Desktop copy FROM the repo, and the repo
        # copy is canonical by founder ruling 2026-08-06, so the read was only ever
        # a safety check against clobbering a newer Desktop edit. mtime answers that
        # question without reading a byte, and write() is permitted, so the save can
        # complete DETERMINISTICALLY instead of reporting an unknown.
        try:
            desk_mtime = desk.stat().st_mtime
            repo_mtime = repo.stat().st_mtime
        except (PermissionError, OSError):
            say("UNMEASURABLE", "cannot read or stat the Desktop tracker")
            return _Check(
                name, True, why=why, expected=expected,
                observed=(f"NOT COMPARED - {desk} is wholly inaccessible to this "
                          "process. The REPO copy is canonical and unaffected."),
                look_at=str(desk),
            )
        if desk_mtime > repo_mtime + 1:
            say("DESKTOP-NEWER", "refusing to overwrite a newer Desktop copy")
            return _Check(
                name, False, why=why, expected=expected,
                observed=(f"The Desktop copy is NEWER than the repo copy and its "
                          f"content cannot be read to merge. Resolve by hand: the "
                          f"repo copy is canonical, so confirm nothing is only on "
                          f"the Desktop before it is overwritten."),
                look_at=str(desk),
            )
        if apply:
            try:
                desk.write_bytes(repo_bytes)
            except (PermissionError, OSError) as werr:
                # RE-MEASURED 2026-08-26: stat(), read() AND overwrite all SUCCEED.
                # The 2026-08-25 observation -- create-new and stat permitted,
                # read and overwrite denied, 6 of 6 -- no longer holds. Access was
                # evidently granted in between.
                #
                # THE CLAIM WAS RECORDED IN FIVE PLACES and each lent authority to
                # the others, so it was repeated to the founder three times in one
                # day without being retested. A measurement of a permission is a
                # measurement of a MOMENT, not a property.
                #
                # This branch is retained deliberately. The write is ATTEMPTED every
                # save and this path runs only if it actually fails, so the code was
                # always right; only the comment asserted a permanent state.
                #
                # That is a definite, explainable state, not an unknown one, and the
                # save must report it as such and COMPLETE. The repo copy is canonical
                # by founder ruling 2026-08-06; a convenience mirror that cannot be
                # written is not a reason to fail a save of canonical state.
                say("MIRROR-NOT-WRITABLE",
                    f"cannot refresh the Desktop copy: {type(werr).__name__}")
                return _Check(
                    name, True, why=why, expected=expected,
                    observed=(f"NOT REFRESHED - {desk} cannot be overwritten by this "
                              f"process ({type(werr).__name__}). The Desktop copy is "
                              f"therefore STALE from this save onward. The repo copy "
                              f"is canonical and is fully saved. Re-sync by hand, or "
                              f"grant this process write access to ~/Desktop."),
                    look_at=str(desk),
                )
            say("REFRESHED", "Desktop copy rewritten from the canonical repo copy")
            return _Check(
                name, True, why=why, expected=expected,
                observed=(f"refreshed from the repo copy ({len(repo_bytes)} bytes); "
                          "content comparison unavailable, mtime confirmed the repo "
                          "copy was not older"),
                look_at=str(desk), wrote=str(desk),
            )
        return _Check(
            name, True, why=why, expected=expected,
            observed="would refresh the Desktop copy from the canonical repo copy",
            look_at=str(desk),
        )
    if desk_bytes == repo_bytes:
        say("IN-SYNC", "both copies are byte-identical")
        return _Check(
            name, True, why=why, expected=expected,
            observed=f"identical, {len(repo_bytes)} bytes", look_at=str(repo),
        )

    repo_mtime = _mtime(repo)
    desk_mtime = _mtime(desk)
    repo_lines = repo_bytes.decode("utf-8", "replace").splitlines()
    desk_lines = desk_bytes.decode("utf-8", "replace").splitlines()
    diff = _tracker_diff(repo_lines, desk_lines, "repo (canonical)", "Desktop (mirror)")
    only_repo = sum(1 for line in diff if line.startswith("-"))
    only_desk = sum(1 for line in diff if line.startswith("+"))
    stat = (
        f"{len(repo_lines)} lines / {len(repo_bytes)} bytes in the repo copy "
        f"(modified {repo_mtime:%Y-%m-%d %H:%M:%S}) vs "
        f"{len(desk_lines)} lines / {len(desk_bytes)} bytes on the Desktop "
        f"(modified {desk_mtime:%Y-%m-%d %H:%M:%S}); "
        f"{only_repo} line(s) only in the repo, {only_desk} only on the Desktop"
    )

    # The ruling authorises a sync only when the repo copy is NEWER, or when the
    # two already agree. A tie — different content, identical mtime — is neither.
    # Nothing there shows which side carries the later edit, so overwriting on a
    # tie would be a guess with data loss as its downside. Ties refuse.
    repo_is_newer = repo_mtime > desk_mtime
    tie = repo_mtime == desk_mtime

    if not repo_is_newer and not allow_overwrite:
        case = "REFUSED-SAME-MTIME" if tie else "REFUSED-DESKTOP-NEWER"
        headline = (
            "THE TWO COPIES DIFFER BUT CARRY THE SAME MODIFICATION TIME."
            if tie else
            "THE DESKTOP COPY IS NEWER THAN THE CANONICAL REPO COPY."
        )
        reason = (
            [
                "Neither side can be shown to hold the later edit, so sv will not",
                "guess. Compare them and copy the winning content into the repo.",
            ] if tie else [
                "Refusing to overwrite it: the likeliest explanation is a hand edit",
                "that has not been carried into the repo, and copying over it would",
                "destroy that edit.",
            ]
        )
        say(case, "the Desktop copy was NOT touched")
        _tracker_warn([
            headline,
            *reason,
            f"Canonical (repo): {repo}",
            f"  {len(repo_lines)} lines, {len(repo_bytes)} bytes, modified {repo_mtime:%Y-%m-%d %H:%M:%S}",
            f"Mirror (Desktop): {desk}",
            f"  {len(desk_lines)} lines, {len(desk_bytes)} bytes, modified {desk_mtime:%Y-%m-%d %H:%M:%S}",
            f"Differing lines: {only_repo} only in the repo, {only_desk} only on the Desktop.",
            *([f"  {line}" for line in diff[:10]]),
            *([f"  … and {len(diff) - 10} more differing line(s)"] if len(diff) > 10 else []),
            "TO FIX: carry the Desktop content into the repo copy and stage it, or —",
            f"if the Desktop content is genuinely to be discarded — re-run with "
            f"{_FLAG_OVERWRITE_DESKTOP}.",
        ])
        return _Check(
            name, False, why=why, expected=expected,
            observed=(
                "they differ and the repo copy is NOT the newer one "
                + ("(both carry the same modification time)" if tie
                   else "(the DESKTOP copy is newer)")
                + ", so sv refused to overwrite the Desktop copy. " + stat
            ),
            look_at=f"diff '{repo}' '{desk}'",
            override=_FLAG_OVERWRITE_DESKTOP,
        )

    if not repo_is_newer:
        # Explicitly overridden. Keep the discarded content recoverable — an
        # override is a decision to proceed, not a decision to be unable to
        # change your mind.
        which = "same-mtime" if tie else "newer"
        written = ""
        if apply:
            backup = desk.with_name(
                f"{desk.name}.superseded-{datetime.now():%Y%m%dT%H%M%S}"
            )
            _atomic_write_bytes(backup, desk_bytes)
            _atomic_write_bytes(desk, repo_bytes)
            written = f"{desk} (previous contents kept at {backup})"
            say(
                "OVERWROTE-DESKTOP",
                f"{_FLAG_OVERWRITE_DESKTOP} was passed; the {which} Desktop copy was "
                f"replaced from the repo. Previous contents saved to {backup}",
            )
        else:
            say(
                "WOULD-OVERWRITE-DESKTOP",
                f"{_FLAG_OVERWRITE_DESKTOP} was passed; a real run would replace the "
                f"{which} Desktop copy (keeping a .superseded- backup)",
            )
        return _Check(
            name, True, why=why, expected=expected,
            observed=f"the {which} Desktop copy was overwritten under "
                     f"{_FLAG_OVERWRITE_DESKTOP}. " + stat,
            look_at=str(desk),
            wrote=written,
        )

    # The repo copy is newer, so refreshing the mirror is the ruling-3 direction
    # and needs no override. It is still an OVERWRITE of a file a human edits by
    # hand, and mtime ordering is a weak guard: `git checkout`, `git pull`,
    # `git stash`, or any agent editing the repo tracker makes the repo copy
    # newer without the Desktop copy having been carried across. This branch
    # shipped without the `.superseded-` backup its sibling three lines above
    # takes, so a hand edit could be destroyed while the run reported success —
    # a data-loss path introduced by the very change meant to stop the two
    # copies drifting. Back it up here too. Same pattern, same naming, so a
    # recovering operator finds the backup in the same place either way.
    if apply:
        backup = desk.with_name(
            f"{desk.name}.superseded-{datetime.now():%Y%m%dT%H%M%S}"
        )
        _atomic_write_bytes(backup, desk_bytes)
        _atomic_write_bytes(desk, repo_bytes)
        say(
            "MIRROR-REFRESHED",
            f"the repo copy is newer; {desk} was refreshed from it. "
            f"Previous contents saved to {backup}",
        )
    else:
        say("MIRROR-STALE", f"the repo copy is newer; a real run would refresh {desk} "
                            f"(keeping a .superseded- backup)")
    # HOISTED OUT OF THE F-STRING, 2026-09-07. A MULTI-LINE expression inside a
    # replacement field is PEP 701 and parses only on Python 3.12+. Below that it
    # is "unterminated string literal" at this line, and 14 test files import this
    # module, so the whole suite fails to COLLECT on any interpreter under 3.12.
    # This machine carries 3.11.2 and a system 3.9.6 alongside the 3.13 on PATH,
    # and the project declares no minimum version anywhere. Rendered text
    # unchanged; verified by comparing both forms' output.
    _mirror_action = ('refreshed, with a .superseded- backup of the previous contents'
                      if apply else 'left alone (check only)')
    return _Check(
        name, True, why=why, expected=expected,
        observed=f"the repo copy was the newer one; the Desktop mirror was "
                 f"{_mirror_action}. " + stat,
        look_at=str(desk),
        wrote=str(desk) if apply else "",
    )


def _alert_field(label: str, text: str) -> list[str]:
    """Wrap one labelled field of the alert so it stays readable in a terminal."""
    lead = f"     {label:<14}"
    body = textwrap.wrap(text, width=72) or [""]
    return [lead + body[0]] + [" " * len(lead) + line for line in body[1:]]


def _print_save_alert(
    failed: list[_Check], total: int, refusing: bool, checking: bool = False,
    wrote: Optional[list[str]] = None,
) -> None:
    """The RULING 4 alert. Loud, on stderr, and actionable.

    It names the check, what it expected, what it observed, where to look and
    which flag overrides it — because "something is missing" gives nobody
    anything to fix.
    """
    # See _tracker_warn: order the alert against the evidence it cites, or a
    # redirected run prints the verdict before the measurements.
    sys.stdout.flush()
    bar = "#" * 74
    err = sys.stderr
    print(bar, file=err)
    if checking:
        # A rehearsal neither refuses nor allows anything: it measures. Saying
        # "REFUSED" here would report an event that did not happen.
        print(f"  --check-save: THE SAVE IS INCOMPLETE — {len(failed)} of {total} "
              "checks FAILED", file=err)
        print("  This is a report. Nothing was written and nothing was committed.",
              file=err)
    elif refusing:
        print(f"  sv REFUSED TO SAVE — {len(failed)} of {total} completeness checks FAILED",
              file=err)
        # Report what the pre-flight actually did. The tracker reconciliation
        # (ruling 3) runs inside the pre-flight and can rewrite the Desktop
        # mirror before a later check refuses, so a blanket "nothing was
        # rewritten" would be a claim this function never checked.
        if wrote:
            print("  NOTHING WAS COMMITTED and no file in the repository was rewritten,",
                  file=err)
            print(f"  but the pre-flight DID write {len(wrote)} file(s) before refusing:",
                  file=err)
            for path in wrote:
                print(f"    {path}", file=err)
        else:
            print("  NOTHING WAS COMMITTED AND NO DOCUMENT WAS REWRITTEN.", file=err)
    else:
        print(f"  INCOMPLETE SAVE ALLOWED — {len(failed)} of {total} completeness checks FAILED",
              file=err)
        print(f"  {_FLAG_ALLOW_INCOMPLETE} was passed, so these are warnings, not refusals.",
              file=err)
    print(bar, file=err)
    for check in failed:
        print("", file=err)
        print(f"  [FAIL] {check.name}", file=err)
        for line in _alert_field("WHY IT FIRED:", check.why):
            print(line, file=err)
        for line in _alert_field("EXPECTED:", check.expected):
            print(line, file=err)
        for line in _alert_field("OBSERVED:", check.observed):
            print(line, file=err)
        if check.look_at:
            for line in _alert_field("LOOK AT:", check.look_at):
                print(line, file=err)
        for line in _alert_field("OVERRIDE:", check.override):
            print(line, file=err)
    print("", file=err)
    print("  An alert is an opportunity, not an obstacle: it says a step of the save", file=err)
    print("  did not happen. Fix the step and re-run. If a check fired on a save you", file=err)
    print("  know IS complete, the CHECK is the defect — repair it in", file=err)
    print("  scripts/cdsfl_sv.py rather than reaching for the override again.", file=err)
    print(bar, file=err)
    err.flush()


def _recovery_guard_module(root: Path):
    """The A23 guard, imported BY PATH so its parser and ceiling are not copied.

    THE DEPENDENCY DIRECTION IS DELIBERATE AND IS THE LESSER OF 2 EVILS. Reaching
    into a test module from production code is ordinarily backwards. The
    alternative here is a SECOND parser for the SESSION STATE block and a SECOND
    copy of `MAX_COMMITS_BEHIND`, and this project's record is explicit about
    which of those 2 costs more: a producer and a consumer that each describe
    themselves correctly and disagree with each other is the shape
    `execute-do-not-grep` was written for, and 4 defects have been found that way.
    `sv_postconditions` already treats this exact file as a known path, so this
    adds no new coupling -- it uses the coupling that is already there.

    Returns None if the file is absent, which is a real case: a `git archive`
    export carries no `bench/tests`.
    """
    path = root / "bench" / "tests" / "test_recovery_session_state_is_current_2026-09-11.py"
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location("_a23_guard", path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception:                                      # noqa: BLE001
        return None
    return mod


def _check_recovery_currency(root: Path, *, commits_this_save_will_add: int = 1,
                             recovery: Optional[Path] = None) -> _Check:
    """(e) The newest SESSION STATE block will still be current AFTER this save.

    HIS RULING, 2026-10-19, on entry B29: *"Verdict: Option 3."* Option 3 as he
    was given it reads *"Run the staleness check BEFORE invoking the save rather
    than after it refuses. Costs under a third of a second and turns 2 saves
    into 1."*

    WHAT IT PREVENTS, MEASURED. The A23 currency condition is checked AFTER the
    commit, by `sv_postconditions.recovery_block_passes_its_own_guard`. When it
    fails, the commit is already in the object store, so the remedy is to write
    the block and save again -- and `memory-updated` then refuses that second
    save, because its baseline is the save whose memory it is being asked to
    produce again. 7 of the 14 sub-15-minute follow-up saves in this repository's
    history name exactly this condition. Producer:
    `scripts/do_options_three_and_one_compose_2026-10-29.py`.

    THE MARGIN IS THE WHOLE POINT AND IS WHY THIS IS NOT JUST THE POSTCONDITION
    MOVED EARLIER. Pre-commit, HEAD is `commits_this_save_will_add` commits
    behind where it will be when the postcondition runs. A block sitting at
    exactly the ceiling therefore PASSES here and FAILS there -- which is the
    defect B29 describes, displaced by 1 commit rather than repaired. So the
    predicate is `behind + commits_this_save_will_add <= ceiling`, not
    `behind <= ceiling`.

    IT REPORTS RATHER THAN REFUSES WHERE IT CANNOT ANSWER. No guard file, no
    git, no resolvable sha: each is stated as not-performed, which is not the
    same as passing, and matches how `_check_memory_updated` treats the same
    situation.

    `recovery` POINTS THE BORROWED PARSER AT A DIFFERENT FILE, which is what
    makes this testable. The guard reads a module-global path derived from its
    own location, so without this the check could only ever be exercised against
    the live `resources/RECOVERY.md` -- and a check that can only be run against
    live state is a check whose branches no test reaches. `importlib` hands back
    a FRESH module object per call, so setting the global here cannot leak into
    the guard's own run under pytest.
    """
    name = "recovery-currency"
    why = (
        "the A23 currency condition is verified AFTER the commit, so a stale "
        "block costs a second save -- and the memory baseline then refuses that "
        "second save for lacking memory that already exists. Checking it here "
        "turns 2 saves into 1, which is his ruling of 2026-10-19 on entry B29."
    )
    guard = _recovery_guard_module(root)
    if guard is None or not hasattr(guard, "_newest_block"):
        return _Check(
            name, True, why=why,
            expected="the A23 guard file, to borrow its parser and its ceiling",
            observed="not importable in this clone — not performed, and not "
                     "treated as a refusal, because a git-archive export "
                     "legitimately carries no bench/tests",
            look_at="bench/tests/test_recovery_session_state_is_current_2026-09-11.py",
        )
    if recovery is not None:
        guard.RECOVERY = recovery
    ceiling = int(getattr(guard, "MAX_COMMITS_BEHIND", 60))
    try:
        _when, body = guard._newest_block()
    except (AssertionError, OSError) as err:
        return _Check(
            name, False, why=why,
            expected="a SESSION STATE block in resources/RECOVERY.md",
            observed=f"could not read one — {type(err).__name__}: {err}",
            look_at="resources/RECOVERY.md",
        )
    shas = re.findall(r"`([0-9a-f]{7,40})`", body)
    best = None
    for sha in shas[:4]:
        r = subprocess.run(["git", "rev-list", "--count", f"{sha}..HEAD"],
                           cwd=root, capture_output=True, text=True, timeout=30)
        if r.returncode == 0 and r.stdout.strip().isdigit():
            n = int(r.stdout.strip())
            best = n if best is None else min(best, n)
    if best is None:
        return _Check(
            name, True, why=why,
            expected="at least 1 commit named in the newest block to resolve here",
            observed=(f"the newest block names no commit at all — not "
                      f"performed, so not a refusal"
                      if not shas else
                      f"none of the commits it names ({shas[:4]}) resolves in "
                      f"this clone — not performed, so not a refusal"),
            look_at="resources/RECOVERY.md",
        )
    after = best + commits_this_save_will_add
    ok = after <= ceiling
    return _Check(
        name, ok, why=why,
        expected=f"the newest SESSION STATE at most {ceiling} commits behind HEAD "
                 f"AFTER this save adds {commits_this_save_will_add}, i.e. at most "
                 f"{ceiling - commits_this_save_will_add} behind now",
        observed=f"{best} behind now, {after} after this save"
                 + ("" if ok else
                    f" — over the ceiling of {ceiling}. Write a new SESSION STATE "
                    f"block in resources/RECOVERY.md FIRST, then run sv once. "
                    f"That is his Option 3 and it is why this check is here "
                    f"rather than after the commit."),
        look_at="resources/RECOVERY.md",
    )


def _preflight_completeness(
    root: Path,
    *,
    apply: bool = True,
    allow_incomplete: bool = False,
    allow_overwrite_desktop: bool = False,
    checking: bool = False,
    mem_dir: Optional[Path] = None,
    desktop: Optional[Path] = None,
    runner: Callable[..., Any] = subprocess.run,
) -> bool:
    """Run every completeness check and report. Returns True if all passed.

    ``apply=False`` makes the whole pass read-only: the tracker case is
    reported but no file is written anywhere. ``checking=True`` additionally
    says the run is a rehearsal, so the alert reports the measurement instead
    of announcing a refusal that did not happen.
    """
    print()
    print("Save-completeness pre-flight (founder rulings 3, 4 and 7, 2026-08-05):")

    # AGE THE INDEX OUT BEFORE MEASURING IT, so a save is never refused for a
    # condition this mechanism can clear by itself (2026-10-03, founder
    # instruction: "Make it mechanical so it functions in the originally
    # envisaged way after a sv and/or a commit is run").
    #
    # IT RUNS BEFORE THE AUDIT DELIBERATELY. `_check_memory_index_size` is the one
    # check that can refuse, and refusing while holding the means to fix the cause
    # is the shape this project's own record names: commit f269453, 2026-09-20,
    # "sv measured, printed, and exited 0 anyway. 7 of its last 13 repairs are that
    # one shape." Measuring harder was never the missing half.
    #
    # It honours `apply`: with apply=False the whole pass is read-only, so this
    # computes its report and writes nothing, exactly like the tracker case.
    _mem_dir = _MEMORY_DIR if mem_dir is None else mem_dir
    _arch = archive_stale_memory_entries(_mem_dir, dry_run=not apply)
    if _arch.get("moved"):
        _verb = "would move" if not apply else "moved"
        print(f"  memory index: {_verb} {_arch['moved']} entry/entries older than "
              f"{_MEMORY_WINDOW_DAYS} days, freeing {_arch['freed_chars']:,} chars"
              f" ({_arch['kept_undated']} undated entry/entries kept — an undated "
              f"pointer carries no evidence of age)")

    # THE SECOND RELIEF, AND IT ATTACKS THE OTHER BUDGET. The trim above frees
    # CHARACTERS by ageing entries out. On 2026-10-29 the binding budget was
    # LINES, the trim could free none of them -- "nothing older than 30 days in
    # Project State" -- and 1 line remained before the audit refuses the save.
    # Grouping same-date Project State entries frees lines and moves no pointer.
    # Ordered AFTER the trim so an entry about to be archived is not first merged
    # onto a shared line; both key on the date, so a merged line ages as one.
    _grp = group_dated_index_entries(_mem_dir, dry_run=not apply)
    if _grp.get("merged"):
        _gverb = "would merge" if not apply else "merged"
        print(f"  memory index: {_gverb} {_grp['merged']} same-date "
              f"{_MEMORY_GROUPABLE_SECTION} entry/entries onto shared lines, "
              f"freeing {_grp['freed_lines']} line(s) and "
              f"{_grp['freed_chars']:,} chars — 0 pointers moved")
    elif not _grp.get("ok"):
        print(f"  memory index: grouping did not run — {_grp['reason']}")
        if _arch.get("archive"):
            print(f"                -> {_arch['archive']}")
        if _arch.get("backup"):
            print(f"                backup: {_arch['backup']}")
    elif not _arch.get("ok"):
        print(f"  memory index: archive step did not run — {_arch.get('reason')}")

    # THE THIRD RELIEF, ON HIS RULING OF 2026-10-29: *"Group them as you
    # suggest. fr"*. The 2 above cannot reach `Feedback`, which was 78 of the
    # 149 entry-lines and ages by design never, so the line budget would have
    # gone on binding however often the other 2 ran. This keys on the bold
    # sub-headings the index already carries, so it collapses a grouping the
    # founder's own index asserts rather than inventing one. Ordered LAST
    # because it touches a section neither of the other 2 reads, so no ordering
    # dependency exists between them -- stated rather than assumed.
    _fgrp = group_feedback_index_entries(_mem_dir, dry_run=not apply)
    if _fgrp.get("merged"):
        _fverb = "would merge" if not apply else "merged"
        print(f"  memory index: {_fverb} {_fgrp['merged']} {_MEMORY_HEADED_SECTION} "
              f"bullet(s) under their own bold sub-headings, freeing "
              f"{_fgrp['freed_lines']} line(s) and {_fgrp['freed_chars']:,} chars "
              f"— 0 pointers moved")
    elif not _fgrp.get("ok"):
        print(f"  memory index: Feedback grouping did not run — {_fgrp['reason']}")

    # ★ THE FOURTH RELIEF, AND THE FIRST THAT CAN REACH THE SECTION THE PRESSURE
    # IS IN — his instruction of 2026-11-21: *"sv should be trimming itself
    # automatically so it never becomes full. That was always the intent."*
    #
    # The 3 above are automatic and have been since 2026-10-03, so his memory of
    # the design is right; their SCOPE was the defect. On 2026-11-21 all 3 freed
    # 0 characters while the index sat 14 characters from refusing a save, because
    # ageing reaches 1,566 of 24,486 characters and `Feedback` holds 19,850 of
    # them and is excluded by design. Ordered LAST so it only ever moves what the
    # 3 cheaper, loss-free reliefs could not free by ageing or grouping.
    _rel = relieve_memory_index_pressure(_mem_dir, dry_run=not apply)
    if _rel.get("moved"):
        _rverb = "would move" if not apply else "moved"
        print(f"  memory index: {_rverb} {_rel['moved']} lowest-salience "
              f"{_MEMORY_HEADED_SECTION} pointer(s) to {_MEMORY_OVERFLOW_NAME}, "
              f"{_rel['before']:,} -> {_rel['after']:,} chars against a "
              f"{_rel['target']:,} target — 0 pointers lost, "
              f"{_rel['kept_top_tier']} 3-star pointer(s) kept in the window")
        for _when, _tier, _title in _rel["moved_titles"][:6]:
            print(f"                - {_tier} {_when}  {_title}")
        if len(_rel["moved_titles"]) > 6:
            print(f"                ... and {len(_rel['moved_titles']) - 6} more; "
                  f"the full list is in {_MEMORY_OVERFLOW_NAME}")
    elif not _rel.get("ok"):
        print(f"  memory index: pressure relief did not run — {_rel['reason']}")

    audit = _audit_memory_index(_mem_dir)

    checks = [
        _check_memory_updated(root, mem_dir=mem_dir),
        _check_open_brain(root, runner=runner),
        _reconcile_tracker(
            root, desktop=desktop, apply=apply,
            allow_overwrite=allow_overwrite_desktop,
        ),
        _check_memory_index_size(audit),
        _check_recovery_currency(root),
    ]

    _print_memory_index_report(audit)
    print()
    for check in checks:
        print(f"  [{'PASS' if check.passed else 'FAIL'}] {check.name}: {check.observed}")

    failed = [c for c in checks if not c.passed]
    if failed:
        _print_save_alert(
            failed, len(checks),
            refusing=not allow_incomplete, checking=checking,
            wrote=[c.wrote for c in checks if c.wrote],
        )
    else:
        print(f"  All {len(checks)} completeness checks passed.")
    return not failed


# ── Main ──────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(description="CDSFL State Save")
    parser.add_argument("--dry-run", action="store_true", help="Print without writing")
    parser.add_argument("--commit", action="store_true", help="Stage and commit sv files")
    parser.add_argument("--push", action="store_true", help="Push after commit (implies --commit)")
    parser.add_argument("-m", "--message", help="Commit message (default: auto-generated)")
    parser.add_argument(
        "--no-auto-stage",
        action="store_true",
        help="Do not auto-stage untracked files under whitelisted project "
             "directories; require manual `git add` before sv.",
    )
    parser.add_argument(
        "--no-validate-message",
        action="store_true",
        help="Skip the check that every path named in the commit message "
             "is either staged or already tracked.",
    )
    parser.add_argument(
        "--check-save",
        action="store_true",
        help="Run the save-completeness checks, print the report, and exit. "
             "Writes nothing and commits nothing. Exit 0 if the save is "
             "complete, 1 if any check failed. Reports the measurement, so "
             "--allow-incomplete-save does not change the exit code.",
    )
    parser.add_argument(
        _FLAG_ALLOW_INCOMPLETE,
        action="store_true",
        help="Commit even though the save is incomplete. The alert is still "
             "printed; the failures become warnings. For deliberate omissions.",
    )
    parser.add_argument(
        _FLAG_OVERWRITE_DESKTOP,
        action="store_true",
        help="Refresh the Desktop operational-tracker copy from the repo even "
             "when the Desktop copy is NEWER. Discards the newer Desktop "
             "content (a .superseded- backup is kept beside it).",
    )
    args = parser.parse_args()

    if args.push:
        args.commit = True

    root = repo_root()
    print(f"CDSFL State Save — {timestamp_iso()}")
    print(f"Repository: {root}")
    print()

    # Gather data
    print("Collecting git state...", end=" ", flush=True)
    gs = git_state()
    print("done")

    print("Counting tests...", end=" ", flush=True)
    tests = test_count()
    print(f"{tests if tests else 'failed'}")

    print("Reading experiment logs...", end=" ", flush=True)
    exp = latest_experiment()
    print(f"Exp {exp['number']}" if exp else "none found")

    # 0. Save-completeness pre-flight (RULINGS 3, 4, 7 — founder, 2026-08-05).
    #    Runs BEFORE anything is written, so a refusal leaves the tree exactly
    #    as it found it. --check-save is the read-only rehearsal; --dry-run
    #    skips it entirely, because a dry run cannot produce the incomplete
    #    commit the checks exist to prevent.
    if args.check_save or (args.commit and not args.dry_run):
        complete = _preflight_completeness(
            root,
            apply=not args.check_save,
            checking=args.check_save,
            allow_incomplete=args.allow_incomplete_save,
            allow_overwrite_desktop=args.overwrite_newer_desktop_tracker,
        )
        if args.check_save:
            print()
            print("--check-save: nothing was written and nothing was committed.")
            sys.exit(0 if complete else 1)
        if not complete and not args.allow_incomplete_save:
            sys.exit(1)

    print()

    # 1. Generate CURRENT_STATE.md
    #    will_commit tells the generator this file is about to be swept into an
    #    sv commit, so its git block must label itself as a pre-commit snapshot.
    will_commit = args.commit and not args.dry_run
    state_content = generate_current_state(gs, tests, exp, root, will_commit=will_commit)
    if not will_commit:
        #    Without a commit the label above would be untrue, but the file needs one: a
        #    later commit takes it along, and its "Last commit" is then the one before.
        #    Until 2026-12-24 it had none, and a board test refused the next commit.
        state_content = state_content.replace(
            "## Git\n",
            "## Git\n\n"
            "> **NOT CURRENT TRUTH ONCE ANYTHING IS COMMITTED.** This file was written\n"
            f"> without a commit of its own, after `{gs['last_hash']}`, the \"Last commit\"\n"
            "> below, and it still describes that one when a later commit carries it.\n", 1)
    state_path = root / "docs" / "CURRENT_STATE.md"

    if args.dry_run:
        print("=== CURRENT_STATE.md (dry run) ===")
        print(state_content[:500])
        print("...")
    else:
        state_path.parent.mkdir(parents=True, exist_ok=True)
        state_path.write_text(state_content, encoding="utf-8")
        print(f"Written: {state_path}")

    # 2. Update timestamps
    onboarding = root / "resources" / "ONBOARDING.md"
    recovery = root / "resources" / "RECOVERY.md"

    # Timestamps are written AFTER the body updates below, so they can
    # report whether the body actually changed. Stamping first is what
    # made the date a claim the file could not support.

    # 3. Update experiment summary in ONBOARDING.md (skips if manual content present)
    #    REPAIR S4: record what the update function ACTUALLY returned so the
    #    closing summary can report it, instead of re-asserting success from
    #    the loop condition.
    preserved_note = "manual content preserved, auto-block NOT regenerated"
    if exp:
        if update_onboarding_experiment(onboarding, exp, root, dry_run=args.dry_run):
            print(f"Updated experiment summary: {onboarding}")
            onboarding_status = "regenerated"
        else:
            # Distinguish "unchanged" from "preserved manual content"
            onboarding_status = "unchanged"
            if onboarding.exists() and _ONBOARDING_MARKER_START in onboarding.read_text():
                text = onboarding.read_text()
                if _has_manual_content(text, _ONBOARDING_MARKER_START,
                                       _ONBOARDING_MARKER_END, _ONBOARDING_PLACEHOLDER):
                    print(f"Preserved manual content: {onboarding}")
                    onboarding_status = preserved_note
                else:
                    print(f"Experiment summary unchanged: {onboarding}")
            else:
                print(f"Experiment summary unchanged: {onboarding}")
    else:
        print("No experiment data — skipping ONBOARDING.md experiment update")
        onboarding_status = "not attempted (no experiment data found)"

    # 4. Update pending work in RECOVERY.md (skips if manual content present)
    if update_recovery_pending(recovery, exp, gs, tests, root, dry_run=args.dry_run):
        print(f"Updated pending work: {recovery}")
        recovery_status = "regenerated"
    else:
        recovery_status = "unchanged"
        if recovery.exists() and _RECOVERY_MARKER_START in recovery.read_text():
            text = recovery.read_text()
            if _has_manual_content(text, _RECOVERY_MARKER_START,
                                   _RECOVERY_MARKER_END, _RECOVERY_PLACEHOLDER):
                print(f"Preserved manual content: {recovery}")
                recovery_status = preserved_note
            else:
                print(f"Pending work unchanged: {recovery}")
        else:
            print(f"Pending work unchanged: {recovery}")

    # 5. Recount the public memory-exclusion ledger from the private memory
    #    directory. This is mechanical accounting, not qualitative editing, and
    #    belongs in sv so a new memory file cannot repeatedly leave the counts
    #    stale until a test catches the author's missed manual bump.
    try:
        if _update_memory_exclusions_ledger(root, dry_run=args.dry_run):
            verb = "Would update" if args.dry_run else "Updated"
            print(f"{verb} memory-exclusions ledger: {root / 'resources' / 'MEMORY_EXCLUSIONS.md'}")
    except MemoryUnreadable as exc:
        # LOUD, and explicitly not a pass. The ledger keeps its previous counts
        # AND its previous "counted <date>" stamp, because restamping would
        # assert a freshness this run cannot support.
        print()
        print("  MEMORY LEDGER NOT RECOUNTED — the directory is unreadable:")
        print(f"    {exc}")
        print("    Counts and the 'counted' date are LEFT AS THEY WERE. This is a")
        print("    failed measurement, not a clean bill of health.")
        print()

    # 6. NOW stamp the two documents, knowing whether their bodies changed.
    #    A stamp written before this point could only ever record when sv ran.
    for doc, status in ((onboarding, onboarding_status), (recovery, recovery_status)):
        regenerated = status == "regenerated"
        if update_timestamp(doc, dry_run=args.dry_run, body_regenerated=regenerated):
            print(f"Updated timestamp: {doc}"
                  + ("" if regenerated else "  [flagged: body preserved, so the "
                                            "stamp says so rather than implying freshness]"))

    # Summary
    print()
    if args.dry_run:
        bar = "=" * 74
        print(bar)
        print("DRY RUN — NOTHING WAS WRITTEN TO DISK.")
        print("Every line below describes what WOULD change on a real run.")
        print(bar)
        print("State save dry run complete — no files written.")
    elif args.commit:
        # NOT "complete": the commit and push have not run yet, and every line
        # below is a PRE-COMMIT reading. Printing "State save complete." here
        # and then doing more work is the same defect as reporting the remote
        # state from before a push -- a before-state under a final-sounding
        # heading. Founder, 2026-08-26: sv must finish with "zero errors and
        # zero ambiguity about the completed sv state".
        print("State files written. Commit and push STILL TO RUN — "
              "the lines below are the state BEFORE that.")
    else:
        print("State save complete.")
    print(f"  Branch: {gs['branch']} @ {gs['last_hash']}")
    # A COLLECTION count, never a pass count, and the label must say so. This
    # line has printed a bare number since the script was written: a red suite
    # and a green one produce the same figure, and that figure is then carried
    # into docs/CURRENT_STATE.md where a reader takes it for health. Found by
    # the 2026-08-08 gate, which noted it is "the house failure mode" — a
    # failure rendering as a confident success, in the state file.
    print(f"  Tests: {tests if tests else 'unknown'} COLLECTED "
          f"(collection count only — says NOTHING about pass/fail. "
          f"For health run: python3 -m pytest bench/tests/ -q --netguard-strict)")
    # FOUNDER, 2026-09-20: "sv normally takes minutes? Hopefully we aren't
    # looking at hours?" It was 23 minutes, because writing a suite figure into
    # the SESSION STATE block meant re-running the suite to make that figure
    # fresh. Nothing required that: the A23 guard wants a figure that NAMES A
    # PRODUCER a reader can re-run, not a run that happened during this sv.
    # So the sentence is printed here, already carrying its command, and the
    # person writing the block pastes it instead of re-measuring.
    _print_suite_citation(root)
    print(f"  Latest exp: {exp['name'] if exp else 'none'}")
    print(f"  Working tree: {'clean' if gs['clean'] else 'DIRTY'}")
    print(f"  Remote{' BEFORE this sv' if args.commit and not args.dry_run else ''}: "
          f"{gs['remote_sync']}")
    print(f"  ONBOARDING.md: {onboarding_status}")
    print(f"  RECOVERY.md: {recovery_status}")

    # 5. Commit and push (atomic — survives compaction)
    if args.commit and not args.dry_run:
        print()
        msg = args.message or f"sv: state save {timestamp_now()}"
        try:
            if _commit_and_push(
                message=msg,
                push=args.push,
                root=root,
                auto_stage=not args.no_auto_stage,
                validate_message=not args.no_validate_message,
            ):
                print()
                _print_final_state(root, push=args.push)
                # REPAIR S3: the sv spec names the Open Brain session summary
                # FIRST. Only on a successful commit, never under --dry-run
                # (this whole branch is gated on `not args.dry_run`), and it
                # can only warn — never break a commit that already landed.
                _open_brain_capture(
                    _open_brain_summary(
                        msg, gs, tests, exp, root, pushed=args.push,
                    ),
                    root=root,
                )
                # THE POSTCONDITION GATE — founder, 2026-09-20: "Can't you
                # devise a permanent, definitive fix ... so that you don't need
                # to keep hand implementing corrections after it runs?"
                #
                # Everything above this line MEASURES and PRINTS. 7 of the 13
                # repairs this script has needed since 2026-08-01 are the same
                # shape: a reading taken, printed, and then not acted on, so a
                # human found the problem afterwards. The readings are now
                # re-taken and they DECIDE. The commit is already in the object
                # store, so a failure here can never cost work -- it withdraws
                # the claim that the save did what it says.
                if _run_postcondition_gate(root, push=args.push):
                    sys.exit(1)
            else:
                print("Nothing to commit — all sv files match HEAD.")
        except RuntimeError as e:
            print(f"ERROR: {e}", file=sys.stderr)
            sys.exit(1)
    elif not args.commit:
        print()
        print("  TIP: Use --commit --push to atomically commit and push.")


if __name__ == "__main__":
    main()
