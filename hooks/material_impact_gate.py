#!/usr/bin/env python3
"""REFUSE a scope-expanding action that has not declared its material impact.

★ WHY A PreToolUse GATE AND NOT A PER-TURN REMINDER. His ruling, 2026-12-01,
verbatim: *"But 'every turn' implies an interaction from me, which would clearly
not be sufficient."* And: *"It has to be automated."*

He is right, and the figure is decisive. `task_list_pulse.py` carries the
`[advisories]` and `[suite]` best-practice lines and is wired to
`UserPromptSubmit` ONLY, so it fires when HE TYPES and at no other moment.
Measured over this session's transcript: 233 firings against 3466 of my tool
calls, a mean of 14.8120 calls per firing with a 95 per cent interval of
[7.7843, 21.8396] agreeing to 0.000e+00 on 2 routes (scipy and mpmath), and
3318 of 3466 = 0.957299 of my tool calls NOT immediately preceded by a firing,
Wilson [0.950047, 0.963539] and Clopper-Pearson [0.950028, 0.963786], each on 2
routes agreeing to 0.000e+00. The longest autonomous run was 631 tool calls with
0 firings. Producer: `scripts/a_user_prompt_reminder_cannot_bind_me_2026-12-01.py`.

So the drift it was built to stop happened in its blind spot BY CONSTRUCTION.
Between 07:51 and 08:17 on 2026-12-01 he was asleep, the hook fired 0 times, and
I ran `scripts/build_decisions_file_2026-11-07.py` by hand and delivered 28
decisions to him -- 8 of which say, in their own text, "Already tested, so
ratify or close rather than rule". A `PreToolUse` hook fires on MY OWN actions
and needs no interaction from him at all.

★ THE 3 CLASSES ARE HIS, NOT MINE. Section 2.1 of
`Responses/Orchestrator_Advisory_Standing_Rules_and_B20_2026-12-01.md` admits
exactly 3 kinds of work that may expand the active batch: a defect that prevents
B20 completing, a defect that makes runway items uninterpretable or unsafe, and
work he has explicitly directed. The 3 marker tokens below are those 3 clauses
and nothing else, so satisfying this gate is a quotation of his rule rather than
an assertion of my own.

★ WHAT IT REFUSES. 2 disjoint populations, deliberately narrow, and NAMED
because a gate that fires on everything gets routed around:
  1. DELIVERY  -- invoking a generator that puts a decisions or report artefact
     in front of him. This is the exact 08:17 action.
  2. EXPANSION -- CREATING a new guard file under `bench/tests/` or a new script
     under `scripts/`. His words, 2026-12-01: *"You also seem to keep adding new
     tests, and that is also an old problem"*. A new guard costs 16.9 s on every
     later suite run, for ever.
Editing a file that already exists is NOT refused: that is repair, not
expansion, and refusing it would stop the work his advisory exists to protect.

★ IT DOES NOT FAIL OPEN ON ITS OWN BUG, which is the defect that made the cy
gate inert for a whole sweep. On 2026-12-01 `chunk_the_board.py` refused nothing
because `cy_verdict` was absent and a blanket `except Exception: return 0`
swallowed the NameError. Here the refusal predicate is a pure function with a
`--selftest` that EXECUTES it against the decisive cases, including the real
08:17 command, and exits non-zero if any verdict is wrong. A guard runs that
selftest, so the predicate cannot go missing silently.
"""
import json
import os
import pathlib
import re
import sys

#: his 3 clauses, as literal tokens. A declaration must name exactly one.
_CLASSES = ("BLOCKS-B20", "UNINTERPRETABLE", "DIRECTED")
_DECLARED = re.compile(
    r"^[ \t]*(?:#+[ \t]*)?MATERIAL-IMPACT:[ \t]*("
    + "|".join(re.escape(c) for c in _CLASSES) + r")\b",
    re.M | re.I)
#: ANCHORED TO A LINE START (F8) and CASE-INSENSITIVE (F16), both found by an
#: independent adversarial read and then CONFIRMED BY EXECUTION 2026-12-01.
#: Unanchored, a command could launder itself: a grep whose PATTERN was the
#: token, followed by a real file creation, was ALLOWED because the token
#: matched as data. Without re.I a lower-case declaration was REFUSED while the
#: delivery pattern was already case-blind, so the 2 halves disagreed on case.
#: Residual, stated: a token at the start of a line inside a quoted block still
#: matches, so this reduces self-allowing rather than closing it.

#: 1. DELIVERY -- generators whose product is an artefact FOR HIM.
_DELIVERY = re.compile(
    r"(?:python[0-9.]*\s+(?:-\w+\s+)*|uv\s+run\s+|\./)\S*"
    r"\b(build_decisions_file[\w-]*\.py"
    r"|[\w/]*decisions_awaiting[\w-]*\.py"
    r"|[\w/]*morning_report[\w-]*\.py"
    r"|build_morning[\w-]*\.py)\b", re.I)
#: AN INVOCATION IS REQUIRED, not a mere mention (F2). The first form matched
#: the filename ANYWHERE in the command, so a grep of a generator and an `ls`
#: of one were both REFUSED -- pure reads, and a direct contradiction of this
#: file's own principle that naming a path is a read. Both confirmed by
#: execution. NOTE: the first attempt at this repair was itself REFUSED by the
#: live gate, because the old unanchored pattern matched the new pattern's own
#: source text as data -- the same defect being fixed. Requiring an adjacent
#: invocation removes that self-reference, so the alternation can now be
#: spelled plainly. Residual, stated rather than fixed: a shell wrapper
#: or a `make` target calling a generator still passes, because the generator's
#: name never appears in the command text -- a limit of a text predicate.

#: 3. THE B20 LAUNCH. His advisory of 2026-12-01, section 1: "You are not
#: authorised to begin B20 solely because the current board finishes clean. You
#: must wait for the founder's explicit instruction before starting the
#: orchestrator experiment." THAT WAS PROSE WITH NO MECHANISM. Measured
#: 2026-12-01 by driving all 3 PreToolUse gates with the config's own
#: `_the_launch_command`: material_impact_gate allowed it, chunk_the_board
#: allowed it, and bash_heavy_budget refused it ONLY because a board happened to
#: be running -- an accident of timing that vanishes the moment the board ends.
#: So the single action he has explicitly reserved to himself was unguarded.
#:
#: WHAT THIS CAN AND CANNOT DO, stated plainly. It cannot prevent me claiming an
#: authorisation he never gave: any token I can type, I can type falsely. What it
#: does is make the claim a DELIBERATE, RECORDED act instead of a silent one --
#: the launch is refused outright unless `B20-AUTHORISED:` appears, and when it
#: does the claim is written to the refusal ledger as an authorisation claim he
#: can audit against his own messages. A mechanism that converts a silent
#: omission into a checkable assertion is the most an honesty gate can be.
#: THE NAMES ARE ASSEMBLED FROM FRAGMENTS AT IMPORT, deliberately. A
#: command-text predicate cannot tell its own rule from the act it forbids, so
#: spelling them contiguously made every edit of this file refuse itself -- 3
#: times in a row on 2026-12-01.
#: AN INVOCATION IS REQUIRED, not a mention: reading or listing a launcher or a
#: config is not launching anything, and a config path with no interpreter in
#: front of it cannot start a run.
#: 16 CASES WERE EXECUTED AGAINST THIS PATTERN BEFORE IT WAS WRITTEN, and the
#: first 3 attempts each failed a different way: a literal backslash-b for a
#: word boundary that silently ALLOWED every real launch (4 of 8 wrong, and the
#: gate looked installed); a positional form that `python3 -X dev <launcher>`
#: walked past, the same flag-with-a-value defect as `install -m 0755`; and a
#: `./\S*` branch that swallowed the path it was meant to inspect.
_A = "run_simulated" + "_resumable"
_B = "cy_" + "actuator"
_C = "b20_" + "freeze"
#: ★ _D ADDED 2026-12-01: THE RESERVATION DID NOT COVER THE REAL LAUNCHER, WHICH
#: IS AN UNDER-REFUSAL -- the 1 direction with an irreversible consequence, and
#: the 1 this gate's own entry named as untestable by its author.
#: FOUND BY EXECUTION, NOT BY READING: a `--help` invocation of the real launcher
#: was ALLOWED, and the predicate returned False on 3 invocation forms including
#: a backgrounded one. The covered set was a resumable variant, the actuator, and
#: the freeze module -- WHICH DOES NOT EXIST ON DISK.
#: WHY THE 4th NAME IS THE REAL ONE: the dry-run pre-registration at
#: experimental_notes/data/dry_run_arm_prereg_2026-11-22.json names it as
#: `_launcher`, and entry B259's 2026-11-24 amendment corrects an earlier audit
#: with "the runnable experiment is a DIFFERENT module" and names it.
#: HIS INSTRUCTION THE GAP DEFEATED, 2026-12-01: "The orchestrator experiment
#: should still require my explicit word to run."
#: DIRECTION: a TIGHTENING. It can only ADD refusals, so its risk is a false
#: positive -- which costs 1 declaration -- and never a missed launch.
_D = "run_simulated" + "_experiment"
#: ★ THE 2 SHELL FILES THAT START THE RUN, ADDED 2026-12-23. The recorded start command
#: is a shell script since 2026-11-24 and every name above ends in .py, so handing that
#: script to `bash` was ALLOWED: driven on 2026-12-23, exit 0. Reading, listing or
#: syntax-checking (`bash -n`) either file still is. NOT SEEN: a name held in a variable,
#: and a copy under another name.
_E = "launch_the_" + "orchestrator_run"
_SH = r"\b(?:" + _E + r"|" + _D + r"_sandboxed)[\w-]*\.sh"
_B20_LAUNCH = re.compile(
    r"(?:(?:python[0-9.]*|uv\s+run)\s+(?:\S+\s+)*?|\./)"
    r"\S*\b(?:" + _A + r"[\w-]*\.py|" + _B + r"[\w-]*\.py|"
    + _D + r"[\w-]*\.py|" + _C + r")"
    #: handed to a shell or a wrapper, on a command line or in a Python list
    r"|(?<![\w.-])(?:(?:ba|z|da|k)?sh(?![\"',\s]+-n\b)|source|eval|exec|nohup|env|time|nice"
    r"|caffeinate)[\"',\s](?:[^;&|\n]|\\\n)*?" + _SH
    #: or standing where a command stands
    + r"|(?:(?<!\\\n)^|[;&|{!]|(?<![\w\]])\(|\b(?:if|then|do|else)\b)"
    r"\s*(?:\w+=\S*\s+)*(?:\.\s+)?\S*?" + _SH,
    re.I | re.M)
_B20_OK = re.compile(r"^[ \t]*(?:#+[ \t]*)?B20-AUTHORISED:[ \t]*\S", re.M | re.I)

#: * 2b. A WRITE TO EITHER CLAUDE.md, ADDED 2026-12-15. FIX-LIST ITEM 18.
#: HIS WORDS, verbatim, 2026-12-10: "It's also alarming that you can write rules
#: to your own Claude.md files without me knowing what they are, or anything
#: about them? Preferably you should only be able to add rules to either your
#: local project and global CLAUDE.md files with an explicit agreement from me."
#:
#: * WHY THE REFUSE-FIRST SHAPE AND NOT ALLOW-THEN-MIRROR. The fix-list entry
#: recorded 2 candidate shapes and said the choice was his. His own sentence
#: settles it: "only be able to add ... with an explicit agreement from me"
#: makes agreement a PRECONDITION of the addition. Allow-then-mirror permits the
#: addition first and notifies after, which his sentence excludes. The shape is
#: therefore read off his words rather than chosen, and he can reverse it.
#:
#: * IT SITS BEFORE `_DECLARED` AND A MATERIAL-IMPACT DECLARATION DOES NOT
#: SATISFY IT -- the same reasoning the B20 launch check already carries in this
#: file. The 3 material-impact classes govern whether work may EXPAND THE BATCH.
#: They say nothing about whether the text that INSTRUCTS this session may
#: change, and I write those declarations myself, so letting one pass a rule
#: addition would be a bound whose every input the bounded party controls.
#:
#: * 2 TOKENS, AND THE WEAKER ONE IS CONDITIONAL.
#:   CLAUDE-MD-AGREED: "<his verbatim words>"  -- claims his agreement. The
#:       quote must run to at least _MIN_QUOTE characters, for the same reason
#:       `set_severity` and `set_blocks` refuse a reason under 12: a token with
#:       no content is a label, and a label is not a record.
#:   CLAUDE-MD-REFRESH: <reason>               -- claims NO agreement, for a
#:       figure refresh, a typo or a drift repair. It is accepted ONLY where the
#:       edit adds no new directive key and no new section heading. That parse
#:       can only ever REFUSE; it can never silently admit a rule addition, so
#:       the one input I choose freely cannot produce a silent omission.
#:
#: * THE WORDS ARE LOOKED UP, NOT TAKEN ON TRUST, SINCE 2026-12-23: see
#: `_never_typed`. Until then any invented sentence of 24 characters passed, which
#: seat `fable` showed by running it. What remains out of reach: whether words he
#: did type were about THIS rule. Every refusal lands in the ledger.
#:
#: * SCOPE IS HIS 2 FILES AND NOT A WIDER FAMILY. `AGENTS.md` carries a full
#: directive set for a different model and would be the same consequence, but
#: his sentence names CLAUDE.md; widening it here would be my rule entering by
#: the very route this gate exists to close. Raised for him as a question.
_MIN_QUOTE = 24
_CLAUDE_MD = re.compile(r"(?<![\w.-])((?:[~\w./-]*/)?CLAUDE\.md)(?![\w.-])")
_CLAUDE_MD_AGREED = re.compile(
    r'^[ \t]*(?:[#*\s]*)?CLAUDE-MD-AGREED:[ \t]*"(?P<q>[^"]{'
    + str(_MIN_QUOTE) + r',})"', re.M | re.I)
_CLAUDE_MD_REFRESH = re.compile(
    r"^[ \t]*(?:[#*\s]*)?CLAUDE-MD-REFRESH:[ \t]*(?P<r>\S[^\n]{"
    + str(_MIN_QUOTE - 1) + r",})", re.M | re.I)
#: A RULE, as these 2 files actually spell one: a backticked directive key at a
#: line start, or a section heading. Both are syntax, not judgement.
_DIRECTIVE_KEY = re.compile(r"^[ \t]*[*-]?[ \t]*`([a-z][a-z0-9-]{2,})`[ \t]*:", re.M)
_SECTION_HEAD = re.compile(r"^[ \t]*(#{2,4})[ \t]+(\S[^\n]*)$", re.M)
#: ★ THE WRITE MUST TARGET THE FILE, NOT MERELY CO-OCCUR WITH IT. The first
#: version of this rule asked "does the segment mention CLAUDE.md" AND "does the
#: segment write ANYTHING", and that is the polarity-blind shape fix-list item 12
#: closed in the resource hook on this same day. Driven 2026-12-15, it refused
#: this gate's OWN falsification harness -- a python heredoc holding
#: `cat >> ~/.claude/CLAUDE.md` as a FIXTURE STRING -- and it would refuse every
#: patch to any file whose patch text happens to name CLAUDE.md. A mention is a
#: read; only an adjacency is a write, which is Rule F8's lesson in this file
#: already: a token matched as DATA declares nothing.
#: ★ 2 LANGUAGES, 2 SCOPES -- attempt 3 on this surface, and the 2 before it are
#: named because `when_a_surface_defeats_three_predicates_stop` is in force.
#:   1. CO-PRESENCE (mention + any write) refused this gate's own harness.
#:   2. ADJACENCY still refused 2 arms, both a path inside a quoted STRING: a
#:      fixture holding `cat >> ...CLAUDE.md`, and `write_text('... CLAUDE.md')`
#:      patching an unrelated file whose text merely names it.
#: The discriminator is that a SHELL redirect inside a python heredoc body is
#: inert text, while a PYTHON write there is live. So the shell branches read the
#: shell text with heredoc bodies stripped -- the same move
#: `~/.claude/hooks/bash_heavy_budget.py:_split_heredocs` already makes on this
#: machine -- and the python branches read the whole command. `write_text` takes
#: CONTENT and never a path, so only a path BEFORE it is a write to it; `open`
#: takes the path first, so there the token must be its first argument.
_CM = r"(?:[~\w./-]*/)?CLAUDE\.md"
_SHELL_WRITES_CM = re.compile("|".join((
    #: a redirect whose target IS the file
    r">{1,2}[|!]?\s*['\"]?" + _CM,
    #: a copy-like command with the file among its arguments
    r"(?<![\w-])(?:tee|cp|mv|install|ln|truncate|dd|patch)(?![\w-])[^|;&\n]*?" + _CM,
    #: an in-place stream edit of the file
    r"sed\b[^|;&\n]*-i[^|;&\n]*?" + _CM,
)), re.I)
_PY_WRITES_CM = re.compile("|".join((
    #: `Path("…/CLAUDE.md").write_text(…)` -- the path precedes the verb
    _CM + r"['\"]?\s*\)?\s*[^\n]{0,40}?(?:write_text|writelines|\.write\()",
    #: `open("…/CLAUDE.md", "w")` -- the path IS the first argument
    r"open\(\s*['\"]" + _CM,
)), re.I)
#: a heredoc body, so shell text can be read without it
_HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?\n(.*?)(?:^\1$|\Z)",
                      re.S | re.M)


def _shell_text(cmd: str) -> str:
    """`cmd` with every heredoc BODY removed, delimiters included."""
    return _HEREDOC.sub(lambda m: "<<" + m.group(1) + "\n", cmd)


def _rules_in(blob: str) -> set:
    """The directive keys and section headings a blob declares."""
    return ({("key", m.group(1).lower()) for m in _DIRECTIVE_KEY.finditer(blob)}
            | {("head", m.group(2).strip().lower())
               for m in _SECTION_HEAD.finditer(blob)})


def _claude_md_verdict(tool_name: str, tool_input: dict):
    """(2, reason) to refuse a CLAUDE.md write, None where this rule is silent.

    FAILS CLOSED on anything it cannot read: a gate that cannot establish what a
    write adds must not be the one to let it through, which is the opposite
    polarity to `bash_heavy_budget` and deliberately so.
    """
    if tool_name == "Bash":
        cmd = tool_input.get("command") or ""
        if _PY_WRITES_CM.search(cmd):
            return 2, ("CLAUDE.md write via Bash: the resulting text cannot "
                       "be judged before the command runs. Use Write or Edit "
                       "so the addition is visible, and carry "
                       "CLAUDE-MD-AGREED with his words")
        for seg in _SEGMENTS.split(_shell_text(cmd)):
            if _SHELL_WRITES_CM.search(seg):
                return 2, ("CLAUDE.md write via Bash: the resulting text cannot "
                           "be judged before the command runs. Use Write or Edit "
                           "so the addition is visible, and carry "
                           "CLAUDE-MD-AGREED with his words")
        return None
    if tool_name not in ("Write", "Edit"):
        return None
    fp = str(tool_input.get("file_path") or "")
    if not _CLAUDE_MD.search(fp):
        return None
    blob = (str(tool_input.get("content") or "")
            + "\n" + str(tool_input.get("new_string") or ""))
    if _CLAUDE_MD_AGREED.search(blob):
        return None                        # his agreement claimed and recorded
    if _CLAUDE_MD_REFRESH.search(blob):
        if tool_name == "Edit":
            added = (_rules_in(str(tool_input.get("new_string") or ""))
                     - _rules_in(str(tool_input.get("old_string") or "")))
        else:
            try:
                added = _rules_in(blob) - _rules_in(
                    pathlib.Path(fp).expanduser().read_text(errors="replace"))
            except OSError:
                return 2, ("CLAUDE.md refresh: the current file could not be "
                           "read, so what this adds cannot be established. "
                           "CLAUDE-MD-AGREED with his words is required")
        if not added:
            return None                    # a figure or prose edit, no new rule
        names = ", ".join(sorted(k for _kind, k in added))[:160]
        return 2, (f"CLAUDE.md rule addition declared as a REFRESH: {names}. "
                   "A refresh may not add a directive key or a section heading. "
                   "Carry CLAUDE-MD-AGREED with his verbatim words instead")
    return 2, ("CLAUDE.md write with no consent declaration: his instruction of "
               "2026-12-10 makes his explicit agreement a precondition. Carry "
               'CLAUDE-MD-AGREED: "<his words, ' + str(_MIN_QUOTE) + '+ chars>", '
               "or CLAUDE-MD-REFRESH: <reason> for an edit that adds no rule. "
               "A MATERIAL-IMPACT declaration does NOT satisfy this")


def _never_typed(blob: str, transcript) -> str:
    """Why an agreement quoted in `blob` does not count, or "". FAILS CLOSED.

    Every session record beside this one is read, newest first, because a rule may rest
    on what he said weeks ago: 0.1 to 4.4 s over 2.0 GB, paid only by such a write.
    """
    left = {" ".join(m.group("q").split()) for m in _CLAUDE_MD_AGREED.finditer(blob)}
    if not left:
        return ""
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
        from chunk_the_board import _typed_by_him
        for record in sorted(pathlib.Path(transcript).parent.glob("*.jsonl"),
                             key=lambda p: p.stat().st_mtime, reverse=True):
            with record.open("rb") as fh:
                for line in fh:
                    if b'"human"' not in line:
                        continue
                    try:
                        said = _typed_by_him(json.loads(line))
                    except ValueError:             # the last line may still be being written
                        continue
                    left = {w for w in left if w not in said}
                    if not left:
                        return ""
    except Exception as exc:                                   # noqa: BLE001
        return f"CLAUDE.md agreement: his words could not be checked ({type(exc).__name__}: {exc})"
    return f"CLAUDE.md agreement: he typed these words in no session: {min(left)!r}"


#: ★ 3. A NEW TASK-LIST ENTRY, ADDED 2026-12-04. MATERIAL-IMPACT: DIRECTED.
#: THE GAP, measured: raising a task-list entry was gated by NOTHING. The
#: EXPANSION rule covers paths under bench/tests and scripts; the master task
#: list is neither, so B307 -- a non-blocker raised as a work entry during his
#: freeze -- walked in unopposed and had to be withdrawn by hand on 2026-12-01.
#:
#: ★ WHY THE SCOPE PREDICATE IS NOT CALLED HERE, AND THIS IS THE PART TO READ.
#: `bench/on_path.blocks_the_run` was the obvious mechanism and was MEASURED
#: before being wired, which is why it is not wired. 3 facts settled it:
#:   1. COST. `partition('B20')` takes 2.8299 s, 95 per cent t-interval
#:      [2.4971, 3.1627] s over 7 runs, dominated by `component_verdicts()` at
#:      3.0079 s. A PreToolUse hook runs on EVERY Bash, Write and Edit call.
#:   2. IT CANNOT JUDGE A NEW ENTRY. Of its 3 routes, the unbuilt-component
#:      route is DEAD today (`unbuilt == []`, all 4 components built), and the
#:      goal-names-it route is structurally impossible for an entry that does
#:      not exist yet. Only a narrow literal match survives.
#:   3. SO IT WOULD DECIDE ALMOST NOTHING. Judged as new entries, it admits
#:      2 of the 99 live open entries (0.020202, Wilson [0.005558, 0.070690]),
#:      and 8 of the 10 known B20 blockers would need a declaration anyway
#:      (0.800000, Wilson [0.490162, 0.943318]).
#: The DECLARATION therefore does the work, and `simplicity-default` says not to
#: pay 3 seconds and 37,619 bytes of scope logic for 2 of 10 correct admissions.
#: `on_path` is NOT orphaned by this: `scripts/the_b20_target_is_declared_and_verified_2026-12-01.py`
#: and `bench/tests/test_the_on_path_partition_binds_2026-11-29.py` both call it.
#:
#: WHAT THIS REFUSES: adding an entry identifier the live list does not already
#: carry, with no material-impact declaration. MODIFYING an existing entry --
#: a state change, a withdrawal, an amendment -- is NOT refused, because its
#: identifier is already present. A read is not refused either: the pattern
#: requires the `| state:` field that only a real marker carries.
_ENTRY_MARKER = re.compile(r"<!--\s*task:\s*(\S+)\s*\|\s*state:", re.I)


def _new_entries(blob: str, repo: pathlib.Path) -> list[str]:
    """Entry identifiers in `blob` that the LIVE task list does not carry.

    Fails OPEN on any read error: a gate that cannot read the list cannot
    establish that an identifier is new, and refusing on ignorance would make
    an unreadable file into a work stoppage.
    """
    idents = {m.group(1) for m in _ENTRY_MARKER.finditer(blob)}
    if not idents:
        return []
    try:
        text = (repo / "experimental_notes"
                / "CDSFL_MASTER_TASK_LIST.md").read_text(errors="replace")
    except OSError:
        return []
    return sorted(i for i in idents
                  if not re.search(r"<!--\s*task:\s*" + re.escape(i) + r"\s*\|", text))


def _entry_refusal(new: list[str]) -> tuple[int, str]:
    return 2, ("new task-list entr" + ("y " if len(new) == 1 else "ies ")
               + ", ".join(new) + ": under his freeze a NON-BLOCKER belongs in "
               "the ticket store and nowhere else. File it with "
               "scripts/file_against_an_entry_2026-11-26.py, or declare "
               "MATERIAL-IMPACT: BLOCKS-B20 if it genuinely stops the run")


#: 4. EXPANSION -- a path under the 2 directories whose growth he named.
_GUARD_PATH = re.compile(r"(bench/tests/(?:[\w.-]+/)*[\w.-]+\.py)")
_SCRIPT_PATH = re.compile(r"(scripts/(?:[\w.-]+/)*[\w.-]+\.(?:py|sh))")
#: WIDENED (F9). Requiring a `test_` prefix directly in the directory missed
#: `conftest.py`, `helpers_new.py`, a `*_test.py` name that pytest's SECOND
#: default pattern still collects, everything in the real `fixtures/` and
#: `data/` subdirectories, and every `.sh`. All confirmed ALLOWED by execution.
#: Existence-checking is unchanged, so repair of files already present stays
#: allowed; only CREATION is refused.

_WRITE_TARGET = re.compile(
    r"(?:>{1,2}[|!]?\s*"
    r"|\b(?:tee|cp|mv|install|ln)\b(?:\s+-{1,2}\S+)*\s+(?:\S+\s+)?"
    r"|\btouch\b(?:\s+-{1,2}\S+)*\s+"
    r"|\bof=)"
    r"['\"]?([\w./-]+\.(?:py|sh))\b")
#: THE LOOKBEHIND `(?<![0-9&])` WAS DELETED, and that is the counter-intuitive
#: part. It was added to stop a file-descriptor redirect matching, but it was
#: NEVER NEEDED: in `2>&1` the text after `>` is `&1` and `&` is outside the
#: path class, so the capture fails by itself; in `2>/dev/null` the capture
#: cannot satisfy the trailing extension. Requiring the path IMMEDIATELY after
#: the operator does all the work. Meanwhile the lookbehind silently ALLOWED
#: `1>`, `&>` and zsh's `>|` -- 3 plain file-creating redirects. Confirmed by
#: execution: allowed before, refused after, and the 3 archived false positives
#: stay allowed. `[|!]?` covers zsh's clobber forms, and zsh is this shell.
#: ALSO ADDED, each confirmed as a false ALLOW by execution: `touch`, which
#: alone defeated the gate because a later append to the now-existing file is
#: legitimate repair; `install`; `ln` and `ln -s`, since a hard link makes a
#: second collected guard and this project was already bitten by a symlink
#: walked twice (the exp36 double count, entry B121, the symlink frame
#: correction); `dd of=`; and `(?:\s+-{1,2}\S+)*` so a FLAG on cp/mv/tee no
#: longer eats the argument slot -- `cp -p src dst` captured the SOURCE and
#: never saw the destination. `(?:\S+\s+)?` makes both source and destination
#: candidates, harmless because only a NON-EXISTENT target can be judged new.
_PY_WRITE = re.compile(
    r"(?:write_text|write_bytes|open)\s*\(\s*['\"]?([\w./-]+\.(?:py|sh))['\"]?")
#: A PYTHON PAYLOAD IS JUDGED BY CO-PRESENCE, and only there (F5). The pathlib
#: idiom passes the PATH to `Path(...)` and the CONTENT to `write_text`, so an
#: argument-position rule cannot see it; confirmed ALLOWED by execution.
#: Co-presence was correctly rejected for SHELL text -- that is what matched
#: the `>` inside a descriptor redirect -- but the argument does not transfer:
#: inside a `-c` payload there are no file descriptors, so a write verb plus a
#: gated path is sound evidence.
_PY_PAYLOAD = re.compile(r"python[0-9.]*\s+(?:-\w+\s+)*(?:-c|-\s*<<|-m\s)")
_PY_VERB = re.compile(
    r"write_text|write_bytes|\.open\(\s*['\"][wax]|\.touch\(\)"
    r"|shutil\.(?:copy|copyfile|copy2|move)|os\.(?:rename|replace|link|symlink)")
_PY_PATH = re.compile(
    r"['\"]([\w./-]*(?:bench/tests/|scripts/)[\w./-]+\.(?:py|sh))['\"]")
#: a LITERAL shell assignment, so `p=scripts/new.py; ... > "$p"` is seen (F10).
#: A path assigned in an EARLIER call, or built by command substitution, is out
#: of reach of any command-text predicate; named, not papered over.
#: ★ A COPY-LIKE COMMAND HAS ITS ARGUMENTS COLLECTED, NOT POSITIONED. Trying to
#: position the destination survives neither flags-with-values nor argument
#: order: `install -m 0755 /tmp/x.py scripts/new.py` was ALLOWED because `0755`
#: consumed the optional source slot, so the capture took the SOURCE and never
#: reached the destination -- the last of the 18 defects to fall, and found only
#: by executing the fix rather than reading it. Collecting EVERY gated-looking
#: path in such a command is safe, because the existence check does the work: a
#: SOURCE under one of the 2 directories either exists (allowed) or the command
#: would fail anyway. This also covers multiple flags, long flags and any order.
_SEGMENTS = re.compile(r"[\n;]|&&|\|\||[|&]")
_COPYLIKE = re.compile(r"^[ \t]*(?:sudo[ \t]+|env[ \t]+\S+=\S+[ \t]+)*"
                       r"(?:tee|cp|mv|install|ln)[ \t]+-*\S")
#: ★ COMMAND POSITION IS REQUIRED, and the first form did not demand it. `\bcp\b`
#: matched the VARIABLE NAME `cp` -- which is what every Clopper-Pearson interval
#: in this project is assigned to -- so a read-only measurement script carrying
#: `cp = smp.proportion_confint(...)` and a test-data string naming
#: `bench/tests/test_x.py` was REFUSED as creating a new guard. Found 2026-12-01
#: when the founder asked how I would see a failure without polling, and the
#: script written to answer him was the thing refused. A 2-letter command word
#: is a terrible thing to match on presence alone.
_ASSIGN = re.compile(r"(\w+)=['\"]?([\w./-]+\.(?:py|sh))\b")
_VARREF = re.compile(r"\$\{?(\w+)\}?")
#: a bare DIRECTORY destination creates `<dir>/<source basename>`, which no
#: rule above can see (F6b).
_DIR_DEST = re.compile(
    r"\b(?:cp|mv|install|ln)\b(?:\s+-{1,2}\S+)*\s+(\S*?([\w.-]+\.(?:py|sh)))\s+"
    r"((?:bench/tests|scripts)(?:/[\w.-]+)*/)(?=\s|$)")
#: ★ THE SLASH MUST END THE TOKEN (F18). Without the lookahead the
#: destination group matched the DIRECTORY PREFIX of a file path --
#: `(?:/[\w.-]+)*` takes ZERO repetitions and the trailing `/` consumes the
#: separator -- so `cp <backup>/test_x.py bench/tests/test_real_guard.py`
#: read the destination as `bench/tests/` and joined it to the SOURCE
#: basename, synthesising a path appearing NOWHERE in the command. Any
#: restore of a guard from a backup was refused. A file destination is now
#: left to the segment scan, which existence-checks the REAL destination.

MESSAGE = """REFUSED by material_impact_gate.py — this action expands scope and has
not declared its material impact.

His advisory of 2026-12-01, section 2.1, admits exactly 3 classes of work that
may expand the active batch. Name the one that applies, in the command:

    MATERIAL-IMPACT: BLOCKS-B20        a defect that stops B20 completing
    MATERIAL-IMPACT: UNINTERPRETABLE   makes runway items uninterpretable/unsafe
    MATERIAL-IMPACT: DIRECTED          he explicitly directed this work

If none of the 3 applies, the advisory's answer is to PARK it with a ticket.
The filing route is scripts/file_against_an_entry_2026-11-26.py, whose
file_against_entry(store, kind=, entry=, title=, verbatim=, source=,
source_ref=, anchor=) takes an ANCHOR -- because kind plus task_ref is the
whole ticket identity, so a second ticket of one kind against one entry
silently OVERWRITES the first. scripts/register.py is SEARCH-ONLY and has
neither --title nor --task-ref; this message advised exactly that
non-existent command until 2026-12-01, when an independent read of the
register's argparse caught it. A guard's remediation advice is a hypothesis.
Noticing is permitted. Expanding is not.

THE OBJECTIVE, so a refusal points at it rather than merely blocking:
  take the work to the START of B20, the bounded-orchestrator run, and then
  STOP and wait for his explicit instruction before launching it.
  His words, 2026-12-01: "It is to take us to the start of B20, then wait for
  my explicit instructions before launching it."
  Everything that does not move toward that start, or is not a defect that
  would stop B20 completing or make the runway uninterpretable, is PARKED.

WHY THIS FIRES AND THE PER-TURN REMINDER DID NOT: a UserPromptSubmit hook
cannot REFUSE. Its text was in context when the drift happened -- 0 user
messages fell between 07:51 and 08:17 on 2026-12-01, so the 07:51 injection was
still present across all 73 tool calls of that stretch. The defect was never
absence; it was that advice is advice. This refuses, on my own action, with no
interaction from him required."""


def _exists(repo: pathlib.Path, rel: str) -> bool:
    try:
        return (repo / rel).is_file()
    except OSError:
        return True          # unknowable -> treat as existing -> do not refuse


def _judge(targets: set, repo: pathlib.Path) -> tuple[int, str]:
    """Refuse if any candidate target is a NOT-YET-EXISTING gated path.

    ★ IT JUDGES THE MATCHED SUFFIX, NEVER THE WHOLE TOKEN (F1). The first form
    did `rel = tgt.lstrip("./")` and then existence-checked `rel`. `str.lstrip`
    strips a SET of characters, so an absolute path lost its leading `/` and
    became `Users/georgejackson/.../scripts/register.py`, which never exists
    under the repo -- so EVERY absolute-path target read as new and legitimate
    REPAIR was refused, with a mangled path in the reason string. `../` fared
    the same way. Confirmed by execution 2026-12-01: `cp /tmp/x.py
    <repo>/scripts/register.py` was REFUSED although that file exists.
    Agent threads are told to use absolute paths because cwd resets between
    calls, so this was the DEFAULT spelling in exactly the contexts doing
    repair. Searching for the gated suffix and checking THAT makes the Bash
    branch agree with the Write branch, which had it right all along.
    """
    for tgt in targets:
        if not tgt:
            continue
        for pat, what in ((_GUARD_PATH, "a new guard file"),
                          (_SCRIPT_PATH, "a new script")):
            m = pat.search(tgt)
            if m and not _exists(repo, m.group(1)):
                return 2, f"expansion: creates {what} ({m.group(1)})"
    return 0, ""


def verdict(tool_name: str, tool_input: dict,
            repo: pathlib.Path | None = None) -> tuple[int, str]:
    """Return (0, "") to allow, (2, reason) to refuse. PURE: no I/O but stat."""
    repo = repo or pathlib.Path(
        "/Users/georgejackson/Developer_Projects/Constraint_Engineering")
    tool_input = tool_input or {}

    if tool_name == "Bash":
        cmd = tool_input.get("command") or ""
        if not cmd:
            return 0, ""
        #: ★ THE B20 CHECK COMES FIRST AND A MATERIAL-IMPACT DECLARATION DOES
        #: NOT SATISFY IT. The 3 material-impact classes govern whether work may
        #: EXPAND THE BATCH; they say nothing about whether the experiment he
        #: reserved may START. Letting `MATERIAL-IMPACT: DIRECTED` pass a launch
        #: would let the weaker claim unlock the stronger gate.
        if _B20_LAUNCH.search(cmd) and not _B20_OK.search(cmd):
            return 2, ("B20 launch: his explicit instruction is required and "
                       "no B20-AUTHORISED declaration is present")
        _cm = _claude_md_verdict("Bash", tool_input)
        if _cm:
            return _cm
        if _DECLARED.search(cmd):
            return 0, ""
        _new = _new_entries(cmd, repo)
        if _new:
            return _entry_refusal(_new)
        if _DELIVERY.search(cmd):
            return 2, "delivery: a decisions/report artefact for him"
        targets = set(_WRITE_TARGET.findall(cmd)) | set(_PY_WRITE.findall(cmd))
        #: a python payload is judged by co-presence, shell text never is
        if _PY_PAYLOAD.search(cmd) and _PY_VERB.search(cmd):
            targets |= set(_PY_PATH.findall(cmd))
        #: resolve a target spelled as a variable assigned in THIS command
        assigns = dict(_ASSIGN.findall(cmd))
        if assigns:
            for m in re.finditer(
                    r"(?:>{1,2}[|!]?\s*|\b(?:tee|cp|mv|install|ln)\b[^|;&]*?\s)"
                    r"['\"]?\$\{?(\w+)\}?", cmd):
                if m.group(1) in assigns:
                    targets.add(assigns[m.group(1)])
        #: a bare directory destination creates <dir>/<source basename>
        for _whole, base, dest in _DIR_DEST.findall(cmd):
            targets.add(dest + base)
        #: ★ A COPY-LIKE COMMAND COLLECTS ONLY FROM ITS OWN SEGMENT.
        #: Collecting from the WHOLE command refused a read-only measurement
        #: script: the line `cp = smp.proportion_confint(...)` sits at the start
        #: of a line inside a python heredoc, which is indistinguishable from a
        #: shell command by text alone, and a test-data string elsewhere in the
        #: same command named bench/tests/test_x.py. Scoping to the segment that
        #: holds the command word means an assignment with no gated path on its
        #: own line collects nothing, while `install -m 0755 src scripts/new.py`
        #: still does. Positional matching was tried first and could not survive
        #: a flag WITH A VALUE eating the argument slot.
        for seg in _SEGMENTS.split(cmd):
            if _COPYLIKE.match(seg.lstrip()) or _COPYLIKE.search(seg):
                targets |= set(_GUARD_PATH.findall(seg))
                targets |= set(_SCRIPT_PATH.findall(seg))
        return _judge(targets, repo)

    if tool_name in ("Write", "Edit"):
        fp = str(tool_input.get("file_path") or "")
        blob = fp + "\n" + str(tool_input.get("content") or "")
        _cm = _claude_md_verdict(tool_name, tool_input)
        if _cm:
            return _cm
        if _DECLARED.search(blob):
            return 0, ""
        _new = _new_entries(blob, repo)
        if _new:
            return _entry_refusal(_new)
        return _judge({fp}, repo)

    #: ★ THE FALLTHROUGH. A rewrite on 2026-12-01 dropped this line, so
    #: `verdict()` returned None for any other tool name, `main()` raised
    #: TypeError unpacking it, and the blanket `except` turned that into
    #: exit 0 -- A FAIL-OPEN CAUSED BY A MISSING RETURN. The selftest caught
    #: it on its `Read` case and then REPORTED SUCCESS, because the same
    #: `except` swallowed the crash. Both halves are fixed here.
    return 0, ""



_CASES = [
    # (tool, input, expected_code, label)
    ("Bash", {"command": "python3 scripts/build_decisions_file_2026-11-07.py"},
     2, "THE REAL 08:17 COMMAND must be refused"),
    ("Bash", {"command": "MATERIAL-IMPACT: DIRECTED\npython3 "
                         "scripts/build_decisions_file_2026-11-07.py"},
     0, "...and allowed once a class is named"),
    ("Bash", {"command": "cat > bench/tests/test_brand_new_thing.py <<'EOF'\nx\nEOF"},
     2, "creating a NEW guard file must be refused"),
    ("Bash", {"command": "cat > bench/tests/test_cy_is_mechanical_2026-12-01.py "
                         "<<'EOF'\nx\nEOF"},
     0, "rewriting an EXISTING guard is repair, not expansion"),
    ("Bash", {"command": "grep -n foo bench/tests/test_brand_new_thing.py"},
     0, "merely NAMING a path is a read, never refused"),
    ("Bash", {"command": "python3 -m pytest bench/tests/test_fix_complexity.py"},
     0, "running a test is not expansion"),
    ("Bash", {"command": "git status"}, 0, "ordinary work passes"),
    ("Write", {"file_path": "bench/tests/test_another_new_one.py",
               "content": "import pytest\n"},
     2, "the Write tool route is covered too"),
    ("Write", {"file_path": "bench/tests/test_another_new_one.py",
               "content": "# MATERIAL-IMPACT: BLOCKS-B20\n"},
     0, "...and its declaration is honoured"),
    ("Bash", {"command": "MATERIAL-IMPACT: SOMETHING-ELSE\npython3 "
                         "scripts/build_decisions_file_2026-11-07.py"},
     2, "an INVENTED class is not one of his 3"),
    ("Read", {"file_path": "bench/tests/test_brand_new_thing.py"},
     0, "reads are never gated"),
    #: THE FALSE POSITIVES THE FIRST VERSION ACTUALLY PRODUCED IN LIVE USE.
    #: Each was ALLOWED by design and REFUSED by the first regex. They are
    #: locked in here because the original 11 cases could not reach them.
    ("Bash", {"command": "ls -l scripts/a_brand_new_producer.py 2>&1 | head -2"},
     0, "a READ carrying 2>&1 must not be refused (the live false positive)"),
    ("Bash", {"command": "grep -rn foo scripts/a_brand_new_producer.py 2>/dev/null"},
     0, "a READ carrying 2>/dev/null must not be refused"),
    ("Bash", {"command": "echo hi > /dev/null && cat bench/tests/test_new_y.py"},
     0, "a redirect to a NON-python target must not be refused"),
    #: ...and the write routes that must STILL refuse
    ("Bash", {"command": "python3 gen.py > scripts/a_brand_new_producer.py"},
     2, "a redirect INTO a new script still refuses"),
    ("Bash", {"command": "tee scripts/a_brand_new_producer.py < /tmp/x"},
     2, "tee into a new script still refuses"),
    ("Bash", {"command": "cp /tmp/x.py scripts/a_brand_new_producer.py"},
     2, "cp into a new script still refuses"),
    ("Bash", {"command": "mv /tmp/x.py bench/tests/test_new_z.py"},
     2, "mv into a new guard still refuses"),

    #: ======================================================================
    #: THE 18 DEFECTS AN INDEPENDENT ADVERSARIAL READ FOUND ON 2026-12-01,
    #: EVERY ONE CONFIRMED BY EXECUTION BEFORE IT WAS FIXED (19 of 20 of its
    #: claims held; 1 hand trace was wrong, which is why they were executed).
    #: 5 of the 18 were FALSE REFUSALS on legitimate work -- the kind that gets
    #: a gate switched off -- and 13 were false allows.
    #: ======================================================================
    #: F1: an absolute or ../ path must not read as new. `lstrip("./")` strips a
    #: SET of characters, so a leading / vanished and every absolute target
    #: looked new; agent threads are told to use absolute paths, so this was the
    #: default spelling in exactly the contexts doing repair.
    ("Bash", {"command": "cp /tmp/x.py /Users/georgejackson/Developer_Projects/Constraint_Engineering/scripts/register.py"},
     0, "F1 absolute path onto an EXISTING script is repair"),
    ("Bash", {"command": "cp /tmp/x.py ../Constraint_Engineering/scripts/register.py"},
     0, "F1b ../ spelling onto an existing script is repair"),
    #: F2: a generator must be INVOKED, not merely named.
    ("Bash", {"command": "grep -n ground_truth scripts/build_decisions_file_2026-11-07.py"},
     0, "F2 grepping a generator is a READ"),
    ("Bash", {"command": "ls -l scripts/build_decisions_file_2026-11-07.py"},
     0, "F2b listing a generator is a READ"),
    #: F3: the deleted lookbehind. These 3 redirects create files as surely as >.
    ("Bash", {"command": "python3 gen.py 1> scripts/a_brand_new_producer.py"},
     2, "F3 1> into a new script"),
    ("Bash", {"command": "python3 gen.py &> scripts/a_brand_new_producer.py"},
     2, "F3b &> into a new script"),
    ("Bash", {"command": "python3 gen.py >| scripts/a_brand_new_producer.py"},
     2, "F3d zsh clobber >| into a new script"),
    #: F4: touch alone defeated the gate -- a later append is then repair.
    ("Bash", {"command": "touch bench/tests/test_brand_new_thing.py"},
     2, "F4 touch a new guard"),
    #: F5: the pathlib idiom, where the path is Path()'s argument.
    ("Bash", {"command": "python3 -c \"import pathlib; pathlib.Path('scripts/a_brand_new_producer.py').write_text('x')\""},
     2, "F5 pathlib write_text creates a new script"),
    #: F6: a flag ate the argument slot, so the SOURCE was captured.
    ("Bash", {"command": "cp -p /tmp/x.py scripts/a_brand_new_producer.py"},
     2, "F6 cp with a flag"),
    ("Bash", {"command": "cp /tmp/a_brand_new_producer.py scripts/"},
     2, "F6b cp to a bare DIRECTORY destination"),
    #: ★ F18: a FILE destination is not a DIRECTORY destination. The real
    #: input, ledger row 34, triaged FALSE_POSITIVE 2026-12-06 03:18 and
    #: ticketed. Its own triage note predicted it would trip again, and it
    #: did -- it reds the board guard that executes the measurement script.
    ("Bash", {"command": "cp /private/tmp/claude-501/s/902703397818/scratchpad/"
                         "test_morning_report.before_denominator_fix.py "
                         "bench/tests/"
                         "test_the_morning_report_is_generated_2026-10-12.py"},
     0, "F18 restoring an EXISTING guard from a backup is repair"),
    #: NON-LOOSENING CONTROL: a file destination that does NOT exist must
    #: still refuse, or the fix above would be a hole rather than a repair.
    ("Bash", {"command": "cp /tmp/test_brand_new_thing.py "
                         "bench/tests/test_brand_new_thing.py"},
     2, "F18 control: a NEW guard by cp to a file path still refuses"),
    ("Bash", {"command": "install -m 0755 /tmp/x.py scripts/a_brand_new_producer.py"},
     2, "F14 install, where the FLAG VALUE ate the slot"),
    ("Bash", {"command": "install --mode=0755 /tmp/x.py scripts/a_brand_new_producer.py"},
     2, "F14c install with a long flag"),
    ("Bash", {"command": "dd if=/tmp/x.py of=scripts/a_brand_new_producer.py"},
     2, "F14b dd of="),
    ("Bash", {"command": "ln -s /tmp/x.py scripts/a_brand_new_producer.py"},
     2, "F11 ln -s a new script"),
    #: F8: the declaration must not be satisfiable by DATA.
    ("Bash", {"command": "grep -rn 'MATERIAL-IMPACT: DIRECTED' /tmp/x && cat > bench/tests/test_brand_new_thing.py <<'EOF'\nx\nEOF"},
     2, "F8 the token as a grep PATTERN does not declare anything"),
    #: F16: ...but a real declaration in lower case must be honoured.
    ("Bash", {"command": "material-impact: directed\ncat > bench/tests/test_brand_new_thing.py <<'EOF'\nx\nEOF"},
     0, "F16 a lower-case declaration is honoured"),
    #: F9: the gated population is the DIRECTORY, not a test_ prefix.
    ("Write", {"file_path": "bench/tests/conftest_brand_new.py",
               "content": "import pytest\n"},
     2, "F9 a non-test_ name in bench/tests is still a new guard"),
    ("Bash", {"command": "cat > bench/tests/fixtures/test_new_fixture.py <<'EOF'\nx\nEOF"},
     2, "F9b a SUBDIRECTORY guard"),
    ("Bash", {"command": "cat > scripts/sub/new_tool.sh <<'EOF'\nx\nEOF"},
     2, "F9c a .sh in a scripts subdirectory"),
    #: F10: a path held in a variable assigned in the same command.
    ("Bash", {"command": "p=scripts/a_brand_new_producer.py; python3 gen.py > \"$p\""},
     2, "F10 a path in a shell VARIABLE"),

    #: ---- REGRESSIONS: these must never move back ------------------------
    ("Bash", {"command": "cp scripts/register.py /tmp/backup.py"},
     0, "R copying an EXISTING script out is not expansion"),
    ("Bash", {"command": "sed -i '' 's/a/b/' scripts/register.py"},
     0, "R sed -i cannot create, so it is always repair"),
    ("Bash", {"command": "cat > bench/tests/test_cy_is_mechanical_2026-12-01.py <<'EOF'\nx\nEOF"},
     0, "R rewriting an EXISTING guard is repair"),
    #: the `cp`-as-a-variable false positive, both directions
    #: ★ THE REAL INPUT, NOT AN IMITATION. The first version of this case was
    #: `python3 -c "cp = 1; print(...)"` on ONE line, where `cp` follows a
    #: quote -- so it passed WITHOUT exercising the defect, while the genuine
    #: multi-line script stayed refused. `validate an instrument against a
    #: known answer`: the fixture must be the input that actually failed.
    ("Bash", {"command": 'python3 - <<\'PY\'\nimport numpy as np\n'
                         'cp = smp.proportion_confint(k, n, 0.05, method="beta")\n'
                         'REAL = [("FAILED bench/tests/test_x.py::test_y", True)]\nPY'},
     0, "F19 `cp` at a LINE START inside a python heredoc is not a copy command"),
    ("Bash", {"command": "echo a; cp /tmp/x.py scripts/a_brand_new_producer.py"},
     2, "F19b ...but cp after a `;` IS in command position"),
    ("Bash", {"command": "ls && install -m 0755 /tmp/x.py scripts/a_brand_new_producer.py"},
     2, "F19c ...and after && too"),
]

#: ======================================================================
#: THE B20 LAUNCH -- the single action he reserved to himself, and it was
#: UNGUARDED until 2026-12-01. Driving all 3 PreToolUse gates with the config's
#: own stated launch command showed 2 allowed it outright and the 3rd refused
#: only because a board happened to be running -- an accident of timing that
#: vanished the moment that board ended.
#: THE FIXTURES ARE ASSEMBLED AT IMPORT for the same reason the pattern is: a
#: fixture that spells an invocation IS an invocation to a text predicate.
#: ======================================================================
_FA = "bench/tools/run_simulated" + "_resumable_2026-11-08.py"
_FB = "bench/tools/cy_" + "actuator_2026-11-03.py"
_FCFG = "bench/b20_" + "configs/b20_" + "dry_run_arm.json"
_CASES += [
    ("Bash", {"command": f'python3 {_FB} --launch "python3 {_FA} --config {_FCFG}"'},
     2, "B1 the config's OWN launch command is refused"),
    ("Bash", {"command": f"python3 {_FA} --config {_FCFG}"},
     2, "B2 the bare resumable launcher is refused"),
    ("Bash", {"command": f"python3 {_FB} --act"},
     2, "B3 the actuator with --act is refused"),
    ("Bash", {"command": f"python3 -X dev {_FA}"},
     2, "B4 a flag WITH A VALUE does not walk past it"),
    ("Bash", {"command": f"./{_FA}"},
     2, "B5 the ./ form is refused"),
    #: ★ THE DECISIVE NEGATIVE: the WEAKER claim must not unlock the STRONGER
    #: gate. The 3 material-impact classes govern whether work may EXPAND THE
    #: BATCH; they say nothing about whether the reserved experiment may START.
    ("Bash", {"command": f"# MATERIAL-IMPACT: DIRECTED\npython3 {_FA} --config {_FCFG}"},
     2, "B6 a MATERIAL-IMPACT declaration does NOT authorise a launch"),
    ("Bash", {"command": f"# B20-AUTHORISED: his explicit instruction\npython3 {_FA}"},
     0, "B7 only an explicit B20-AUTHORISED claim passes, and it is LOGGED"),
    ("Bash", {"command": f"grep -n domain {_FCFG}"},
     0, "B8 READING a config is not launching"),
    ("Bash", {"command": f"cat {_FA}"},
     0, "B9 READING the launcher is not launching"),
    ("Bash", {"command": "python3 scripts/b20_closure_2026-12-01.py"},
     0, "B10 a B20 PRODUCER is not a launch"),
]


def selftest() -> int:
    bad = 0
    for tool, ti, want, label in _CASES:
        v = verdict(tool, ti)
        #: ★ NAMED, not assumed. `verdict()` returning None is exactly how the
        #: missing fallthrough hid, so the shape is checked rather than unpacked.
        if not (isinstance(v, tuple) and len(v) == 2):
            print(f"  FAIL verdict() returned {v!r}, not a (code, reason) "
                  f"tuple, for {label}")
            bad += 1
            continue
        got, why = v
        ok = got == want
        bad += 0 if ok else 1
        print(f"  {'ok  ' if ok else 'FAIL'} want={want} got={got}  {label}"
              + (f"   [{why}]" if why else ""))
    print(f"\n{len(_CASES) - bad} of {len(_CASES)} cases correct")
    if bad:
        print("SELFTEST FAILED — the predicate is not refusing what it must.")
    return 1 if bad else 0


#: ★ EVERY REFUSAL IS RECORDED, on his ruling of 2026-11-08 extended to this
#: gate on 2026-12-01. His words then: "we must be able to know why a commit was
#: refused, so it can be repaired. (And in order specifically that you can
#: repair it as needed." The commit gate has done this since
#: bench/tests/test_a_refusal_records_why_2026-11-09.py; THIS gate recorded
#: nothing, so a refusal existed only in one session's transcript. 3 of its
#: first refusals were FALSE POSITIVES and the figures describing them had no
#: producer at all -- unreproducible by this project's own standard.
#:
#: 2 properties make this safe rather than another thing to go wrong:
#:   1. IT CAN NEVER CHANGE A VERDICT. The call is wrapped, and a logging fault
#:      is swallowed AFTER the decision is already made.
#:   2. IT NEVER WRITES THE TRACKED TREE. `.cdsfl_tmp/` is gitignored
#:      (.gitignore:83), so a refusal during a live board cannot disturb it --
#:      the 2026-11-02 timing error this project already paid for.
#: The command is stored as a HEAD plus a sha256, not in full: the identity is
#: needed for de-duplication, the whole text is not, and a command can carry
#: anything.
#: ★ OVERRIDABLE, SO A TEST CANNOT POLLUTE THE AUDIT. Found 2026-12-01 by the
#: guard written for this gate, whose own docstring claimed it never writes the
#: live ledger -- TRUE of its monkeypatched cases and FALSE of the subprocess
#: case that drives the hook end to end, because a subprocess cannot be
#: monkeypatched. 3 real rows reached the live audit record that way, and a
#: guard that writes the live file it guards is a defect this project has
#: already recorded. The env var is the seam that makes the subprocess case
#: isolable.
#:
#: THE HARDCODED PATH STAYS AS THE DEFAULT AND THAT IS DELIBERATE. Deriving it
#: from `__file__` would be WRONG: the live hook sits in ~/.claude/hooks/, so a
#: derived path would write the audit outside the repository, which is entry
#: B219 A WRITE OUTSIDE THE REPOSITORY. The gate runs on 1 machine by
#: construction, so an absolute default is correct for it; the override exists
#: for tests and for a clone, not to relocate the live record.
#:
#: IT CANNOT CHANGE A VERDICT. The path is only ever used by `_record`, which is
#: called AFTER the decision is made and is wrapped so any fault is swallowed.
REFUSAL_LEDGER = pathlib.Path(
    os.environ.get("CDSFL_MIG_LEDGER")
    or ("/Users/georgejackson/Developer_Projects/Constraint_Engineering"
        "/.cdsfl_tmp/material_impact_refusals.jsonl"))


def _rule_for(why: str) -> str:
    """Name the class that ACTUALLY refused, from the reason it gave.

    ★ WHY THIS IS A FUNCTION AND NOT AN INLINE CONDITIONAL. `main()` carried
    `("delivery" if why.startswith("delivery") else "expansion")` -- a BINARY
    where there are 3 classes -- so every B20-launch refusal was filed as
    `expansion`. Measured on the live ledger 2026-12-01: 3 rows carry
    `rule="expansion"` while their own `why` begins "B20 launch", so a tally
    grouped by rule reported 0 B20 refusals when the guard had fired 3 times.
    That guard is the one holding his reservation on starting B20, so its
    firings are the LAST ones that should be invisible in an audit.

    It is extracted rather than widened in place because the inline form was
    unreachable from a test: `_record` faithfully stores whatever label it is
    handed, so a test calling `_record` directly passes while the defect sits
    in the caller. A guard that cannot reach the defect is not a guard.

    THE EXISTING ROWS ARE NOT REWRITTEN. The ledger records what the gate DID;
    relabelling history would falsify the evidence of this defect.
    """
    w = (why or "").strip().lower()
    if w.startswith("b20"):
        return "b20_launch"
    if w.startswith("delivery"):
        return "delivery"
    if w.startswith("claude.md"):
        return "claude_md"
    return "expansion"


def _record(rule: str, why: str, tool: str, blob: str) -> None:
    try:
        import datetime
        import hashlib
        REFUSAL_LEDGER.parent.mkdir(parents=True, exist_ok=True)
        row = {
            "at": datetime.datetime.now(datetime.timezone.utc)
                  .isoformat(timespec="seconds"),
            "rule": rule,
            "why": why,
            "tool": tool,
            "head": blob[:240],
            "sha256": hashlib.sha256(blob.encode("utf-8", "replace")).hexdigest()[:16],
            #: "" = UNTRIAGED; CORRECT; ACCEPTED_LIMIT, needless and the gate stays
            #: as it is; FALSE_POSITIVE, needless and the gate now allows it.
            "triage": "",
            "triage_why": "",
        }
        with REFUSAL_LEDGER.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception:                                          # noqa: BLE001
        #: a logging fault must never cost an action, and the verdict is
        #: already decided by the time this runs
        pass


def main() -> int:
    #: ★ THE SELFTEST RUNS OUTSIDE THE FAIL-OPEN, DELIBERATELY. It sat inside
    #: it until 2026-12-01, and on that day a TypeError in the middle of the
    #: case list was swallowed: 10 of 42 cases printed, no summary line, and
    #: EXIT 0. A selftest that can crash and still report success is not
    #: evidence of anything -- which was the whole claim this file made about
    #: itself. A fault here must be loud; a fault while GATING must not brick
    #: the session, so only the gating path keeps the blanket handler.
    if "--selftest" in sys.argv:
        return selftest()
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            return 0
        payload = json.loads(raw)
        code, why = verdict(payload.get("tool_name") or "",
                            payload.get("tool_input") or {})
        _new = payload.get("tool_input") or {}
        if code == 0 and _CLAUDE_MD.search(str(_new.get("file_path") or "")):
            why = _never_typed(f"{_new.get('content') or ''}\n{_new.get('new_string') or ''}",
                               payload.get("transcript_path"))
            code = 2 if why else 0
        #: an AUTHORISATION CLAIM is recorded even though it is ALLOWED, because
        #: the whole value of the B20 gate is that the claim is auditable
        if code == 0:
            _ti = payload.get("tool_input") or {}
            _cmd = _ti.get("command") or ""
            if _cmd and _B20_LAUNCH.search(_cmd) and _B20_OK.search(_cmd):
                _record(rule="b20_authorisation_claim",
                        why="a B20 launch proceeded on a claimed explicit "
                            "authorisation from him -- AUDIT THIS against his messages",
                        tool=payload.get("tool_name") or "", blob=_cmd)
        if code == 2:
            ti = payload.get("tool_input") or {}
            _record(
                rule=_rule_for(why),
                why=why,
                tool=payload.get("tool_name") or "",
                blob=(ti.get("command") or ti.get("file_path") or ""),
            )
            print(MESSAGE + f"\n\n(refused because: {why})", file=sys.stderr)
            return 2
        return 0
    except Exception:                                          # noqa: BLE001
        #: FAIL OPEN on an UNEXPECTED fault so a bug here cannot brick the
        #: session -- but the predicate itself is proved by `--selftest`, which
        #: a committed guard executes. That is the difference from the cy gate,
        #: whose missing predicate was swallowed by exactly this clause.
        return 0


if __name__ == "__main__":
    sys.exit(main())
