#!/usr/bin/env python3
"""UserPromptSubmit hook: say which OBSERVABLE TRACES of FFAFP the last work turn did NOT leave.

WHAT THIS IS, NAMED ACCURATELY
==============================
This is a TRACE DETECTOR. It is not an enforcer, and calling it one would be the same
over-statement this project has already had to withdraw twice (`cdsfl_session_2026-08-25_commissioning`).

FFAFP is Find, Follow, Analyse, Fix, P-pass (docs/REPRODUCING.md, the `f` row). Four of its
five steps happen in reasoning. A hook sees only the tool-call record. So the honest question
is not "did the turn do FFAFP" -- that is unobservable -- but "did the turn leave the traces
that FFAFP would NECESSARILY have left". Those two are not the same claim, and the difference
is the whole of what follows.

The detector is therefore ONE-SIDED. Absence of a trace is real evidence: a turn that changed
a Python file and ran no test, no assert and no STEM tool did not P-pass, whatever its prose
said. Presence of a trace is NOT evidence that the step happened: pytest may have run for an
unrelated reason, and the project has documented tests that passed with the model replaced by
the constant 42 (`execute-do-not-grep`). So this module reports MISSING traces and stays silent
about present ones. Silence here means "nothing detectable is absent", never "FFAFP was done".

WHY REMINDING WAS ALREADY TRIED AND IS NOT ENOUGH
=================================================
`mc_commands.py` has injected the standing `f` and `sy` obligation into EVERY prompt since
2026-08-30, unconditionally, as a hard constraint. It is a good hook and it did not close the
gap, for the reason its own docstring gives: an instruction arriving before the turn competes
with everything else in the turn. Nothing in the loop ever looks BACK and asks whether the
artefact appeared. That is the missing half, and it is the half this file adds.

The two hooks are complementary, not redundant. mc_commands states the obligation ex ante;
this one reports the observable shortfall ex post, on the next prompt, naming files and dates.

THE MEASUREMENT THAT JUSTIFIES BUILDING IT
==========================================
Run `python3 ~/.claude/hooks/ffafp_audit.py --survey <transcript.jsonl>` to reproduce every
number in this docstring. Per `measured-rate-travels-with-its-script`, no figure here is quoted
without the code in this same file that recomputes it.

Measured 2026-09-05 05:50 BST over all 5 transcripts in
~/.claude/projects/-Users-georgejackson-Developer-Projects/ (108.8 MB, 513 turns, of which
221 changed at least 1 non-transient file). The corpus is LIVE and grows as sessions run, so
re-running moves the denominators by a few turns; the shape holds, the last digits do not.

ALSO MEASURED UNDER AN OLDER CLASSIFIER (noted 2026-09-28). The figures in this section were
taken before `classify_path` stopped excusing writes that escape a scratch prefix, so a
re-run today differs for two reasons, not one: the corpus has grown, AND the rule has
changed. Measured directly by running `--survey` over the same 6 transcripts with each
classifier: work turns 471 either way, code-touching 282 -> 283, doc-only 135 -> 134,
P-PASS missing 191 of 282 -> 192 of 283. The shape is unmoved; the last digits moved by 1.

  * 38 of the 110 code-touching turns -- 34.5%, 95% Wilson [26.3%, 43.8%] -- changed a code
    file and then ran NOTHING that could have failed. No pytest, no unittest, no assert, at
    any point after the last edit. That is the P-pass step leaving no trace at all, and it
    is the single largest observable gap.
  * 28 of the 221 work turns -- 12.7% [8.9%, 17.7%] -- ran no STEM tool AND no test in the
    entire turn. The ANALYSE step had no tool output to be evidence.
  * 24 of the 221 -- 10.9% [7.4%, 15.6%] -- edited a file with no read, grep or search of
    any kind beforehand. FOLLOW cannot have happened in the turn that did the FIX.
  * A STEM tool appeared in only 68 of the 221 work turns, 30.8% [25.1%, 37.1%], against a
    standing `sy` constraint that `mc_commands.py` has injected into every single prompt
    since 2026-08-30. Reminding demonstrably did not close this.

VACUITY CHECK. Every signal fires on strictly more than none and strictly fewer than all of
the work turns, so none of them is a constant dressed as a measurement. `--survey` prints
this check on every run and marks any signal reaching 0% or 100% as VACUOUS, and the test
file asserts it rather than merely printing it. That check exists because this project
shipped `boundary_band_sensitivity` as an unconditional constant, vacuous in 41 of 41
archived reports, guarded by a test that read source text instead of calling the function.

THE NAIVE MUTATION DETECTOR, MEASURED AND REJECTED. Treating every `>` as a file write
produced 8693 matches across this corpus, of which 7893 -- 90.8% -- are not file writes:
4213 (48.5%) inside heredoc BODIES, where they are Python or awk source (`>=`, `>0.05`,
`>6s}`, `>127]`); 2765 (31.8%) `/dev/null`; and 915 (10.5%) not path-shaped (`> the`,
`> ",`, `> $(wc`, and the lone quote from `<noreply@anthropic.com>` in a commit message).
Only 800 (9.2%) survive and name a real file. The filters in `bash_mutations` are those
measurements, not a preference.

ONE FIX HERE IS UNEXERCISED, AND SAYING SO IS THE POINT. FOLLOW credits a search for the
edited file's basename OR its stem, so that `grep -rn immune_agents bench/` -- the canonical
"who imports this" search -- counts. Measured: that stem clause changes the FOLLOW grade of
0 of 219 real work turns, because a turn that greps the stem has almost always also read the
full path. It is kept because it makes the rule match its stated definition and introduces
no false positives, but it is NOT supported by evidence that it matters, and a later reader
should not assume it is load-bearing.

COST. Measured end-to-end with /usr/bin/time on the real 46.2 MB transcript: 2.23 s wall
for the cold start, including interpreter launch and the state write, and 0.06 s for the
next run on the same file, which read only the bytes appended since. The cold start is paid
ONCE per session. `--survey`, which walks the same loop over all 108.8 MB
without the per-turn state, reports 3.29 s. An earlier draft of this section quoted 0.20 s
for the 46.2 MB file, which was a bare json.loads probe doing no signal extraction -- two
different operations under one label. Wire the stanza with a timeout of at least 15 s.

REPORT, NEVER BLOCK
===================
Deliberate. A hook that blocked on a heuristic this soft would be switched off within a day,
and a false block on correct work costs more than a missed reminder. Exit status is always 0
and no `decision` field is ever emitted.

FALSE NEGATIVES -- it stays silent and FFAFP did not happen
===========================================================
1. INCIDENTAL CREDIT. `pytest` run for an unrelated file, or `numpy` imported in passing,
   satisfies the ANALYSE trace. The detector cannot tell a check aimed at the change from one
   that merely followed it.
2. A TAUTOLOGICAL CHECK. A test that cannot fail leaves exactly the trace a real one leaves.
   This project has found 3 substitution tautologies that passed with the model replaced by
   42; every one of them would satisfy this detector.
3. WRITES INSIDE A HEREDOC. `python3 - <<'PY'` with `open(path, "w")` in the body mutates a
   file while leaving no shell redirect and no Edit tool call. Such a turn is invisible here
   and is not counted as work at all. This is the largest known hole and it is unavoidable
   without executing the body.
4. FIND IS NOW MODELLED, AND THIS ITEM RECORDS WHAT IT USED TO SAY (2026-09-20). It read:
   "FIND is not modelled. The evidence for an issue lives in prose and thinking blocks, which
   carry no structural marker. No attempt is made to detect it." The founder reported that only
   the P-PASS element had been wired; measured, 3 of 5 were, and this item is the admission that
   FIND was not among them. What IS detectable is the structural half: a read, a search naming
   the file, or a failing check run BEFORE the first edit. The reasoning half stays invisible,
   so FIND is one-sided like every other signal here. What remains undetectable is a FIND made
   entirely in prose with no tool call at all, and a turn that edits nothing is still not
   examined.
5. UNQUOTED-GREP CONFUSION. `grep -n pytest file` credits a test run. The lookbehind rejects
   the quoted form, not the bare one.

FALSE POSITIVES -- it complains and the work was correct
========================================================
1. THE CHECK RAN IN THE NEXT TURN. The common shape "edit now, run the suite after the founder
   answers" is flagged, because at report time the following turn does not exist yet. This is
   the dominant false positive. It is mitigated, not removed, by printing the rate across the
   recent window so one instance does not read as an indictment.
2. FFAFP IS A CYCLE OVER A TASK, NOT A TURN. Following the blast radius on turn N and editing
   on turn N+1 is correct practice and looks like a skipped FOLLOW. Mitigated by carrying
   read paths forward across a window of turns (`FOLLOW_LOOKBACK_TURNS`) and crediting them.
3. VERIFICATION BY A HUMAN. A change the founder inspects directly, or one confirmed by a
   running experiment's own output, leaves no failable check in the record.
4. NOT ALL EDITS OWE A TEST. Documentation-only turns are detected and exempted from the
   ANALYSE and P-PASS checks; files of unrecognised type are exempted for the same reason.
   Transient paths (/tmp, *.log, *.pid) are not treated as work at all.

WHY THE MUTATION DETECTOR IS SHAPED THE WAY IT IS
=================================================
The obvious form -- treat any `>` redirect as a file write -- was built first and MEASURED
against the real transcripts before being thrown away. Numbers in the MEASURED section below.
Two thirds of its matches were noise from `>/dev/null` and from `>=`, `>0.05`, `>6s}` and
`>127]` occurring inside heredoc bodies, which are Python and awk source rather than shell.
Hence two filters: heredoc bodies are excluded from redirect scanning (but NOT from STEM or
test scanning, since an `import sympy` inside a heredoc is exactly the evidence wanted), and
a redirect target must be path-shaped before it counts.

COST
====
Same technique as `compaction_watch.py`: the byte offset reached last time is stored per
session and only new bytes are read, so per-turn cost is proportional to one turn of output.
The one full pass, on first sight of a session, is affordable -- see the MEASURED section.

MUST ALWAYS EXIT 0.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import re
import sys
import time

STATE_DIR = pathlib.Path(os.environ.get("FFAFP_AUDIT_STATE_DIR")
                        or (pathlib.Path.home() / ".claude" / ".ffafp_audit"))

#: Turns of history over which a read of a path still counts as FOLLOW for a later edit.
#: FFAFP is a cycle over a task, not over a turn: investigating on one turn and editing on
#: the next is correct practice, and flagging it would be a false positive (see above).
FOLLOW_LOOKBACK_TURNS = 20

#: Caps on what one turn stores, so the per-session state file cannot grow without bound
#: -- it is rewritten on every prompt. Measured 2026-09-05: the largest turn in the surveyed
#: corpus serialised to 135443 bytes, with 242 searches and 1109 read_path entries, most of
#: the latter duplicates. Deduplication cannot change a verdict, because FOLLOW is decided by
#: a membership test; the caps sit above the observed maxima and are inert today.
SEARCH_CAP = 400
READ_PATH_CAP = 400

#: Verdicts kept in the state file, so the notice can say whether a shortfall is isolated
#: or habitual. Bounded so the state file cannot grow without limit.
HISTORY_LIMIT = 40

#: Consecutive invocations during which the offset may fail to advance while the
#: transcript grows, before the detector declares ITSELF broken and re-arms. 1 is too
#: tight: a prompt can land between the harness writing the line and the flush, and a
#: single replayed read is normal. 2 consecutive stalls is not a race, it is a ratchet
#: -- the 2026-09-20 KeyError stalled every invocation for 2 days without exception.
STALL_LIMIT = 2

#: Above this size, start from the tail rather than the beginning on first sight of a
#: session. A cold pass of a 46.2 MB transcript measured 2.29 s wall, so this is insurance
#: against a pathological file, not a routine path.
COLD_START_TAIL_BYTES = 32 * 1024 * 1024
COLD_START_MAX_FILE = 200 * 1024 * 1024

# --------------------------------------------------------------------------------------
# Shell text analysis
# --------------------------------------------------------------------------------------

#: Heredoc body. Group 3 is the body itself. Needed because a heredoc body is not shell:
#: it is Python, awk or prose, and `>` inside it is a comparison or a format spec, not a
#: redirect. Measured on one transcript: 1904 of 4219 naive redirect matches were inside
#: heredoc bodies.
_HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1(.*?)^\2\s*$", re.S | re.M)

_REDIRECT = re.compile(r">>?\s*(?P<target>[^|&;<>\s][^|&;<>\s]*)")

#: A redirect target must look like a path before it counts. These characters mean the
#: match came from source code or prose -- `{type(e).__name__}`, `> ",`, `> $(wc` -- not
#: from a filename.
_NOT_A_PATH = re.compile(r"[{}()%,`\[\]*?!]")
_PATH_SHAPED = re.compile(r"^[\w.~$/@+-]*(?:/[\w.~$@+-]+|\.[A-Za-z][\w]{0,5})[\w.~$/@+-]*$")

#: Explicit in-place mutations that carry no redirect at all.
_INPLACE = re.compile(r"(?:\bsed\s+-i\b|\|\s*tee\b|\btee\s+[-\w./~$]|\bgit\s+apply\b|\bpatch\s+-p\d)")

#: A plain shell assignment (`SP=/tmp/x`, `export REPO="/Users/x/proj"`), visible
#: in the command's own text. Values carrying `$` or a backtick are NOT taken:
#: `SP=$(mktemp -d)` cannot be resolved without executing, and substituting a
#: half-resolved value would turn "unknown" into "wrong", which is worse.
_ASSIGN = re.compile(
    r"(?:^|[;\s&|({])(?:export\s+)?([A-Za-z_]\w*)="
    r"(\"[^\"$`]*\"|'[^'$`]*'|[^\s;|&<>\"'$`]+)", re.M)

_VAR = re.compile(r"\$\{(\w+)\}|\$([A-Za-z_]\w*)")


def shell_assignments(cmd: str) -> dict:
    """VAR=value assignments in this command's own shell text, heredoc bodies excluded.

    RESOLVE, DO NOT GUESS (2026-09-24, panel). The gate's first real bounce
    accused `$SP/gate_in.json` -- a scratchpad file -- because the classifier saw
    the path BEFORE expansion. The first repair excluded every unresolved path,
    which closed the false refusal by opening a silent evasion: a write spelled
    `$REPO/bench/runner.py` could neither accuse nor excuse. But in this harness
    shell state does not persist between Bash calls, so a variable a command
    uses is almost always ASSIGNED in that same command text -- `$SP` was, on
    the bounce itself. The value is therefore knowable without executing
    anything, and knowing beats both guessing and abstaining. Later assignment
    wins, matching top-to-bottom shell execution closely enough for paths.
    """
    bodies = heredoc_spans(cmd)
    out = {}
    for m in _ASSIGN.finditer(cmd):
        if any(a <= m.start(1) < b for a, b in bodies):
            continue
        out[m.group(1)] = m.group(2).strip().strip("\"'")
    return out


def resolve_shell_vars(path: str, assigns: dict) -> str:
    """Expand `$VAR`/`${VAR}` in a path from same-command assignments, then from
    this hook's own environment.

    The environment fallback is sound because profile-exported variables (HOME
    above all) reach every Bash tool call and this hook alike -- both are
    children of the same harness. A name found in neither, or whose value still
    carries `$`, is left in place, so `classify_path` returns "unresolved" and
    the path stays out of the mutation set: a variable assigned only in an
    EARLIER turn does not persist into the write's own shell either, so the
    write it names never landed where a guess would have put it.
    """
    def _sub(m):
        name = m.group(1) or m.group(2)
        v = assigns.get(name)
        if v is None:
            v = os.environ.get(name)
        return v if v and "$" not in v else m.group(0)
    return _VAR.sub(_sub, path or "")

#: STEM tools, credited only in an EXECUTION context -- an import, or on a python command
#: line. A bare mention would credit `grep -rn "sympy"`, which is a search, not an analysis.
_STEM_NAMES = r"sympy|z3|scipy|statsmodels|mpmath|uncertainties|numpy|wolframalpha|wolfram|sage|networkx|pint"
_STEM = re.compile(
    r"(?:(?:^|[\s;&|(])(?:import|from)\s+(?P<a>" + _STEM_NAMES + r")\b)"
    r"|(?:\bpython3?\b[^\n]{0,400}?\b(?P<b>" + _STEM_NAMES + r")\b)"
    # A local Wolfram evaluation (Question 11, 2026-09-17). `wolframscript -code`
    # is Wolfram Language, not Python, so neither form above could credit it, and
    # a turn whose only analysis was Wolfram was reported as having no STEM trace.
    r"|(?:(?:^|[\s;&|(/])(?P<c>wolframscript)\s+-(?:code|file|script)\b)",
    re.I | re.M,
)

#: A test run. The lookbehind rejects the quoted form (`grep "pytest"`), which is a search.
_TEST = re.compile(r"(?<![\w'\"/-])(?:py\.test|pytest|nose2|tox)\b|(?:-m\s+unittest)\b")

#: A check that could have FAILED. Tests, or an explicit assertion in a one-liner or script.
_ASSERT = re.compile(r"(?<![\w'\"])assert[\s(]")

#: Read or search activity in shell. Used for the FOLLOW trace.
_SEARCH = re.compile(
    r"(?<![\w-])(?:grep|rg|ag|find|cat|head|tail|less|awk|wc|nl|"
    r"sed\s+-n|git\s+(?:log|show|diff|blame|grep))\b"
)

#: A shell search that asks WHO DEPENDS ON THIS rather than what one file says.
#: `grep -r`, `rg` (recursive by default), `find`, and `git grep` all walk a tree;
#: `cat`, `head`, `sed -n` and `git show` open one named thing and cannot answer
#: a blast-radius question. That distinction is the whole of FOLLOW, and before
#: 2026-09-20 this module did not draw it.
#: A Python-level file write, as it appears INSIDE a heredoc body. Deliberately
#: narrow: each of these unambiguously writes, so a body that merely mentions a
#: path cannot fire. `open(...)` requires an explicit write/append mode, because
#: a bare `open(p)` is a read.
_PY_WRITE = re.compile(
    r"\.write_text\s*\(|\.write_bytes\s*\(|\.writelines\s*\(|"
    r"open\s*\([^)]*,\s*[\"'][wa]\+?b?[\"']|"
    r"shutil\.(?:copy|copy2|copyfile|move)\s*\(|os\.(?:replace|rename|remove|unlink)\s*\(|"
    r"json\.dump\s*\(|\.to_csv\s*\(|\.savefig\s*\("
)

#: A quoted path in a heredoc body, used to name the heredoc write where it can
#: be named rather than recording it as unknown.
_PY_WRITE_PATH = re.compile(r"[\"']([\w./-]+\.[A-Za-z0-9]{1,6})[\"']")

#: ★ THE 2 MUTATION SENTINELS, NAMED ONCE (F10, 2026-12-12). Each means the same
#: thing: A WRITE HAPPENED AND ITS TARGET CANNOT BE NAMED. They were 4 re-typed
#: literals across 3 functions, which is how the 2 drifted apart -- `_bases_of`
#: special-cased 1 of them and `classify_path` gave both the permissive verdict.
#: `bash_mutations` already declared them equivalent in prose: "falling back to
#: `<heredoc-write>` exactly as `sed -i` falls back to `<in-place>`".
SENTINEL_INPLACE = "<in-place>"
SENTINEL_HEREDOC = "<heredoc-write>"
MUTATION_SENTINELS = frozenset({SENTINEL_INPLACE, SENTINEL_HEREDOC})


def is_mutation_sentinel(path: str) -> bool:
    """True for a mutation token that stands in for an UNNAMEABLE write target.

    Derived from `MUTATION_SENTINELS` rather than re-typed at each site, so a 3rd
    sentinel added to `bash_mutations` cannot silently miss a consumer -- which is
    exactly how F10 arose. The angle-bracket shape is NOT used as the test: a real
    filename may contain angle brackets, and guessing from shape is how this module
    got its anchor-string defect.
    """
    return (path or "").strip() in MUTATION_SENTINELS

#: Repo root, for resolving a repo-relative path out of a heredoc body. The hook's
#: cwd is not fixed, so a path is tested against both this and the cwd before being
#: called a write target (pf:bc80040e3b48).
_REPO_ROOT = pathlib.Path(
    os.environ.get("CDSFL_REPO")
    or pathlib.Path.home() / "Developer_Projects" / "Constraint_Engineering")

_TREE_SCAN = re.compile(
    r"(?<![\w-])(?:grep\s+(?:-\w*[rR]\w*\s|--recursive)|rg\b|find\s+\S|"
    r"git\s+grep|Glob|glob\.)"
)

_READ_TOOLS = {"Read", "Grep", "Glob", "NotebookRead",
               "mcp__Desktop_Commander__read_file", "mcp__Desktop_Commander__read_multiple_files",
               "mcp__Desktop_Commander__start_search"}
#: The subset of `_READ_TOOLS` that SEARCHES THE TREE rather than opening one
#: named file. These are the FOLLOW instruments: they can answer "what depends
#: on this". `Read` cannot, which is why it is deliberately absent.
_SCAN_TOOLS = {"Grep", "Glob", "mcp__Desktop_Commander__start_search"}

_EDIT_TOOLS = {"Edit": "file_path", "Write": "file_path", "MultiEdit": "file_path",
               "NotebookEdit": "notebook_path",
               "mcp__Desktop_Commander__write_file": "path",
               "mcp__Desktop_Commander__edit_block": "file_path"}

_DOC_EXT = {".md", ".txt", ".rst", ".markdown"}
_CODE_EXT = {".py", ".js", ".ts", ".tsx", ".jsx", ".sh", ".bash", ".zsh", ".toml", ".cfg",
             ".ini", ".yaml", ".yml", ".json", ".sql", ".c", ".h", ".cpp", ".rs", ".go",
             ".rb", ".pl", ".r", ".jl"}


def heredoc_spans(cmd: str):
    """Character ranges of heredoc BODIES in a shell command."""
    return [(m.start(3), m.end(3)) for m in _HEREDOC.finditer(cmd)]


def _is_test_path(path: str) -> bool:
    """True for a test file. Used by the FIX signal.

    "Only the test changed" is the shape this project guards hardest against --
    a guard weakened to go green instead of a defect repaired. It is often the
    correct action (a predicate really can be the defect), so the FIX signal
    REPORTS it and never blocks.
    """
    base = os.path.basename(path or "")
    return ("/tests/" in (path or "")
            or base.startswith("test_")
            or base.endswith("_test.py"))


#: NAMING ALIAS, 2026-09-24. The 2 seats named the same thing differently:
#: `shell_assignments` here, `shell_bindings` in the other seat's tests. An alias
#: costs nothing and lets both test suites run against one implementation, which
#: is worth more than either name.
def shell_bindings(cmd: str) -> dict:
    """Alias for `shell_assignments`. See the note above."""
    return shell_assignments(cmd)


def classify_write(path: str, cmd: str = "") -> str:
    """Classify a write target, RESOLVING shell variables from `cmd` first.

    A THIN COMPOSITION of `shell_assignments` + `resolve_shell_vars` +
    `classify_path`, added 2026-09-24 so that BOTH free seats' work survives one
    implementation. The 2 seats reached the same conclusion -- resolve, do not
    guess -- and wrote it behind different names: one exposed this single
    entry point, the other the 2 pieces. The pieces are the implementation that
    was kept, on the measured ground that it also closed 4 other findings; this
    adapter exists so the other seat's 11 tests and its corpus producer RUN
    against it rather than sitting red on a naming difference.

    It is additive in the strict sense: it is reached by
    `bench/tests/test_ffafp_unresolved_evasion_2026-09-24.py` and by
    `scripts/ffafp_unresolved_evasion_2026-09-24.py`, and it adds no behaviour
    that `classify_path(resolve_shell_vars(...))` did not already have.

    `cmd` is optional because a write may be known only by its path, in which
    case resolution falls back to the hook's inherited environment exactly as
    `resolve_shell_vars` does with an empty assignment map.
    """
    return classify_path(resolve_shell_vars(path, shell_assignments(cmd or "")))


#: THE SCRATCH LOCATIONS, NAMED SO A TEST CAN READ THEM RATHER THAN RE-LIST THEM
#: (2026-09-28). Five defects shipped earlier today shared one shape: a test that
#: RE-DERIVED a value the module owns. A guard for this classifier has to enumerate
#: the scratch locations to construct an escape from each, so the choice is between
#: a second list that can drift and a named one it can read. This is the named one.
#: An entry ending in `/` and beginning with `/` is matched as a leading prefix;
#: `/scratchpad/` is matched anywhere, because a scratchpad sits under $TMPDIR or a
#: session directory whose own prefix is not fixed.
#: ONE tuple, read by the rule AND by the guard, so there is no second list to
#: drift. A first draft kept `SCRATCH_MARKERS` as an alias over two private
#: tuples; mutating the alias to drop 3 entries left the rule untouched and the
#: guard still green, which is the same shape as the defects being repaired here.
#: The flag says how the marker is matched: False = leading prefix, True = matched
#: anywhere in the path.
SCRATCH_MARKERS = (
    ("/tmp/", False),
    ("/private/tmp/", False),
    ("/var/folders/", False),
    ("/dev/", False),
    ("/scratchpad/", True),
)


def _transient_prefix(low: str) -> bool:
    """Whether a LOWERCASED path sits, as written, under a scratch location.

    ONE definition, called TWICE by `classify_path`: once on the path as
    written and once on its NORMALISED form. It reads `SCRATCH_MARKERS`, which a
    test reads too, so the guard cannot enumerate a stale set. The panel seat's first repair of
    the traversal escape tested the raw prefix and then string-matched `/../`,
    which are two rules, and they disagreed: `/tmp/a/../b.py` was accused as
    "code" although the write lands on /private/tmp/b.py -- measured
    2026-09-28 by executing `echo X > /tmp/a/../b.py` and reading back
    os.path.realpath. `redirect_verdict` below carries the same lesson from
    2026-09-05: a rule written out twice is a rule whose copies disagree.
    """
    return any(mk in low if anywhere else low.startswith(mk)
               for mk, anywhere in SCRATCH_MARKERS)


def classify_path(path: str) -> str:
    """One of 'code', 'doc', 'transient', 'unresolved', 'other'.

    'unresolved' is a path carrying an unexpanded shell variable. It is NOT
    'other': a real file with an unrecognised extension IS a change worth
    noting, whereas a path whose target cannot be known supports no claim at
    all. The 3 consumers below therefore exclude it from the mutation set, so
    it can neither accuse nor excuse. Added 2026-09-24 after the first repair
    -- returning 'other' -- proved INSUFFICIENT: the consumers test
    `!= "transient"`, so 'other' still counted and the gate refused a turn
    whose only writes were scratchpad files named through `$SP`.

    Since 2026-09-24 the Bash path RESOLVES `$VAR`/`${VAR}` from the command's
    own assignments and the inherited environment BEFORE classification (see
    `resolve_shell_vars`), so 'unresolved' is now the RESIDUAL class -- a
    variable knowable from neither source -- not the common case.

    WITHDRAWN 2026-09-28. This docstring used to add that a residual variable
    "does not persist into the write's own shell in this harness, so the write
    it names did not land on any path a suffix-guess would accuse". That is
    FALSE for an UNSET variable, which the shell expands to the empty string:
    `echo INJECTED > victim.py$NOPE_VAR` creates `victim.py` (executed
    2026-09-28). The residual clause below therefore classifies the literal
    prefix instead of declining, and a dynamic remainder under a transient head
    is 'unresolved' rather than 'transient'.

    'transient' exists so that capturing a run's stdout to /tmp is not mistaken for
    changing the system. Measured: /tmp logs were the single most common redirect target
    in both transcripts surveyed, and none of them was a code change.
    """
    p = (path or "").strip().strip("\"'")
    # ★ A SENTINEL IS "A WRITE HAPPENED, TARGET UNKNOWN" -- AND UNKNOWN MUST NOT
    # TAKE THE PERMISSIVE BRANCH (F10, 2026-12-12).
    #
    # Both sentinels used to fall through to the extension rules and land on
    # 'other'. `audit()` gates FIND, FOLLOW, FIX and P-PASS behind
    # `code_touched = "code" in kinds`, so a turn whose only mutation evidence was
    # a sentinel was demanded exactly 1 of the 5 steps -- ANALYSE -- which the
    # heredoc body itself satisfies by importing a STEM tool or running a test.
    #
    # MEASURED, and the module's own comments asserted the opposite. 64 of 1489
    # real Bash calls reduce to a sentinel at HEAD -- 0.042982, Wilson
    # [0.033803, 0.054513] -- and `bash_mutations` says of the
    # fallback: "an empty mutation list makes `is_work` False, which silences
    # FIND, FOLLOW, ANALYSE and P-PASS together ... The sentinel keeps `is_work`
    # True ... so no step is lost." `is_work` was kept; 4 of the 5 steps were lost
    # anyway, because none of the 4 is gated on `is_work`. Driven end to end: a
    # heredoc that really wrote `bench/_f10_sentinel_probe.py` -- a path
    # `classify_path` calls 'code' -- was demanded 1 step instead of 4.
    # Producer: scripts/the_sentinel_loses_4_of_5_ffafp_steps_2026-12-12.py.
    # RE-RUN IT BEFORE QUOTING THE 2 CORPUS FIGURES: the transcript corpus grows
    # with every turn, and they moved from 61 of 1459 to 64 of 1489 within the
    # hour this repair was made. The step counts and the satisfiability counts
    # do NOT drift -- they are properties of the code.
    #
    # WHY 'code' AND NOT A 3rd VERDICT: the 3 consumers test membership of
    # ("transient", "unresolved") or of "code", so a new label would have to be
    # wired into each and would be `other` by default at any site that missed it
    # -- the same failure, moved. 'code' is the conservative branch of the
    # existing vocabulary and `p-pass-ambiguity-default` names it: an ambiguous
    # constraint is HARD by default.
    #
    # THE COST IS REAL AND IS NOT HIDDEN: a heredoc writing only a note through a
    # computed path is now demanded the full cycle. 20 of those 64 real sentinel
    # calls name no code-shaped path at all, so that is the measured ceiling on
    # over-accusation. It is accepted because the opposite error is a silent hole
    # in a safety gate, and because the FOLLOW demand it re-arms is made
    # SATISFIABLE in the same change -- see `_bases_of`. Neither half works alone:
    # this one alone creates an unsatisfiable FOLLOW on every sentinel-only turn,
    # which is the 2026-11-26 loop; that one alone leaves the hole open.
    if is_mutation_sentinel(p):
        return "code"
    low = p.lower()
    base = os.path.basename(low)
    if _transient_prefix(low):
        # A TRANSIENT HEAD IS NOT A VERDICT WHEN THE REMAINDER CAN ESCAPE IT
        # (panel seat B, 2026-09-28, reviewing the unreviewed 2026-09-24
        # changes). The 2026-09-24 rule "transience is decided by where a path
        # STARTS" is unsound, because the start does not bind where the write
        # LANDS. Measured against this module before this clause, all four of
        # `/tmp/../<repo>/hooks/evil.py`, `/tmp/${V:-../../repo}/hooks/evil.py`,
        # `/tmp/$V/hooks/evil.py` and `/tmp/$(echo ..)/repo/evil.py` returned
        # "transient" -- the ONE verdict that EXCUSES a write -- and the first
        # was demonstrated to land inside a repository tree by executing bash.
        # `${V:-default}` is the sharp case: the default is attacker-chosen in
        # the SAME command, is not an assignment so `shell_assignments` cannot
        # see it, and is honoured by the real shell, so the landing point is
        # deterministic for the writer and unknowable to the parser.
        #
        # DYNAMIC REMAINDER -> "unresolved", NEVER "transient". An unquoted
        # expansion's value may itself contain `/` and `..`, so no dynamic
        # element anywhere after a transient head can be shown harmless. Note
        # the wider pattern here than the residual clause below: `$(` and a
        # backtick never matched `\$\{?\w+` at all. Widening is confined to
        # THIS branch on purpose -- outside a transient head an unmatched
        # dynamic element falls through to the extension rules and OVER-counts,
        # which is the safe direction for a mutation guard.
        if re.search(r"\$\{?\w+|\$\(|`", p):
            return "unresolved"
        # LITERAL REMAINDER -> decide on the NORMALISED path, not on the
        # presence of `..`. Normalising is exact where a `/../` string test
        # over-accuses: `/tmp/a/../b.py` normalises back INTO /tmp and is
        # genuinely scratch (measured: it lands on /private/tmp/b.py), whereas
        # `/tmp/../repo/hooks/evil.py` normalises out of it. A false accusation
        # is not the harmless direction here -- it is what parked the previous
        # Stop hook within a day on 2026-09-11 and what produced this gate's
        # first real bounce on 2026-09-24. `normpath` is deliberate and
        # `realpath` is deliberately NOT used: a hook must not touch the
        # filesystem to classify a string, and the symlink /tmp -> private/tmp
        # changes the notional landing point without changing the verdict.
        if _transient_prefix(os.path.normpath(low)):
            return "transient"
        # A literal traversal that LEAVES the scratch tree is judged by its
        # extension like any other path, which accuses honestly.
        #
        # RESIDUAL, NAMED RATHER THAN LEFT SILENT (2026-09-28, measured). A
        # SYMLINK inside a scratch directory still escapes: executed on
        # 2026-09-28, `ln -s <dir-outside-tmp> /tmp/probe` then
        # `echo PWNED > /tmp/probe/hooks/evil.py` landed the write outside /tmp
        # while this function returned "transient". `normpath` cannot see it and
        # `realpath` is not used on purpose -- it would make a hook that runs on
        # EVERY prompt touch the filesystem on arbitrary text, and resolve
        # against a tree that has moved on since the write. Closing it is a
        # design decision for the operator, not a classifier tweak, and it is
        # out of scope here. The boundary is stated so the next reader does not
        # take the two clauses above for completeness.
    # AN UNRESOLVED PATH CANNOT BE CLASSIFIED (2026-09-24). Added after the Stop
    # gate's FIRST REAL BOUNCE refused a turn that changed no code at all. It
    # accused `$SP/gate_in.json`: a scratchpad file whose RESOLVED path returns
    # "transient" correctly, but the classifier sees the path as written in the
    # COMMAND TEXT, before the shell expands `$SP`, so it matched none of the
    # transient prefixes above and fell through to being judged by its `.json`
    # suffix. Guessing from the suffix of a path whose target is unknown is how
    # this gate earns a false refusal on correct work -- the exact failure that
    # got the previous Stop hook parked within a day on 2026-09-11.
    if re.search(r"\$\{?\w+", p):
        # GIVE UP ONLY WHERE IT CHANGES THE ANSWER (2026-09-24, the other seat's
        # insight, and it closes a RESIDUAL EVASION in this one). A variable in
        # the BASENAME cannot change the classification when the directory and
        # the extension are both literal: `bench/targets/exp$n.py` is a Python
        # file under a known directory whatever `$n` is, and returning
        # "unresolved" for it meant a write could be hidden simply by putting a
        # variable in the file's name. Measured before this clause: that path
        # classified "unresolved" and was therefore excluded from the mutation
        # set entirely.
        # Generalised: classify on the LITERAL LEADING PREFIX plus the LITERAL
        # EXTENSION. Transience is decided by where a path starts, and kind by
        # how it ends; a variable in between changes neither. So
        # `bench/logs/run_$STAMP/BRIEF.md` is a document under a known tree
        # whatever $STAMP is. Only a path whose FIRST component is a variable is
        # genuinely undecidable, because then transience itself is unknown --
        # and that case is left "unresolved" deliberately, since counting it
        # would mean guessing a directory, which is the defect this function
        # exists to prevent.
        _head = p.split("$", 1)[0]
        _ext = os.path.splitext(p)[1].lower()
        if "/" in _head and _ext and "$" not in _ext:
            return classify_path(_head.rstrip("/") + "/x" + _ext)
        # A VARIABLE AT OR AFTER THE EXTENSION STILL HID A WRITE (panel seat B,
        # 2026-09-28). `> bench/panel_sandbox.py$NOPE` fell to "unresolved"
        # under the clause above, because the `$` lands INSIDE what `splitext`
        # returns (`.py$nope`), so the clause declined -- and every consumer
        # excludes "unresolved" from the mutation set. An UNSET variable expands
        # to the EMPTY STRING, so the write lands EXACTLY on the literal prefix:
        # executed 2026-09-28, `echo INJECTED > victim.py$NOPE_VAR` creates
        # `victim.py`. So classify the LITERAL PREFIX whenever it carries a
        # directory. Exact for the unset case; if the variable expands non-empty
        # the real target shares the prefix's directory, so transience is
        # unchanged and the worst case is over-counting. A prefix with no
        # directory at all stays "unresolved", since then the location is
        # genuinely unknown.
        if "/" in _head and _head.rstrip("/") != "":
            return classify_path(_head)
        return "unresolved"
    ext = os.path.splitext(base)[1]
    if ext in (".log", ".pid", ".tmp", ".lock", ".out", ".err"):
        return "transient"
    if ext in _DOC_EXT:
        return "doc"
    if ext in _CODE_EXT:
        return "code"
    return "other"


def redirect_verdict(target: str, at: int, bodies) -> str:
    """Why one `>` match is, or is not, a file write: 'heredoc', 'devnull', 'shape', 'write'.

    ONE decision point, called by both `bash_mutations` and `--survey`. An earlier draft
    had the rule written out twice and the two copies disagreed: the survey rejected
    /dev/null and the detector did not, and the pipeline only behaved because
    `classify_path` happened to catch it further down. Reading either function on its own
    could not have shown that; running them against each other did (test:
    test_filtered_and_naive_mutation_detectors_disagree_on_real_shapes).
    """
    if any(a <= at < b for a, b in bodies):
        return "heredoc"
    t = (target or "").strip().strip("\"'")
    # An EMPTY target is a quote artefact, not a discard. Measured 2026-09-05: 215 of them
    # in the surveyed corpus, nearly all from the `>` inside `<noreply@anthropic.com>` in a
    # commit message. Folding them into the /dev/null bucket got the write/not-write verdict
    # right while reporting the wrong REASON for it -- the same defect class as the verdict
    # counted under a label the code never emits, 2026-08-30. They belong with the other
    # things that merely do not look like paths.
    if not t or _NOT_A_PATH.search(t) or not _PATH_SHAPED.match(t):
        return "shape"
    if t.startswith("/dev/"):
        return "devnull"
    return "write"


#: How recently a path must have been written for a heredoc body to be credited
#: with writing it. Wide on purpose: this hook runs after the command, and a long
#: command may write early, so a narrow window would discard real writes. A file
#: older than this that merely appears in the body -- an anchor string, a path
#: being read -- is not attributed. See the reasoning in `bash_mutations`.
HEREDOC_WRITE_WINDOW_S = 900.0


def heredoc_write_targets(body: str) -> list[str]:
    """Paths a python heredoc body DEMONSTRABLY writes, by reading its syntax tree.

    ★ WHY THIS EXISTS, AND IT IS STRICTLY BETTER THAN THE 2 THINGS IT SITS
    BETWEEN. The broad text scan names every path-shaped literal in a body that
    contains a write, so an ANCHOR STRING gets attributed (the 2026-11-26 loop).
    An mtime filter removes those, but it also makes a STATIC fixture
    unattributable, because a string that never ran leaves no fresh file -- which
    is the cost `test_a_heredoc_write_is_detected_as_work` correctly refused to
    absorb.

    Reading the tree resolves the commonest real shape the hook's own comment
    names as the reason the broad scan exists:

        p = Path("bench/openrouter_tools.py"); s = p.read_text()
        p.write_text(s.replace("a", "b"))

    Here the write's receiver is `p`, bound earlier to a path literal, so the
    target is KNOWN without guessing and without touching the filesystem. A
    literal receiver (`Path("x").write_text(...)`) and a direct `open("x", "w")`
    are resolved the same way.

    IT RETURNS ONLY WHAT IT CAN PROVE. Anything else -- a receiver bound from a
    variable, a loop, a function argument -- yields nothing here, and the caller
    falls back to the broad scan plus the freshness filter. So this ADDS
    precision and removes none: a shape it cannot read is handled exactly as
    before.
    """
    import ast as _ast
    try:
        tree = _ast.parse(body)
    except SyntaxError:
        return []

    def _lit(node):
        """The string literal a node denotes, through Path(...) if present."""
        if isinstance(node, _ast.Constant) and isinstance(node.value, str):
            return node.value
        if isinstance(node, _ast.Call):
            fn = getattr(node.func, "id", "") or getattr(node.func, "attr", "")
            if fn in ("Path", "PurePath", "PosixPath") and node.args:
                return _lit(node.args[0])
        return None

    bound: dict[str, str] = {}
    for node in _ast.walk(tree):
        if isinstance(node, _ast.Assign) and len(node.targets) == 1:
            t = node.targets[0]
            if isinstance(t, _ast.Name):
                v = _lit(node.value)
                if v:
                    bound[t.id] = v

    out: list[str] = []
    for node in _ast.walk(tree):
        if not isinstance(node, _ast.Call):
            continue
        attr = getattr(node.func, "attr", "")
        #: `<recv>.write_text(...)` / `.write_bytes(...)`
        if attr in ("write_text", "write_bytes"):
            recv = getattr(node.func, "value", None)
            got = None
            if isinstance(recv, _ast.Name):
                got = bound.get(recv.id)
            else:
                got = _lit(recv)
            if got:
                out.append(got)
            continue
        #: `open("x", "w").write(...)` and `open("x", "w")` in a with-statement
        if (getattr(node.func, "id", "") == "open" and node.args
                and len(node.args) >= 2):
            mode = _lit(node.args[1]) or ""
            if any(c in mode for c in "wax"):
                got = _lit(node.args[0])
                if got:
                    out.append(got)
    seen, uniq = set(), []
    for q in out:
        if q not in seen:
            seen.add(q)
            uniq.append(q)
    return uniq


def bash_mutations(cmd: str):
    """Paths this shell command plausibly WROTE, plus in-place edits.

    Conservative by measurement, not by taste: the naive redirect form was built, run
    against the real transcripts, and rejected. See the MEASURED section of the module
    docstring for the rejection rates that produced this shape.
    """
    out = []
    bodies = heredoc_spans(cmd)
    # RESOLVE BEFORE JUDGING (2026-09-24). `$SP/x.json` used to reach the
    # classifier unexpanded and `${HOME}/x.py` never reached it at all (the
    # brace fails the path-shape test). Both are resolvable from the command's
    # own assignments or the inherited environment, and a resolved path is
    # judged on what it actually names.
    assigns = shell_assignments(cmd)
    for m in _REDIRECT.finditer(cmd):
        target = resolve_shell_vars(m.group("target").strip().strip("\"'"), assigns)
        if redirect_verdict(target, m.start(), bodies) == "write":
            out.append(target)
    if _INPLACE.search(cmd):
        # The file argument of `sed -i` is not reliably parseable across its many forms
        # (BSD sed needs an extension argument, GNU sed does not), so the mutation is
        # recorded with an unknown path rather than guessed wrongly.
        out.append(SENTINEL_INPLACE)

    # A WRITE INSIDE A HEREDOC BODY IS STILL A WRITE (closed 2026-09-20).
    #
    # This was the module's largest self-declared hole: `python3 - <<'PY'` with
    # `p.write_text(s)` in the body mutates a file while leaving no shell
    # redirect and no Edit tool call, so the turn was not counted as work AT
    # ALL -- no FOLLOW, no ANALYSE, no P-PASS, silence. The docstring called it
    # "unavoidable without executing the body". That is wrong: the body does not
    # need EXECUTING, only PARSING, which is what the redirect scan above
    # already does for shell syntax.
    #
    # WHY IT MATTERED IN PRACTICE, measured 2026-09-20: this is the shape used
    # to patch bench/openrouter_tools.py and this very file during the session
    # in which the founder reported "even the p-pass element alone doesn't
    # always fire". Driven through the real `audit`, the heredoc form returned
    # 0 mutations and is_work False while an equivalent `sed -i` returned 1
    # mutation and 2 flags. The detector was blind, not lenient.
    #
    # Only the BODIES are scanned, so a `write_text(` appearing in ordinary
    # shell text cannot fire, and a quoted path is preferred over a guess --
    # falling back to `<heredoc-write>` exactly as `sed -i` falls back to
    # `<in-place>` rather than naming the wrong file.
    for start, end in bodies:
        body = cmd[start:end]
        if not _PY_WRITE.search(body):
            continue
        #: ★ PROVEN TARGETS FIRST. If the tree says exactly what this body writes,
        #: that is the answer and neither the broad scan nor the freshness filter
        #: is consulted -- so a static fixture stays attributable and an anchor
        #: string still cannot be credited.
        proven = heredoc_write_targets(body)
        if proven:
            #: EXISTENCE STILL APPLIES, FRESHNESS DOES NOT. A proven target needs
            #: no mtime evidence -- the tree says this body writes it -- but it
            #: must still be a path that CAN exist, which is the 2026-10-25
            #: repair (pf:bc80040e3b48) and is why `open("scripts/generated.py",
            #: "w")` reports the sentinel rather than a file that was never
            #: created. Caught by `test_a_heredoc_open_for_writing_is_detected`
            #: when the first version of this resolver skipped the check.
            _ok = [q for q in proven
                   if (_REPO_ROOT / q).exists() or pathlib.Path(q).exists()]
            out.extend(_ok or [SENTINEL_HEREDOC])
            continue
        named = [p for p in _PY_WRITE_PATH.findall(body) if "/" in p or p.endswith(".py")]
        # A PATH-SHAPED STRING IS NOT A WRITE TARGET JUST BECAUSE IT SHARES A BODY
        # WITH A WRITE CALL (pf:bc80040e3b48, found 2026-10-25).
        #
        # `_PY_WRITE_PATH.findall(body)` scans the WHOLE body, so every quoted
        # path-shaped literal anywhere in a body containing a write was reported as
        # written. MEASURED: the gate named `/x/Old_2026-09-02.txt` and
        # `/x/Report_2026-10-19.txt` as changed by a turn; neither has ever existed,
        # and both are fixture strings in the ANNOTATIONS list of
        # `bench/tests/test_his_words_may_not_sit_unread_2026-10-25.py`.
        #
        # WHY NOT PARSE THE WRITE CALL'S OWN ARGUMENT INSTEAD: because `p.write_text(s)`
        # with `p` bound earlier carries no path at the call site, which is why the
        # broad scan exists. Narrowing to the call site would reintroduce the blindness
        # closed on 2026-09-20 for the commonest real shape.
        #
        # SO THE TEST IS EXISTENCE: this hook runs AFTER the command, so a path the
        # command wrote is on disk by now, and a path that was never a file cannot
        # have been written to. Resolved against the cwd AND the repo root, because a
        # body's paths are usually repo-relative while the hook's cwd is not fixed.
        #
        # THE FALLBACK IS LOAD-BEARING, NOT TIDINESS. Filtering can empty the list --
        # a write that failed, or a file written then moved -- and an empty mutation
        # list makes `is_work` False, which silences FIND, FOLLOW, ANALYSE and P-PASS
        # together. That is strictly worse than a phantom name, so an emptied list
        # falls back to the sentinel exactly as `sed -i` does.
        #
        # RESIDUAL LIMIT, STATED RATHER THAN HIDDEN: a path that EXISTS but was only
        # READ inside a write-containing body is still reported. This removes the
        # impossible names, not every wrong one.
        # ★ EXISTENCE IS NOT ENOUGH, AND THIS HOOK'S OWN COMMENT SAID SO.
        # The RESIDUAL LIMIT stated 5 lines above -- "a path that EXISTS but was
        # only READ inside a write-containing body is still reported" -- fired for
        # real on 2026-11-26 and cost 4 consecutive refusals in 1 session. The
        # body edited `hooks/pre-commit` and used
        # `bench/tests/test_no_memory_is_unreachable_2026-11-24.py` as its ANCHOR
        # STRING. That file exists, so it passed the existence filter and was
        # reported as changed; `git` confirms it byte-identical to HEAD.
        #
        # WHY IT IS A LOOP AND NOT MERELY NOISE, which is the founder's own point
        # of 2026-11-26: a FOLLOW can never satisfy this gate for an edit that
        # NEVER HAPPENED. The demanded trace is unprovidable, the gate refuses up
        # to 3 times per turn, and the next turn re-reads the same body and
        # re-attributes the same file. 4 refusals in 1 session, every one of them
        # about a file nothing had touched.
        #
        # THE DISCRIMINATOR IS MTIME, because this hook runs IMMEDIATELY after the
        # command: a path that command wrote has an mtime of seconds ago, while an
        # anchor it merely read carries whatever mtime it already had. Existence is
        # kept as the first filter -- it still removes the impossible names the
        # 2026-10-25 repair was written for -- and freshness removes the untouched
        # ones it could not.
        #
        # THE WINDOW IS DELIBERATELY WIDE. A command may run for many minutes
        # before this hook sees it, so a narrow window would discard real writes.
        # At 900 s a write made early in a 15-minute command is still named, and a
        # file older than that falls out. THE FALLBACK STAYS LOAD-BEARING: if
        # filtering empties the list, the sentinel is used exactly as before, so
        # `is_work` cannot be silenced by this change and no step is lost.
        present = [q for q in named
                   if (_REPO_ROOT / q).exists() or pathlib.Path(q).exists()]
        _now = time.time()
        _fresh = []
        for q in present:
            for _cand in ((_REPO_ROOT / q), pathlib.Path(q)):
                try:
                    if _cand.exists() and (_now - _cand.stat().st_mtime) <= HEREDOC_WRITE_WINDOW_S:
                        _fresh.append(q)
                        break
                except OSError:
                    continue
        # FALL BACK TO THE SENTINEL, NOT TO `present`. The first version of this
        # repair wrote `_fresh or present or [sentinel]`, which re-admitted the
        # very false positive it was written to remove whenever NO path in the
        # body was fresh -- the commonest case for an anchor-only body. Caught by
        # its own falsifier before the edit was trusted. The sentinel keeps
        # `is_work` True, which is the property the fallback exists to protect,
        # without naming a file nothing touched.
        out.extend(_fresh or [SENTINEL_HEREDOC])
    return out


def bash_signals(cmd: str) -> dict:
    """Traces visible in one shell command.

    STEM and test scanning deliberately include heredoc bodies -- `import sympy` in the
    body of a `python3 - <<'PY'` IS the evidence. Only redirect scanning excludes them.
    """
    return {
        "stem": sorted({(m.group("a") or m.group("b") or m.group("c") or "").lower()
                        for m in _STEM.finditer(cmd)} - {""}),
        "test": bool(_TEST.search(cmd)),
        "failable": bool(_TEST.search(cmd) or _ASSERT.search(cmd)),
        "search": bool(_SEARCH.search(cmd)),
        "mutations": bash_mutations(cmd),
    }


def _paths_in(text: str):
    """Path-shaped tokens in arbitrary text, for matching a search against an edited file."""
    out = []
    for tok in re.split(r"[\s;:|&\"'`=]+", text or ""):
        tok = tok.strip().rstrip(",.)")
        if tok and not _NOT_A_PATH.search(tok) and _PATH_SHAPED.match(tok):
            out.append(tok)
    return out


# --------------------------------------------------------------------------------------
# Turn accumulation
# --------------------------------------------------------------------------------------

def _add_read_paths(turn: dict, paths) -> None:
    """Record paths a turn looked at, deduplicated and capped. Order is kept for readability
    of the state file only; nothing depends on it."""
    seen = turn["read_paths"]
    for p in paths:
        if len(seen) >= READ_PATH_CAP:
            return
        if p not in seen:
            seen.append(p)


def new_turn(uuid: str = "", ts: str = "", prompt: str = "") -> dict:
    return {"id": uuid, "ts": ts, "prompt": (prompt or "")[:160], "n_tools": 0,
            "mutations": [], "first_mut": None, "last_mut": None, "mut_first": {},
            "stem": [], "test_idx": [], "failable_idx": [],
            "searches": [], "scans": [], "read_paths": []}


def record_tool(turn: dict, name: str, inp: dict) -> None:
    """Fold one tool call into a turn's signal accumulator. Order is preserved by index."""
    idx = turn["n_tools"]
    turn["n_tools"] = idx + 1
    inp = inp or {}

    if name in _EDIT_TOOLS:
        p = str(inp.get(_EDIT_TOOLS[name]) or "")
        if classify_path(p) not in ("transient", "unresolved"):
            turn["mutations"].append(p)
            turn["first_mut"] = idx if turn["first_mut"] is None else turn["first_mut"]
            turn["last_mut"] = idx
            # ★ PER-CYCLE ANCHOR, 2026-11-01. BOTH declarations needed it: this
            # one in `record_tool` and the one in the transcript scanner below.
            # Patching only the scanner left `mut_first` EMPTY on every live turn,
            # so the fallback silently restored the turn-global anchor and the
            # repair reached nothing -- caught by its own guard, not by reading.
            turn.setdefault("mut_first", {}).setdefault(p, idx)
        return

    if name in _READ_TOOLS:
        blob = " ".join(str(inp.get(k) or "") for k in ("file_path", "path", "pattern", "glob", "paths"))
        if len(turn["searches"]) < SEARCH_CAP:
            turn["searches"].append([idx, blob[:400]])
        # A TREE SCAN IS NOT THE SAME ACT AS OPENING A FILE (2026-09-20).
        #
        # `_READ_TOOLS` lumps `Read` together with `Grep` and `Glob`, so before
        # today the audit could not tell "I opened the file I am about to
        # change" from "I searched the tree for everything that depends on it".
        # Those are 2 DIFFERENT steps of the founder's protocol: FIND locates the
        # issue, FOLLOW maps the blast radius. Conflating them meant the signal
        # labelled FOLLOW was in fact measuring FIND, and FOLLOW proper -- who
        # calls this, what breaks downstream -- was never measured at all.
        if name in _SCAN_TOOLS and len(turn["scans"]) < SEARCH_CAP:
            turn["scans"].append([idx, blob[:400]])
        _add_read_paths(turn, _paths_in(blob))
        return

    # The hosted Wolfram connector's tools (WolframLanguageEvaluator, WolframAlpha,
    # WolframContext) are STEM tool calls in their own right (2026-09-17).
    if "wolfram" in name.lower() and name.startswith("mcp__"):
        if "wolfram" not in turn["stem"]:
            turn["stem"].append("wolfram")
        return

    if name == "Bash":
        cmd = str(inp.get("command") or "")
        sig = bash_signals(cmd)
        for s in sig["stem"]:
            if s not in turn["stem"]:
                turn["stem"].append(s)
        if sig["test"]:
            turn["test_idx"].append(idx)
        if sig["failable"]:
            turn["failable_idx"].append(idx)
        if sig["search"]:
            if len(turn["searches"]) < SEARCH_CAP:
                turn["searches"].append([idx, cmd[:400]])
            # A RECURSIVE shell search is a FOLLOW instrument, the same as Grep.
            # A `cat`/`sed -n` of one named file is not: it opens a file, it does
            # not ask who depends on it. See `_SCAN_TOOLS`.
            if _TREE_SCAN.search(cmd) and len(turn["scans"]) < SEARCH_CAP:
                turn["scans"].append([idx, cmd[:400]])
            _add_read_paths(turn, _paths_in(cmd))
        for p in sig["mutations"]:
            if classify_path(p) not in ("transient", "unresolved"):
                turn["mutations"].append(p)
                turn["first_mut"] = idx if turn["first_mut"] is None else turn["first_mut"]
                turn["last_mut"] = idx
                # ★ PER-PATH ANCHOR (2026-11-01, his ruling "Anchor it per cycle
                # as you suggest"). FOLLOW used the turn's FIRST mutation as its
                # window end, which made every cycle after the first
                # unsatisfiable by construction. A cycle's anchor is the edit to
                # ITS OWN subject. `setdefault` keeps the FIRST edit per path.
                turn.setdefault("mut_first", {}).setdefault(p, idx)
        return


def audit(turn: dict, prior_reads=None) -> dict:
    """Which FFAFP traces the turn left, and which it did not.

    `prior_reads` is the set of paths read in recent EARLIER turns, so that investigating
    on one turn and editing on the next is not reported as a skipped FOLLOW.
    """
    prior_reads = prior_reads or set()
    muts = [m for m in turn.get("mutations") or []]
    kinds = {classify_path(m) for m in muts} - {"unresolved"}
    is_work = bool(muts)
    code_touched = "code" in kinds
    doc_only = bool(muts) and kinds <= {"doc"}

    first = turn.get("first_mut")
    last = turn.get("last_mut")

    # FOLLOW. Graded, because "searched nothing at all" and "searched, but not for this"
    # are different failures and only the first is unambiguous.
    def _bases_of(path: str) -> set:
        """The names a FOLLOW scan could plausibly carry for one changed path.

        A search for the MODULE name is the canonical FOLLOW trace -- "who
        imports this". The floor of 4 characters stops stems like `run`, `cli`
        or `x` from matching every unrelated search and making the signal
        vacuous.
        """
        # ★ EVERY SENTINEL, NOT JUST `<in-place>` (F10, 2026-12-12). This read
        # `path == "<in-place>"`, so `<heredoc-write>` kept the literal token as
        # its base set and `followed` could only be satisfied by a tree scan whose
        # text contains `<heredoc-write>` -- unsatisfiable by any genuine FOLLOW.
        # Measured before the change: `followed` was reachable for `<in-place>` by
        # 4 of 4 plausible scans and for `<heredoc-write>` by 1 of 4, and that 1
        # was a grep for the literal token. An empty base set routes `followed` to
        # the lenient "any tree scan before the edit" branch, which is the
        # treatment `<in-place>` has always had and which `bash_mutations`
        # declares the 2 share.
        if is_mutation_sentinel(path):
            return set()
        base = os.path.basename(path)
        out = {base}
        stem = os.path.splitext(base)[0]
        if len(stem) >= 4:
            out.add(stem)
        return out

    bases = set()
    for m in muts:
        bases |= _bases_of(m)
    searches = turn.get("searches") or []
    before_text = " ".join(t for i, t in searches if first is None or i < first)
    targeted = any(b and b in before_text for b in bases)
    if not targeted:
        targeted = any(os.path.basename(p) in bases for p in prior_reads)
    searched_before = any(i < first for i, _ in searches) if first is not None else False
    follow = "targeted" if targeted else ("generic" if searched_before else "none")

    analysed = bool(turn.get("stem")) or bool(turn.get("test_idx"))
    verified_after = last is not None and any(i > last for i in (turn.get("failable_idx") or []))

    # ── ALL 5 STEPS ARE NOW REPORTED (2026-09-20) ────────────────────────────
    #
    # THE FOUNDER'S COMPLAINT AND WHAT THE FILE ACTUALLY SAID. He reported that
    # only the P-PASS element was wired. Measured: 3 of 5 were -- FOLLOW,
    # ANALYSE and P-PASS -- and the docstring's own false-negative list, item 4,
    # states "FIND is not modelled ... No attempt is made to detect it". So the
    # substance of the complaint was right and the count was not, and the count
    # matters less than the gap.
    #
    # THE DEEPER DEFECT, WHICH IS WHY 2 STEPS WERE MISSING RATHER THAN 1.
    # `_READ_TOOLS` lumps `Read` with `Grep` and `Glob`, so the signal LABELLED
    # `FOLLOW` was computed from "did you look at the file you edited" -- which
    # is FIND, locating the issue. FOLLOW proper, "what depends on this, what
    # breaks downstream", was never measured at all. Splitting the tree scans
    # out (see `_SCAN_TOOLS` and `_TREE_SCAN`) makes both measurable, and the
    # old signal is retained under the name it was really computing.
    #
    # FIND. Evidence that the issue is real, gathered BEFORE the change: a read
    # or search naming the file about to be edited, or something failable run
    # before the first mutation. Prose reasoning still cannot be seen, so this
    # remains one-sided like every other signal here -- absence is evidence,
    # presence is not.
    #
    # FIND INHERITS THE OLD THRESHOLD EXACTLY, and that is deliberate. A first
    # version required `targeted` -- a look at the very file being edited -- and
    # so ALSO flagged the "generic" grade, which the 2026-09-05 design had
    # decided was an acceptable-if-weaker trace ("searched, but not for this").
    # Tightening 2 things at once would have made it impossible to tell which
    # change caused a new flag. So: FIND is the old signal under its true name,
    # and every bit of the new strictness lives in FOLLOW, which is measuring
    # something that was never measured before.
    found = (follow != "none") or (first is not None
                                   and any(i < first for i in (turn.get("failable_idx") or [])))

    # FOLLOW. A TREE SCAN naming the changed file or its stem, before the edit.
    #
    # ★ ANCHORED PER CYCLE, 2026-11-01, ON HIS RULING: *"Anchor it per cycle as
    # you suggest."* This read `i < first`, where `first` is the turn's FIRST
    # mutation, so on any turn running more than 1 FFAFP cycle every later cycle
    # was UNSATISFIABLE BY CONSTRUCTION -- cycle 2's scan necessarily sits after
    # cycle 1's edit. It refused 4 times in a row on turns that had each done the
    # tracing it asked for, and twice more in the turn that repaired it. A gate
    # that cannot be satisfied stops carrying information, because the only way
    # past it is to ignore it, and then a real refusal is ignored too.
    #
    # NOTHING IS RELAXED WITHIN A CYCLE. A scan still has to PRECEDE the edit to
    # the file it names; what changes is that an earlier file's edit no longer
    # closes the window on a later file's cycle. A turn that edits code and
    # scans for none of it still reports FOLLOW missing, which is the property
    # `test_a_turn_that_scans_for_nothing_still_fails` pins.
    scans = turn.get("scans") or []
    mut_first = turn.get("mut_first") or {}

    def _scanned_before_its_own_edit(path: str) -> bool:
        own = _bases_of(path)
        if not own:
            return False
        anchor = mut_first.get(path, first)       # legacy turns fall back
        text = " ".join(s for i, s in scans if anchor is None or i < anchor)
        return any(b and b in text for b in own)

    if bases:
        followed = any(_scanned_before_its_own_edit(m) for m in muts)
    else:
        followed = bool(" ".join(s for i, s in scans
                                if first is None or i < first))

    # FIX. A change was actually made, and it was not confined to the tests.
    # "Only the test changed" is the shape this project guards hardest against:
    # a guard weakened to go green rather than a defect repaired. It is often
    # legitimate -- a predicate really can be the defect -- so it is REPORTED,
    # never blocked, and the turn's own account is what settles it.
    test_only = bool(muts) and all(_is_test_path(m) for m in muts)

    missing = []
    if code_touched and not found:
        missing.append("FIND")
    if code_touched and not followed:
        missing.append("FOLLOW")
    if is_work and not doc_only and not analysed:
        missing.append("ANALYSE")
    if code_touched and test_only:
        missing.append("FIX")
    if code_touched and not verified_after:
        missing.append("P-PASS")

    return {"is_work": is_work, "doc_only": doc_only, "code": code_touched,
            "follow": follow, "found": found, "followed": followed,
            "test_only": test_only, "analysed": analysed,
            "verified_after": verified_after,
            "stem": list(turn.get("stem") or []), "missing": missing,
            "files": sorted({m for m in muts})[:6], "n_files": len(set(muts)),
            "id": turn.get("id"), "ts": turn.get("ts")}


# --------------------------------------------------------------------------------------
# Transcript scanning
# --------------------------------------------------------------------------------------

def is_human_prompt(entry: dict) -> bool:
    """A founder prompt, which is what starts a turn.

    Tool results arrive as `type: "user"` entries too -- 460 of them against 31 real
    prompts in one measured slice -- so the discriminator is `origin.kind`, not the type.
    Compaction summaries and meta entries are excluded: neither is a turn the assistant took.
    """
    if entry.get("type") != "user" or entry.get("isSidechain"):
        return False
    if entry.get("isMeta") or entry.get("isCompactSummary") is True:
        return False
    origin = entry.get("origin")
    return isinstance(origin, dict) and origin.get("kind") == "human"


def scan(fh, state: dict, on_close=None, on_tool=None) -> dict:
    """Fold new transcript bytes into `state`. Only lines after the stored offset are read.

    `on_close` receives each finished turn's verdict; `on_tool` receives every tool call.
    Both exist so that --survey walks THIS loop rather than a second copy of it: a survey
    that re-implemented the walk could agree with itself while disagreeing with the hook,
    and this project has found 4 defects of exactly that shape.
    """
    fh.seek(state.get("offset", 0))
    for line in fh:
        if '"type"' not in line:
            continue
        try:
            d = json.loads(line)
        except Exception:                                    # noqa: BLE001
            continue                                         # a partially flushed final line
        if d.get("isSidechain"):
            continue
        if is_human_prompt(d):
            close_turn(state, on_close)
            content = (d.get("message") or {}).get("content")
            state["open"] = new_turn(d.get("uuid") or "", d.get("timestamp") or "",
                                     content if isinstance(content, str) else "")
            state["seq"] = int(state.get("seq", 0)) + 1
            continue
        if d.get("type") != "assistant" or state.get("open") is None:
            continue
        for b in (d.get("message") or {}).get("content") or []:
            if isinstance(b, dict) and b.get("type") == "tool_use":
                name, inp = b.get("name") or "", b.get("input") or {}
                if on_tool is not None:
                    on_tool(name, inp)
                record_tool(state["open"], name, inp)
    state["offset"] = fh.tell()
    return state


def close_turn(state: dict, on_close=None) -> None:
    """Move the open turn into history, keeping it if it contained work.

    The verdict is taken BEFORE this turn's own reads are folded into the lookback set,
    so a turn cannot credit its own FOLLOW with a read it made after the edit.
    """
    t = state.get("open")
    if not t:
        return
    if on_close is not None:
        on_close(audit(t, prior_read_paths(state)))
    seq = int(state.get("seq", 0))
    reads = state.setdefault("reads", {})
    for p in t.get("read_paths") or []:
        reads[p] = seq
    for p in list(reads):
        if seq - reads[p] > FOLLOW_LOOKBACK_TURNS:
            del reads[p]
    if t.get("mutations"):
        state["last_work"] = t
    state["open"] = None


def prior_read_paths(state: dict) -> set:
    return set((state.get("reads") or {}).keys())


# --------------------------------------------------------------------------------------
# Reporting
# --------------------------------------------------------------------------------------

_WHY = {
    "FIND": "the file was changed with no read, search or failing check naming it first. "
            "FIND establishes WHAT is wrong and WHAT the evidence is; an edit made before "
            "the defect is evidenced is a guess wearing a fix's clothes.",
    "FOLLOW": "nothing SEARCHED THE TREE for what depends on this before the edit -- no "
              "Grep, Glob, `grep -r`, `rg` or `find` naming it. Reading the file you are "
              "about to change is FIND, not FOLLOW: FOLLOW asks who CALLS this and what "
              "breaks downstream. Find without Follow produces shallow patches.",
    "FIX": "the only files changed were TESTS. That is sometimes exactly right -- a "
           "predicate really can be the defect -- but it is also the shape of a guard "
           "weakened to go green. Say which of the 2 this was.",
    "ANALYSE": "no STEM tool and no test ran in the whole turn. The tool output IS the "
               "evidence (`sy` is a standing hard constraint, 2026-08-30); prose is not.",
    "P-PASS": "code changed and NOTHING failable ran afterwards -- no pytest, no assert. "
              "A fix you have not tried to break is a hypothesis, not a fix.",
}


def render(verdict: dict, history: list) -> str:
    """The notice. Short on purpose: a long block every turn becomes wallpaper."""
    if not verdict.get("missing"):
        return ""
    when = (verdict.get("ts") or "")[:19].replace("T", " ") or "the last work turn"
    files = ", ".join(verdict.get("files") or []) or "unnamed files"
    lines = [f"[ffafp] The last work turn ({when}, {verdict.get('n_files', 0)} file(s)) left NO "
             f"OBSERVABLE TRACE of: {', '.join(verdict['missing'])}."]
    for code in verdict["missing"]:
        lines.append(f"  {code}: {_WHY[code]}")
    lines.append(f"  files: {files}")
    if verdict.get("stem"):
        lines.append(f"  present: STEM tools {', '.join(verdict['stem'])}.")
    recent = [h for h in history if h.get("work")]
    if len(recent) >= 4:
        n = len(recent)
        for code in verdict["missing"]:
            k = sum(1 for h in recent if code in (h.get("missing") or []))
            lines.append(f"  {code} missing in {k} of the last {n} work turns.")
    # WOLFRAM IS THE SECOND FALSIFIER (founder ruling 2026-09-17), and it binds CC1
    # exactly as it binds the seats. ADDED HERE 2026-09-24: every mechanism built
    # for that ruling was wired to seats through the dispatcher's SYSTEM prompt and
    # NONE was wired to CC1 -- measured on 2026-09-22, the seats used Wolfram in 6
    # of 6 dispatches while CC1 made 1 call in a whole day, and that one landed only
    # after being challenged. Fires only when the WHOLE recent window is
    # Wolfram-free, so it cannot become wallpaper and cannot be vacuous.
    if len(recent) >= 4 and sum(1 for h in recent if "wolfram" in (h.get("stem") or [])) == 0:
        lines.append(f"  Wolfram in 0 of the last {len(recent)} work turns. Where a result can "
                     "be checked in Wolfram, check it there as the SECOND falsifier "
                     "(wolframscript -code '...'); the open-source tools stay PRIMARY. If it "
                     "cannot run (absent, kernel busy, licence), say so and continue -- that "
                     "is compliance; silence is not.")
    lines.append("  This detects MISSING TRACES, not missing rigour. A check you run in THIS "
                 "turn for last turn's edit is invisible to it, and a note needs no test. If "
                 "the trace is genuinely owed, produce it now rather than asserting it was done.")
    return "\n".join(lines)


# --------------------------------------------------------------------------------------
# Survey mode -- the script that reproduces every number in the docstring
# --------------------------------------------------------------------------------------

def wilson(k: int, n: int, z: float = 1.959963984540054):
    """Wilson score interval for a proportion. Closed form, so the hook needs no SciPy.

    Cross-verified against statsmodels.proportion_confint(method='wilson') and against a
    direct SciPy construction in the test file, per the two-tool rule of 2026-04-21.
    """
    if n <= 0:
        return (0.0, 0.0, 0.0)
    p = k / n
    d = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = (z / d) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (p, max(0.0, centre - half), min(1.0, centre + half))


def survey(paths) -> dict:
    """Recompute the docstring's figures from real transcripts.

    Also reports each signal's FIRE RATE and flags any signal that fires on every work turn
    or on none of them. A detector whose signal is constant is vacuous, and this project
    shipped exactly that once: `boundary_band_sensitivity` was an unconditional constant,
    vacuous in 41 of 41 archived reports, and its guard never noticed because it read the
    source text instead of calling the function.
    """
    st = {"turns": 0, "work": 0, "code": 0, "doc_only": 0,
          "miss_follow": 0, "miss_analyse": 0, "miss_ppass": 0,
          "follow_targeted": 0, "stem": 0, "test": 0,
          "naive_redirects": 0, "rej_devnull": 0, "rej_heredoc": 0, "rej_shape": 0,
          "kept_redirects": 0, "bash": 0, "parse_seconds": 0.0, "bytes": 0}

    def count_redirects(name, inp):
        if name != "Bash":
            return
        cmd = str((inp or {}).get("command") or "")
        st["bash"] += 1
        bodies = heredoc_spans(cmd)
        assigns = shell_assignments(cmd)
        for m in _REDIRECT.finditer(cmd):
            st["naive_redirects"] += 1
            # The same resolution the detector applies, so the survey cannot
            # disagree with the hook on what a redirect target names.
            verdict = redirect_verdict(
                resolve_shell_vars(m.group("target"), assigns), m.start(), bodies)
            st[{"heredoc": "rej_heredoc", "devnull": "rej_devnull",
                "shape": "rej_shape", "write": "kept_redirects"}[verdict]] += 1

    for path in paths:
        p = pathlib.Path(path)
        if not p.is_file():
            continue
        st["bytes"] += p.stat().st_size
        t0 = time.time()
        state = {"offset": 0, "open": None, "seq": 0, "reads": {}}
        history = []
        with p.open("r", errors="ignore") as fh:
            scan(fh, state, on_close=history.append, on_tool=count_redirects)
        if state.get("open"):
            history.append(audit(state["open"], prior_read_paths(state)))
        st["parse_seconds"] += time.time() - t0
        for v in history:
            st["turns"] += 1
            if not v["is_work"]:
                continue
            st["work"] += 1
            st["code"] += 1 if v["code"] else 0
            st["doc_only"] += 1 if v["doc_only"] else 0
            st["follow_targeted"] += 1 if v["follow"] == "targeted" else 0
            st["stem"] += 1 if v["stem"] else 0
            st["test"] += 1 if v["analysed"] else 0
            st["miss_follow"] += 1 if "FOLLOW" in v["missing"] else 0
            st["miss_analyse"] += 1 if "ANALYSE" in v["missing"] else 0
            st["miss_ppass"] += 1 if "P-PASS" in v["missing"] else 0
    return st


def _print_survey(st: dict) -> None:
    w, c = st["work"], st["code"]
    print(f"transcript bytes      : {st['bytes'] / 1e6:.1f} MB, parsed in {st['parse_seconds']:.2f} s")
    print(f"turns                 : {st['turns']}   work turns: {w}   code-touching: {c}   doc-only: {st['doc_only']}")
    print(f"bash calls            : {st['bash']}")
    print("naive `>` redirect detector, rejected by filter:")
    print(f"  matches             : {st['naive_redirects']}")
    for key, label in (("rej_devnull", "/dev/null"), ("rej_heredoc", "inside heredoc body"),
                       ("rej_shape", "not path-shaped"), ("kept_redirects", "KEPT as a write")):
        n = st[key]
        pct = 100.0 * n / st["naive_redirects"] if st["naive_redirects"] else 0.0
        print(f"  {label:<20}: {n} ({pct:.1f}%)")
    print("signal fire rates over work turns (a rate of 0% or 100% would be VACUOUS):")
    for key, label, denom in (("follow_targeted", "FOLLOW targeted", w), ("stem", "STEM tool used", w),
                              ("test", "ANALYSE trace", w), ("miss_follow", "FOLLOW missing", w),
                              ("miss_analyse", "ANALYSE missing", w), ("miss_ppass", "P-PASS missing", c)):
        if not denom:
            print(f"  {label:<18}: n/a")
            continue
        p, lo, hi = wilson(st[key], denom)
        flag = "  <-- VACUOUS" if st[key] in (0, denom) else ""
        print(f"  {label:<18}: {st[key]} of {denom} = {100 * p:.1f}%  95% Wilson [{100 * lo:.1f}%, {100 * hi:.1f}%]{flag}")


# --------------------------------------------------------------------------------------
# Hook entry
# --------------------------------------------------------------------------------------

def find_transcript(session_id: str):
    if not session_id:
        return None
    root = pathlib.Path.home() / ".claude" / "projects"
    try:
        for p in root.glob(f"*/{session_id}.jsonl"):
            return p
    except Exception:                                        # noqa: BLE001
        pass
    return None


def migrate_turn(turn):
    """Backfill keys a persisted turn predates, returning it in the CURRENT shape.

    THE DEFECT THIS EXISTS FOR, found by execution on 2026-09-22. `state["open"]` is a
    turn dict serialised to JSON and reloaded on the next prompt. `new_turn()` gained a
    `"scans"` key on 2026-09-20 16:42; a turn serialised at 15:33 that day has no such
    key. `record_tool` then evaluates `turn["scans"]` and raises KeyError on the FIRST
    tool line of the next scan. `scan()` assigns `state["offset"] = fh.tell()` on its
    LAST line, so the abort leaves the offset unchanged, `main()`'s bare `except`
    swallows the traceback, and the state is rewritten with the SAME offset. Every
    later prompt replays the same bytes and dies in the same place. The detector
    consumed nothing and recorded nothing for 2 days while reporting no error at all.

    Verbatim, from the replay that established it:
        File "ffafp_audit.py", line 496, in record_tool
          if _TREE_SCAN.search(cmd) and len(turn["scans"]) < SEARCH_CAP:
        KeyError: 'scans'

    All 67 tests in the suite pass, and every one of them builds turns through
    `new_turn()`. None loads a turn persisted by an OLDER build, which is the only
    input that triggers this. That is the coverage gap.
    """
    if not isinstance(turn, dict):
        return None
    for k, v in new_turn().items():
        if k not in turn:
            turn[k] = list(v) if isinstance(v, list) else v
    return turn


def load_state(sf: pathlib.Path) -> dict:
    st = {"offset": 0, "open": None, "seq": 0, "reads": {}, "last_work": None,
          "reported": None, "history": []}
    try:
        if sf.exists():
            st.update(json.loads(sf.read_text()))
    except Exception:                                        # noqa: BLE001
        pass
    st["open"] = migrate_turn(st.get("open"))
    st["last_work"] = migrate_turn(st.get("last_work"))
    return st


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--survey":
        _print_survey(survey(sys.argv[2:]))
        return

    try:
        payload = json.load(sys.stdin)
    except Exception:                                        # noqa: BLE001
        payload = {}
    sid = str(payload.get("session_id") or "").replace("/", "_")[:128]
    event = str(payload.get("hook_event_name") or "UserPromptSubmit")

    tpath = payload.get("transcript_path") or find_transcript(sid)
    if not tpath:
        return
    tpath = pathlib.Path(tpath)
    if not tpath.is_file():
        return

    STATE_DIR.mkdir(parents=True, exist_ok=True)
    sf = STATE_DIR / (sid or "default")
    state = load_state(sf)

    try:
        size = tpath.stat().st_size
    except Exception:                                        # noqa: BLE001
        return
    # A rotated or truncated transcript must not be scanned from a stale offset.
    if state.get("offset", 0) > size:
        state = {"offset": 0, "open": None, "seq": 0, "reads": {}, "last_work": None,
                 "reported": None, "history": []}
    if state.get("offset", 0) == 0 and size > COLD_START_MAX_FILE:
        state["offset"] = size - COLD_START_TAIL_BYTES

    before_offset = int(state.get("offset", 0) or 0)
    scan_error = ""
    try:
        with tpath.open("r", errors="ignore") as fh:
            if state.get("offset", 0) > 0 and not state.get("aligned"):
                # A cold start from the tail lands mid-line. Discard the partial line and
                # RECORD the realigned offset, because scan() seeks to state["offset"]
                # itself -- an earlier draft did the readline and then had it undone by
                # that seek, which is the kind of defect only running the thing reveals.
                fh.seek(state["offset"])
                fh.readline()
                state["offset"] = fh.tell()
            scan(fh, state)
        state["aligned"] = True
    except Exception as exc:                                 # noqa: BLE001
        scan_error = "%s: %s" % (type(exc).__name__, exc)

    # ------------------------------------------------------------------------------
    # LIVENESS SELF-CHECK. A detector reporting "nothing missing" because it is DEAD is
    # indistinguishable downstream from one reporting "nothing missing" because nothing
    # was missing. This project has paid for that confusion once already -- 16 of 17
    # panel tool calls errored and were read as results. The two silences differ in ONE
    # mechanically checkable way: a live detector's byte offset ADVANCES when the
    # transcript grows. So that, and not the verdict, is what is asserted here.
    #
    # Recovery is bounded rather than absent. An abort inside scan() leaves the offset
    # where it was, so the next prompt replays the same bytes and dies identically: the
    # failure is a RATCHET, not a blip, and 2 days of silence is what that costs. After
    # STALL_LIMIT consecutive stalls the ONLY per-turn structure a bad line can poison
    # -- the open turn -- is dropped and the offset is moved to the current end of file.
    # That forfeits the turns already lost. It cannot forfeit future ones. Losing one
    # turn beats losing two days, and the forfeit is REPORTED, never silent.
    # ------------------------------------------------------------------------------
    now_offset = int(state.get("offset", 0) or 0)
    stalled = bool(scan_error) or (size > before_offset and now_offset <= before_offset)
    state["stall"] = (int(state.get("stall", 0) or 0) + 1) if stalled else 0
    state["last_error"] = scan_error
    alarm = ""
    if state["stall"] >= STALL_LIMIT:
        state["open"] = None
        state["reads"] = {}          # a lookback cache, and poisonable in the same way
        state["offset"] = size
        state["aligned"] = True
        state["stall"] = 0
        state["recovered"] = int(state.get("recovered", 0) or 0) + 1
        alarm = ("[ffafp] THE DETECTOR ITSELF WAS DEAD and has been re-armed at the end of "
                 "the transcript. It consumed %d bytes without recording a verdict; those "
                 "turns are FORFEIT and their FFAFP traces were never checked. Cause: %s. "
                 "Treat this session's clean FFAFP history as ABSENT EVIDENCE, not as "
                 "evidence of absence." % (max(0, size - before_offset), scan_error or
                                           "offset did not advance while the transcript grew"))

    # The turn that just finished is the OPEN one if this prompt's line is not yet written,
    # and the last CLOSED work turn otherwise. Both orders occur, so take whichever is real
    # and de-duplicate on the turn's uuid so the same turn is never reported twice.
    candidate = None
    if state.get("open") and (state["open"].get("mutations")):
        candidate = state["open"]
    elif state.get("last_work"):
        candidate = state["last_work"]

    if candidate:
        verdict = audit(candidate, prior_read_paths(state))
        already = state.get("reported") == verdict.get("id")
        hist = state.get("history") or []
        if not already:
            hist.append({"id": verdict["id"], "ts": verdict["ts"], "work": verdict["is_work"],
                         "missing": verdict["missing"],
                         # ADDED 2026-09-24 (CC1): the Wolfram window below reads
                         # this. Without it the window is blind and the nudge
                         # could never fire -- an addition nothing reaches.
                         "stem": verdict.get("stem") or []})
            state["history"] = hist[-HISTORY_LIMIT:]
            state["reported"] = verdict.get("id")
        msg = "" if already else render(verdict, state.get("history") or [])
    else:
        msg = ""

    try:
        sf.write_text(json.dumps(state))
    except Exception:                                        # noqa: BLE001
        pass

    if alarm:
        msg = alarm + ("\n" + msg if msg else "")

    if not msg:
        return
    # Suppressed from the transcript by default: the notice is addressed to the assistant,
    # and a visible block on every work turn becomes wallpaper. FFAFP_AUDIT_VISIBLE=1 surfaces
    # it for the founder when he wants to watch the hook working.
    print(json.dumps({
        # An alarm is NEVER suppressed. The suppression exists so a routine notice does
        # not become wallpaper; a dead instrument is not routine.
        "suppressOutput": (not alarm) and os.environ.get("FFAFP_AUDIT_VISIBLE", "") != "1",
        "hookSpecificOutput": {"hookEventName": event, "additionalContext": msg},
    }))


if __name__ == "__main__":
    try:
        main()
    except Exception:                                        # noqa: BLE001
        pass
    sys.exit(0)
