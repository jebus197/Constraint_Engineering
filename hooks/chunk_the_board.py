#!/usr/bin/env python3
"""REFUSE a monolithic full-suite or full-board run, and name the chunked route.

★ WHY A GATE AND NOT A RULE. His instruction, 2026-11-30, verbatim:
*"Perhaps you need to mechanise this like cy so you don't keep forgetting?"*
He had by then asked for board chunking 4 times:
  - "This 'chunking' could have save multiple board runs in the past, correct?"
  - "You only fix the chunk that fails, rather than run through a fresh board
     run on every failure?"
  - "Are you still using 'chunking' on the board, so not every board failure
     requires a full rerun?"
  - "Also have you chunked the board(for the same reasons) as we previously
     agreed?"
and the answer was no every time. His own ruling on this exact failure mode,
from `no-word-numbers`: *"The failure was never the absence of a rule or a
checker; it was never running the checker."* And the project's own instruction
file: an instruction protects against DRIFT and does NOT protect against
NON-USE; what changed behaviour was a GATE.

★ WHAT IT COSTS WITHOUT THIS, measured on the project's own ledger. Producer
`scripts/what_the_commit_gate_actually_costs_over_time_2026-11-08.py` over 148
determinate rows, RE-MEASURED 2026-12-01: the gate REFUSES 82 of 151 =
0.543046, Wilson [0.463509, 0.620448]. Landing 1 batch therefore costs
1/(1-p) = 151/69 = 2.188406 boards in expectation, at a mean board of
2538.139073 s -- 92.57 min per landed batch.
★ THIS FIGURE GOES STALE BY CONSTRUCTION and must be re-derived, never copied.
The ledger `.cdsfl_tmp/precommit_durations.jsonl` is UNVERSIONED and gains a row
per board. The 2 copies of it in this file disagreed on 2026-12-01 -- the
docstring said "82 of 148" and MESSAGE said "82 of 150", sharing one interval
that was right for neither -- and the repository's own
`scripts/wilson_interval_consistency.py` caught it as the single count/interval
disagreement in 4370 files. Both of my own rules were broken at once: a measured
rate travels with its script, and never type an interval. On 2026-11-30 alone 2 monolithic boards were run back to back
for 1:48:29 and about 25 minutes, both discarded.

★ WHAT IT REFUSES, AND WHAT IT DELIBERATELY DOES NOT.
REFUSED: a `pytest` invocation naming `bench/tests` as a DIRECTORY with no
chunk selector -- the full-suite monolith.
NOT REFUSED: a run naming specific test FILES. That is the ordinary fix-verify
loop and is already cheap; refusing it would make this gate the obstacle rather
than the remedy.
NOT REFUSED: anything with `CDSFL_CHUNK` in the environment or command, since
that IS the chunked route.
NOT REFUSED: `hooks/pre-commit`'s own internal board. That hook is invoked by
git, not through this tool, so it never reaches here -- which is correct,
because git calls that hook itself.
NOT REFUSED: a deliberate override. `CDSFL_MONOLITHIC_OK=1` in the command
passes, because a final single verification pass before a commit is a real need
and a gate with no stated escape gets switched off whole.

★ AND SINCE 2026-12-23 IT ASKS WHOSE WORD A RUN STARTS ON. A whole board or a full
suite needs his own words, quoted in the command: see HIS WORD FIRST, below.

★ IT FAILS OPEN. Any internal error exits 0 and blocks nothing. A gate that
crashes into a refusal would stop all work for a defect in itself, which is the
shape of `an instrument's remedy can destroy work`. 1 exception, deliberate: words
that cannot be checked are not his, so that question alone fails closed.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

#: A pytest invocation naming the suite DIRECTORY rather than files.
_DIR_SUITE = re.compile(r"pytest\b[^|;&]*\bbench/tests/?(?:\s|$|\")")
#: Specific files are fine: `bench/tests/test_foo.py`.
_NAMES_FILES = re.compile(r"bench/tests/test_[A-Za-z0-9_.\-]+\.py")
#: What an option leaves OUT is not what the run is pointed at.
_LEFT_OUT = re.compile(r"--(?:ignore-glob|ignore|deselect)(?:=|\s+)\S+")
#: pytest as the command itself, whatever starts it.
_PYTEST = re.compile(
    r"\s*\(?\s*(?:\w+=\S*\s+|(?:env|nohup|time|nice|caffeinate|exec|command|g?timeout)\s+"
    r"|-\w+\s+|\d+\w?\s+)*(?:\S*python[\d.]*\s+(?:-\S+\s+)*?-m\s+)?(?:\S*/)?"
    r"(?:pytest|py\.test)(?=[\s)]|$)")
_CD = re.compile(r"\s*\(?\s*(?:cd|pushd)\s+(\S+)")
#: The chunked route, in either the command or an inline env assignment.
_CHUNKED = re.compile(r"CDSFL_CHUNK|chunked_suite_2026-11-30|chunked_board_2026-11-30")
_OVERRIDE = re.compile(r"CDSFL_MONOLITHIC_OK\s*=\s*1")

# ---- THE cy PAUSE RULE, tested in scratchpad/cy_build before landing ----

#: a chunked runner being launched
_CHUNKED_RUN = re.compile(r"\b(?:chunked_suite_2026-11-30|chunked_board_2026-11-30)\.py")
#: ★ NO WHITESPACE AFTER THE `=`, AND THE P-PASS IS WHY. The first version was
#: `CDSFL_CHUNK_STOP_ON_FAIL\s*=\s*[^0\s]`, and on
#:   `CDSFL_CHUNK_STOP_ON_FAIL= python3 scripts/chunked_suite_2026-11-30.py`
#: the `\s*` after the `=` consumed the space and `[^0\s]` matched the `p` of
#: `python3` -- so an EMPTY value read as a set flag and the gate allowed a
#: sweep. A shell assignment never has a space after `=`, so permitting one let
#: the pattern adopt the next token as its value. Same class as the recorded
#: `frx` suffix defect: a pattern matching more than intended.
_STOP_ON_FAIL = re.compile(r"CDSFL_CHUNK_STOP_ON_FAIL=(\S*)")
#: ★ THE FALSY SET IS SHARED WITH THE RUNNER BY CONSTRUCTION, AND AS OF
#: 2026-12-01 THE 2 AGREE. This note previously recorded the runner as WRONG --
#: its test was `bool(os.environ.get("CDSFL_CHUNK_STOP_ON_FAIL", "").strip())`,
#: which returned True for "0", "00", "false", "no" and "off", so writing =0 to
#: DISABLE the pause ENABLED it and the gate and runner disagreed on "0". THAT
#: HAS BEEN FIXED AND THE OLD TEXT IS LEFT NAMED HERE DELIBERATELY, because a
#: reader who remembers the disagreement needs to see that it closed. The runner
#: now reads `os.environ.get(..., "1").strip().lower() not in CY_FALSY`, so its
#: DEFAULT IS TO PAUSE and its falsy set is this one. RE-MEASURED BY DRIVING
#: BOTH: 8 command forms, gate verdict compared against the runner's real pause
#: outcome, 0 mismatches, and the 2 tuples compare equal. That is
#: `a preflight must match its gate` and `execute-do-not-grep` together.
FALSY = ("", "0", "00", "false", "no", "off", "none")


def _flag_disabled(cmd: str) -> bool:
    """True ONLY when the command explicitly sets the pause flag to a falsy
    value. An ABSENT flag is not disabled: the runner's default pauses. The
    name must match EXACTLY, so CDSFL_CHUNK_STOP_ON_FAILURE=0 is a different
    variable and must not satisfy this -- the recorded `frx` prefix lesson."""
    m = re.search(r"CDSFL_CHUNK_STOP_ON_FAIL=(\S*)(?=\s|$)", cmd)
    if m is None:
        return False
    return m.group(1).strip().lower() in FALSY


def _flag_enabled(cmd: str) -> bool:
    m = _STOP_ON_FAIL.search(cmd)
    return bool(m) and m.group(1).strip().lower() not in FALSY
#: a deliberate full sweep
_SWEEP_OK = re.compile(r"CDSFL_SWEEP_OK=1(?:\s|$)")
#: --only / --resume-from already scope the run to a repair, which IS the
#: resume half of cy; such a run must not be forced to stop at its own target.
#: --list and --help RUN NOTHING, so forcing a pause flag on them would make the
#: gate the obstacle rather than the remedy -- and that is the B214 trap, where
#: `answer_help` made every flag of chunked_board_2026-11-30.py unreachable.
#: ★ A RESUME IS A SWEEP FROM N, SO IT NO LONGER EXEMPTS. This pattern listed
#: `--resume-from` and `CDSFL_CHUNK_START=`, but both run from the given chunk
#: to the LAST one, so a run exempted on that basis never pauses at the next
#: failure. Found by the `cc2` seat, round `cy_and_gates_2026-12-01`, CLAIM 1,
#: which also noted that the runner's own pause message advised a BARE
#: `CDSFL_CHUNK_START=` -- the advice created the hole.
#: `--only` and `CDSFL_CHUNK_ONLY` still exempt, because they run exactly the
#: chunks named and cannot continue past them. `--list` and `--help` run nothing.
_SCOPED = re.compile(r"--only\b|--list\b|--help\b|CDSFL_CHUNK_ONLY=")
#: ★ THE BOARD RUNNER SETS THE PAUSE FLAG ITSELF, so gating it was a self-
#: contradiction: this gate REFUSED bare
#: `python3 scripts/chunked_board_2026-11-30.py` while its own CY_MESSAGE
#: RECOMMENDS that exact command on the line "# already sets it itself".
#: Demonstrated live on 2026-12-01: the gate refused a command whose refusal
#: text recommends it. Found by the `fable` seat, round
#: `cy_and_gates_2026-12-01`, D2, which measured 4 of 17 legitimate commands
#: refused, Wilson [0.096, 0.473].
#: THE ALLOWANCE IS NOT TAKEN ON TRUST: `test_cy_is_mechanical_2026-12-01.py`
#: asserts that chunked_board_2026-11-30.py really does set
#: CDSFL_CHUNK_STOP_ON_FAIL, so if that ever stops being true this allowance
#: goes red rather than silently permitting a sweep.
_SELF_PAUSING = re.compile(r"chunked_board_2026-11-30\.py")

CY_MESSAGE = """REFUSED by the cy pause rule: this command EXPLICITLY DISABLES the
pause, setting CDSFL_CHUNK_STOP_ON_FAIL to a falsy value with no deliberate-sweep
marker beside it, so it would sweep every chunk recording failures instead of
PAUSING at the first one.

A FLAGLESS LAUNCH IS NOT REFUSED, AND THIS MESSAGE USED TO SAY IT WAS. The
runner's default is "1", so a bare launch ALREADY pauses and refusing it would
refuse the right thing. The only trigger is an explicit disable. Re-measured by
execution 2026-12-01 across 8 command forms: 0 mismatches between this gate's
verdict and the runner's real pause behaviour.

HIS INSTRUCTION, 2026-12-01, having given it 4 times already:
  "when an issue is detected, pause at that chunk, repair the issue, and then
   resume from that chunk"

MEASURED COST OF THE SWEEP, on the run that caused this gate to exist:
  a harness patched bench/ticket_store.py in place and died before restoring it,
  so chunks 41 to 53 -- 13 chunks, 4045.9 s = 67.4 min = 0.373486 of all chunk
  time -- were measured against INJECTED CODE. Stopping at the first failure
  would have caught it at chunk 23. Total compute is IDENTICAL either way
  (SymPy: C*(R + 84) both protocols, difference 0); what the sweep loses is
  correctness downstream of a failure.

DO THIS INSTEAD, under a line that quotes his words -- simply drop the assignment:
  python3 scripts/chunked_suite_2026-11-30.py          # pauses by DEFAULT, no flag needed
  python3 scripts/chunked_board_2026-11-30.py          # already sets it itself
  CDSFL_CHUNK_STOP_ON_FAIL=1 python3 scripts/chunked_suite_2026-11-30.py   # explicit, same effect

NOT REFUSED:
  a run scoped to EXACTLY the chunks named -- --only N or CDSFL_CHUNK_ONLY --
  because it cannot continue past them. `--list` and `--help` run nothing, and
  scripts/chunked_board_2026-11-30.py sets the pause flag itself.

  A RESUME IS NOT SCOPED AND IS NOT EXEMPT. --resume-from and CDSFL_CHUNK_START
  run from the given chunk to the LAST one, so they sweep. This message used to
  list them as exempt while the gate allowed them; the `cc2` seat found it on
  2026-12-01, and the runner's own pause advice had the same hole.

IF YOU GENUINELY WANT A FULL SWEEP, say so deliberately:
  CDSFL_SWEEP_OK=1 CDSFL_CHUNK=12 python3 scripts/chunked_suite_2026-11-30.py
"""


def _is_a_launch(cmd: str, script=_CHUNKED_RUN) -> bool:
    """Is a chunked runner (or `script`) being LAUNCHED, or merely NAMED?

    ★ THE OVER-MATCH THAT HAPPENED, 2026-12-01 06:27, within a minute of this
    gate going live. It refused
        python3 -c "importlib ... spec_from_file_location('_q',
                    'scripts/chunked_suite_2026-11-30.py') ..."
    which IMPORTS the runner to read its constants and launches nothing. The
    original predicate searched for the filename ANYWHERE in the command, so a
    mention counted as a launch. That is `a substring is not a call`, and it is
    the 4th over-matching instrument of the night.

    THE DISCRIMINATOR: the script must appear as a positional ARGUMENT to a
    python interpreter -- the token before it, skipping interpreter flags, must
    be a `python`/`python3` executable. A path inside a -c program, a heredoc,
    an echo or a quoted string is not a launch.
    NOT WEAKENED: every real launch form is still caught, including
    `nohup env VAR=1 python3 scripts/...py` and `/usr/bin/time -l python3 ...`.
    """
    #: Python flags that CONSUME the next token. Without these the backward walk
    #: stops on a flag's ARGUMENT -- `python3 -W ignore <runner>` stopped on
    #: `ignore` and `python3 -X dev <runner>` on `dev`, so both read as "not a
    #: launch" and swept unpaused. Found by the `cc2` seat, round
    #: `cy_and_gates_2026-12-01`, CLAIM 1.
    _VALUE_FLAGS = ("-W", "-X", "--check-hash-based-pycs")
    toks = cmd.replace('"', " ").replace("'", " ").split()
    for i, t in enumerate(toks):
        if not script.search(t):
            continue
        #: walk back over interpreter flags AND the values they consume
        j = i - 1
        while j >= 0:
            if toks[j].startswith("-"):
                j -= 1
                continue
            #: a bare word is skipped ONLY when the token before it is a flag
            #: that takes a value; otherwise it is a real argument and this is
            #: not an interpreter invocation of the script
            if j - 1 >= 0 and toks[j - 1] in _VALUE_FLAGS:
                j -= 2
                continue
            break
        if j >= 0 and re.search(r"(^|/)python[0-9.]*$", toks[j]):
            #: ★ `-m` AND `-c` BETWEEN THE INTERPRETER AND THE PATH MEAN IT IS
            #: NOT A LAUNCH OF THAT PATH. `python3 -m ruff check <runner>` lints
            #: the file; `python3 -c "...<runner>..."` imports it. Refusing
            #: either would make this gate the obstacle rather than the remedy,
            #: and the value-flag skip above would otherwise reach `python3`
            #: through `-m ruff check` and call it a launch.
            between = toks[j + 1:i]
            if "-c" not in between and "-m" not in between:
                return True
    return False


def cy_verdict(cmd: str) -> int:
    """0 = allow, 2 = refuse the launch. Any uncertainty ALLOWS: fails OPEN.

    ★ THIS FUNCTION WAS MISSING ON ITS FIRST INSTALL, 2026-12-01 06:26, and the
    failure was SILENT. The installer lifted the tested predicate out of
    scratchpad/cy_build/cy_rule.py by taking everything BEFORE its `MESSAGE`
    string -- but `def verdict` sits AFTER that string in the source, so the
    helpers (_flag_enabled, _CHUNKED_RUN, FALSY) all landed and the function
    using them did not. `main()` then called an undefined name, raised
    NameError, and the hook's own fail-open handler returned 0.
    SO THE GATE WAS INSTALLED, REPORTED INSTALLED, AND REFUSED NOTHING.
    Fail-open is correct safety behaviour and it makes a broken gate invisible;
    only the installer's explicit P-pass assertion -- that the gate must refuse
    the exact 2026-12-01 command -- caught it. That assertion is the reason this
    was found in 1 minute instead of at the next sweep.
    """
    if not cmd:
        return 0
    if not _is_a_launch(cmd):
        return 0
    #: INVERTED 2026-12-01 WITH THE RUNNER'S DEFAULT. Until then this refused
    #: a launch that had not NAMED the flag, because the runner's default was
    #: to sweep. The runner now PAUSES by default, so a flagless launch is
    #: already correct and refusing it would refuse the right thing. What is
    #: still worth refusing is an EXPLICIT disabling of the pause with no
    #: deliberate-sweep marker beside it. 5 of this gate's 8 former refusal
    #: cases are safe by default now; the 3 that remain are the explicit
    #: disables. NOT A WEAKENING: the protection moved from the gate into the
    #: default, and the default binds callers the gate cannot see.
    if _SWEEP_OK.search(cmd) or _SCOPED.search(cmd) or _SELF_PAUSING.search(cmd):
        return 0
    if _flag_disabled(cmd):
        return 2
    return 0


MESSAGE = """REFUSED by chunk_the_board: this runs `bench/tests` as a WHOLE in one
pytest process, so a single failure costs the entire run again.

  measured 2026-12-01, re-derive before quoting: the commit gate refuses
  82 of 151 determinate recorded boards = 0.543046, Wilson
  [0.463509, 0.620448], so landing 1 batch costs 1/(1-p) = 151/69 = 2.188406
  boards in expectation -- 92.57 min at the mean board of 2538.139073 s. On
  2026-11-30 two monolithic boards ran back to back for 1:48:29 and 25 min,
  both discarded.

HIS INSTRUCTION, 2026-11-30, asked 4 times before it was mechanised:
  "We are wasting months rerunning both the board and the suite on each small
   failure, when chunking, pausing on a failure and then resuming the failing
   chunk (similar to cy protocol) would save us a huge amount of time."

DO THIS INSTEAD, under a line that quotes his words (# BOARD-AGREED or # SUITE-AGREED):
  the BOARD, chunked, pausing on the first failing chunk:
      python3 scripts/chunked_board_2026-11-30.py
  re-check only the chunk you just fixed:
      python3 scripts/chunked_board_2026-11-30.py --only <index>
  carry on after a fix (never back to chunk 1; the earlier chunks come last):
      python3 scripts/chunked_board_2026-11-30.py --resume-from auto
  the FULL SUITE, chunked and recordable:
      python3 scripts/chunked_suite_2026-11-30.py

  a run of SPECIFIC FILES is not refused and never was:
      python3 -m pytest bench/tests/test_one_thing.py bench/tests/test_another.py

IF YOU GENUINELY NEED THE MONOLITH -- the single final verification pass before
a commit is the real case -- say so deliberately:
      CDSFL_MONOLITHIC_OK=1 python3 -m pytest bench/tests/ -q --netguard-strict
"""


# ---- HIS WORD FIRST ----------------------------------------------------------
#: ★ A BOARD OR A FULL SUITE STARTS ONLY ON HIS OWN WORDS. Added 2026-12-23: fix-list
#: item 22, and clause 3 of `board-is-not-the-suite`. His rulings are quoted in ASK.
#: Until then they stood in 2 notes and nothing asked him: both chunked runners started
#: for anyone.
#:
#: THE WORDS MUST STAND IN A MESSAGE HE TYPED. The session's own record marks those
#: (`origin.kind` is "human", at rest or mid-turn) and never marks a notice, a hook, a
#: compaction summary or this assistant that way, so the bounded party does not control
#: the input. 2 tokens: permission for a board never starts a suite, nor the reverse.
#:
#: 1 PERMISSION IS 1 GREEN RESULT. Once a run of that kind has ended green, words sent
#: before it are spent. A paused or red run carries on under the same words.
#:
#: WHAT IT CANNOT SEE: whether the words were about THIS run (they stand in the command,
#: for him to read), a script file that starts one, and the commit check's own step up to
#: the whole board when its ladder crashes.
REPO = pathlib.Path.home() / "Developer_Projects" / "Constraint_Engineering"
_RESULT = {"BOARD": ".cdsfl_tmp/board_record.json", "SUITE": "resources/suite_record.json"}
_AGREED = re.compile(r'^[ \t]*(?:#+[ \t]*)?(BOARD|SUITE)-AGREED:[ \t]*"([^"\n]+)"', re.M)
#: The same floor as CLAUDE-MD-AGREED. A shorter message counts when quoted whole.
_ENOUGH = 24
#: `hooks/pre-commit` runs the whole board when either is set.
_WHOLE_BOARD_COMMIT = re.compile(r"\bCDSFL_(?:MILESTONE_GATE=1\b|SKIP_LADDER=[^\s'\"])")
#: Scripts that run the whole suite unless told which part of it.
_SUITE_BY_NAME = re.compile(
    r"\b(?:fresh_clone_suite|sandbox_survives_the_suite|dev_board)_[\w-]+\.py")
_PART_OF_IT = re.compile(r"--(?:only|list|help|subset)\b|CDSFL_CHUNK_ONLY=[^\s'\"]"
                         r"|bench/tests/test_")

ASK = """REFUSED: this starts {what}, and that takes his own words: {why}.

HIS RULINGS, verbatim:
  2026-12-10, on the board: "You shouldn't run it without my express consent, and until
  all fixes are in and applied."
  2026-12-09, on the full suite: "A full suite run can only be launched on my express
  instruction and/or agreement."

IF HE HAS SAID IT, quote him on a line of its own above the command, exactly as he typed
it, {n} characters or more (or the whole of a shorter message):
    # {kind}-AGREED: "<his words>"
1 permission is 1 green result. A paused run carries on under the same words.

IF HE HAS NOT, ask him. Do not look for a way round.

NO WORDS NEEDED: test files named 1 by 1 with pytest, 1 chunk with --only, --list, --help.
"""


def _whole_suite(segments: list) -> set:
    """The commands that would have 1 pytest collect all of bench/tests.

    By what pytest is pointed at. By spelling, `pytest` alone, `pytest bench`,
    `cd bench && pytest tests/` and `--ignore=` with 1 file all passed until 2026-12-23
    (the 4 forms seat `cc2` found, and 8 more).
    """
    def holds_it(at: str) -> bool:
        folder = (here / at.strip("'\"()")).resolve()
        if folder.name in ("*", "*.py", "test_*", "test_*.py"):
            folder = folder.parent
        return REPO.is_relative_to(folder) or any(
            p.parts[-2:] == ("bench", "tests") and p.is_dir()
            for p in (folder, folder / "tests", folder / "bench/tests"))

    here, found = pathlib.Path.cwd(), set()
    for seg in segments:
        moved = _CD.match(seg)
        if moved:
            here = here / pathlib.Path(moved[1].strip("'\"()")).expanduser()
        kept = _LEFT_OUT.sub("", seg)
        run = _PYTEST.match(kept)
        if _DIR_SUITE.search(kept):
            whole = not _NAMES_FILES.search(re.sub(r"\s#.*", "", kept))     # not in a comment
        elif run and not re.search(r"--(?:version|help)\b", kept):
            words = re.sub(r"\$\([^)]*\)?|`[^`]*`?", "$", kept[run.end():])
            words = re.split(r"\s\d?>|\s<|\s#", words)[0].split()
            at = [w for w in words if not w.startswith("-")
                  and (w == "." or "/" in w or ".py" in w or "$" in w or (here / w).is_dir())]
            whole = any(map(holds_it, at or ["."]))
        else:
            whole = False
        if whole:
            found.add(seg)
    return found


def _would_start(segments: list, whole: set) -> set:
    """Which whole runs these commands would start: "BOARD", "SUITE", both or neither."""
    kinds = set()
    for seg in segments:
        if _WHOLE_BOARD_COMMIT.search(seg):
            kinds.add("BOARD")
        elif _PART_OF_IT.search(re.sub(r"\s#.*", "", seg)):               # not in a comment
            continue
        elif (seg in whole or _DIR_SUITE.search(seg) or "--with-suite" in seg
              or _is_a_launch(seg, _SUITE_BY_NAME)):
            kinds.add("SUITE")
        elif _is_a_launch(seg):
            listed = "chunked_board" in seg or "CDSFL_CHUNK_FILES=" in seg
            kinds.add("BOARD" if listed else "SUITE")
    return kinds


def _typed_by_him(row: dict) -> str:
    """The text of a session-record row that HE typed, else ""."""
    queued = row.get("attachment") or {}
    said = queued if queued.get("type") == "queued_command" else row
    origin = said.get("origin")
    if not isinstance(origin, dict) or origin.get("kind") != "human":
        return ""
    body = queued.get("prompt") if said is queued else (row.get("message") or {}).get("content")
    if isinstance(body, list):
        body = " ".join(b.get("text") or "" for b in body if isinstance(b, dict))
    return " ".join(str(body or "").split())


def _not_his_word(kind: str, cmd: str, transcript) -> str:
    """Why this run may not start, or "" when he asked for it. FAILS CLOSED."""
    said = [" ".join(q.split()) for k, q in _AGREED.findall(cmd) if k == kind]
    if not said:
        return f"the command quotes none for a {kind.lower()}"
    try:
        when = ""
        with open(transcript, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if '"human"' not in line:
                    continue
                try:
                    row = json.loads(line)
                except ValueError:                 # the last line may still be being written
                    continue
                text = _typed_by_him(row)
                if text == said[0] or (len(said[0]) >= _ENOUGH and said[0] in text):
                    when = str(row["timestamp"])
        if not when:
            return "the words quoted are in no message he typed in this session"
        result = REPO / _RESULT[kind]
        if result.is_file():
            last = json.loads(result.read_text(encoding="utf-8"))
            #: both stamps are UTC, so the first 19 characters compare as time does
            if last["exit_code"] == 0 and last["passed"] and last["when"][:19] >= when[:19]:
                return (f"the ones quoted are of {when[:16]} UTC, and the green {kind.lower()} "
                        f"of {last['when'][:16]} UTC used them")
    except Exception as exc:                                   # noqa: BLE001
        return f"the ones quoted could not be checked ({type(exc).__name__}: {exc})"
    return ""


#: ★ JUDGE THE TEXT THAT RUNS, NOT THE TEXT THAT IS WRITTEN. Added 2026-12-15,
#: panel round `joint_the_batch_and_the_heredoc_class_2026-12-15`, seat `fable`.
#:
#: WHAT HAPPENED. Every pattern in this file was searched over the RAW command,
#: so a string that merely sat in a heredoc body, a quoted argument or a Python
#: literal counted as a launch. MEASURED on the record rather than supposed, by
#: `scripts/what_the_chunk_gate_refuses_on_the_record_2026-12-15.py --old <the
#: 2026-12-14 hook>` over the 5 session transcripts dated 2026-12-07 or later:
#: 4698 distinct Bash calls, 1685 with a recognised heredoc, 7 refusals -- and
#: in 0 of the 7 was the matched text in command position (Wilson [0.000000,
#: 0.354330], closed form and statsmodels agreeing to 5.6e-17; a census of that
#: window, so the interval bounds the NEXT refusal and not these 7). 4 sat in a
#: Python program on standard input, 2 in a Python program written by `cat >`
#: and run by the same call, 1 in the quoted pattern of a `pgrep -f`. This rule
#: refuses 0 of the 4698 and the window holds NO real monolith launch, so what
#: it must still refuse is evidenced by constructed arms only -- 17 of them, in
#: `bench/tests/test_the_board_and_suite_are_chunked_2026-11-30.py`.
#: ★ WHAT THE FALSE REFUSAL COST, ON THE RECORD. 2026-12-14T23:58:24 was refused
#: for a string in its body; 18 s later the same program was re-issued with its
#: first line reading "path assembled at runtime". A gate that refuses text
#: teaches its user to hide text from it. RE-RUN THE PRODUCER BEFORE QUOTING:
#: the transcripts grow with every turn.
#:
#: THE RULE IS THE SIBLING GATE'S, AND IT IS IMPORTED RATHER THAN RETYPED.
#: `hooks/bash_heavy_budget.py` already answers "who consumes this heredoc body"
#: (`_split_heredocs`, `_executor`) and "which command does this Python program
#: start" (`_python_program_is_heavy`). 3 hooks had 3 different heredoc regexes
#: on 2026-12-15, which is how 1 question came to have 2 opposite wrong answers
#: in 1 session. So:
#:   * a body whose consumer WRITES or READS it (`cat > f <<EOF`, `python3
#:     tool.py <<EOF`) is DATA and is dropped;
#:   * a body handed to a shell (`bash <<EOF`, `cat <<EOF | sh`) is a shell
#:     program and is judged by this same rule, recursively;
#:   * a body handed to `python3 -`, or the argument of `python3 -c`, is a
#:     Python program: only the command a process-starting call SPELLS is
#:     judged, so a fixture string or a docstring is not a launch;
#:   * a segment that begins with a pure reader (`pgrep -f "pytest ..."`) is
#:     dropped, because diagnosing a board must never be refused BY this gate --
#:     the sibling's defect (7), one hook along.
#:
#: ★ IT REFUSES MORE AS WELL AS LESS, AND THAT HALF IS NOT AN ACCIDENT. Reduced
#: to the command it spells, `subprocess.run([sys.executable, '-m', 'pytest',
#: 'bench/tests'])` IS a monolith; the raw pattern missed it whenever the path
#: was single-quoted, because `_DIR_SUITE` ends on whitespace or a double quote.
#:
#: ★ A FAILURE HERE FALLS BACK TO THE RAW RULE, NEVER TO SILENCE. If the sibling
#: cannot be imported, or renames what this reads, `_executed()` returns the
#: raw command and every verdict is exactly what it was on 2026-12-14: the gate
#: over-refuses visibly rather than going blind. This file's own docstring
#: records the alternative -- "THE GATE WAS INSTALLED, REPORTED INSTALLED, AND
#: REFUSED NOTHING" -- and
#: `bench/tests/test_the_board_and_suite_are_chunked_2026-11-30.py` goes red if
#: the receiver-aware path stops being the live one, and
#: `scripts/the_chunk_gate_receiver_mutations_2026-12-15.py` shows that it does:
#: 9 of 9 mutants, each undoing 1 part of this rule on the loaded module.

#: A command that can only READ or STOP: it never executes its arguments, so a
#: heavy name among them is a pattern or a path. DELIBERATELY NARROWER than the
#: sibling's `_NOT_A_RUN`, which lists `env` and `command`: both of those RUN
#: what follows them, and borrowing that list would turn
#: `env PYTHONPATH=. python3 -m pytest bench/tests/` from refused into allowed.
_READER = re.compile(
    r"^\s*(?:\w+=)?[\"']?(?:\$\(|`)?\s*"
    r"(?:grep|rg|ag|pgrep|pkill|kill|killall|ps|lsof|echo|printf|cat|head|tail"
    r"|less|more|wc|sed|awk|cut|sort|uniq|ls|stat|file|basename|dirname"
    r"|realpath|shasum|md5|diff|which"
    r"|git\s+(?:log|grep|show|diff|status|blame|ls-files|rev-parse))\b")
#: ...UNLESS ITS ARGUMENTS CARRY A SUBSTITUTION. `echo "$(python3 -m pytest
#: bench/tests/)"` begins with a reader and runs a monolith, so a segment is
#: dropped only when nothing after the reader's own name can start a command.
_SUBSTITUTION = re.compile(r"\$\(|`|[<>]\(")
_SHELL_WORD = re.compile(r"^(?:[\w.~$/-]*/)?(?:bash|sh|zsh|dash)$")
#: the cheapest necessary condition for any refusal below; without one of these
#: substrings no pattern in this file can match, so nothing is imported or parsed
_COULD_MATTER = ("pytest", "chunked_", "CDSFL_MILESTONE_GATE", "CDSFL_SKIP_LADDER",
                 "--with-suite", "fresh_clone_suite", "sandbox_survives", "dev_board")


def _sibling():
    """`hooks/bash_heavy_budget.py`, loaded from beside this file. Cached."""
    if not hasattr(_sibling, "mod"):
        import importlib.util
        import pathlib
        p = pathlib.Path(__file__).resolve().parent / "bash_heavy_budget.py"
        spec = importlib.util.spec_from_file_location("_bhb_for_chunk_the_board", p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _sibling.mod = m
    return _sibling.mod


def _shell_c_program(seg: str):
    """The program text of `bash -c '<program>'`, or None."""
    import shlex
    try:
        toks = shlex.split(seg, posix=True)
    except Exception:                                      # noqa: BLE001
        return None
    for i, t in enumerate(toks):
        if _SHELL_WORD.match(t):
            for j in range(i + 1, len(toks) - 1):
                if toks[j] == "-c":
                    return toks[j + 1]
                if not toks[j].startswith("-"):
                    return None
            return None
    return None


def _python_spawns(source: str, bhb) -> list:
    """The command texts a Python PROGRAM hands to a process-starting call.

    The sibling's own reader is driven rather than copied: its judge is
    replaced, for this call only, by one that records the text and answers
    False, so the walk visits every call instead of stopping at the first heavy
    one. A body the sibling cannot parse arrives here whole, and so does one
    that calls `pytest.main` in-process -- both are then judged as raw text
    with their quotes opened, which is the old behaviour for exactly those 2
    cases and the conservative direction for a gate that refuses.
    """
    seen: list = []

    def record(text, _depth=0):
        #: `$`: the call may hand over more than its text shows, a file in a variable
        seen.append(text + " $")
        return False

    real = bhb._is_heavy_command
    bhb._is_heavy_command = record
    try:
        in_process = bhb._python_program_is_heavy(source)
    finally:
        bhb._is_heavy_command = real
    if in_process:
        seen.append(re.sub(r"[\"'\[\](),]", " ", source))
    return seen


def _executed_segments(cmd: str, bhb, depth: int = 0) -> list:
    """Every piece of `cmd` that would be RUN AS A COMMAND, readers excluded."""
    #: a backslash-newline continues a command, and the splitter below breaks on
    #: every newline; joined first so `pytest \<newline>bench/tests/` stays 1
    cmd = cmd.replace("\\\n", " ")
    stripped, payloads = bhb._split_heredocs(cmd)
    out: list = []
    for seg in bhb._segments(stripped):
        if not seg.strip():
            continue
        reader = _READER.match(seg)
        if reader and not _SUBSTITUTION.search(seg, reader.end()):
            continue
        if depth < 3:
            program = bhb._python_c_program(seg)
            if program is not None:
                out.extend(_python_spawns(program, bhb))
                continue
            program = _shell_c_program(seg)
            if program is not None:
                out.extend(_executed_segments(program, bhb, depth + 1))
                continue
        out.append(seg)
    #: the delimiter's own quoting, in payload order: the sibling's pattern is
    #: the one that produced `payloads`, so the 2 sequences line up 1 to 1
    quoted = [bool(m.group(1)) for m in bhb._HEREDOC.finditer(cmd)]
    for (consumer, rest, body), is_quoted in zip(payloads, quoted):
        if not is_quoted and _SUBSTITUTION.search(body):
            #: under an UNQUOTED delimiter the shell expands `$(...)` and
            #: backticks in the body BEFORE any consumer reads it, so such a
            #: body runs commands whoever consumes it. Kept unparsed.
            out.append(body)
        if depth >= 3:
            #: past the bound the body is KEPT unparsed, never dropped: the
            #: conservative direction for a gate that refuses
            out.append(body)
            continue
        executor = bhb._executor(consumer, rest)
        if not executor:
            #: `cat > run.sh <<EOF ... EOF` then `bash run.sh` in the SAME
            #: command: the consumer writes the body and a later segment runs
            #: it. Dropping it as data would ALLOW a monolith the raw rule
            #: refused, so the sibling's write-then-run reader is asked; where
            #: the sibling predates that reader the body is kept unparsed.
            written = getattr(bhb, "_written_then_run", None)
            if written is None:
                if re.search(r">|\btee\b", consumer + " " + rest):
                    out.append(body)
                continue
            executor = written(consumer, rest, stripped)
        if executor == "shell":
            out.extend(_executed_segments(body, bhb, depth + 1))
        elif executor == "python":
            out.extend(_python_spawns(body, bhb))
    return out


def _executed(cmd: str) -> list:
    """The executed segments of `cmd`, or `[cmd]` when they cannot be derived.

    THE FALLBACK IS THE RAW COMMAND, so a broken or absent sibling restores the
    2026-12-14 verdicts exactly. It can cost a false refusal; it cannot cost a
    missed monolith.
    """
    try:
        return _executed_segments(cmd, _sibling())
    except Exception:                                      # noqa: BLE001
        return [cmd]


def verdict(cmd: str, transcript=None) -> tuple:
    """(exit code, message): 0 allows, 2 refuses. The decision `main` prints.

    A SEAM, so the rule can be driven without a process: the matrix in
    `test_the_chunk_gate_judges_what_runs_2026-12-15.py` and the producer over
    the real record both call this, and `main` is the only other caller.
    """
    if not cmd or not any(w in cmd for w in _COULD_MATTER):
        return 0, ""
    segments = _executed(cmd)
    text = "\n".join(segments)
    #: ★ THE cy RULE IS CHECKED FIRST, and the ordering is load-bearing.
    #: `_CHUNKED` allows any command containing CDSFL_CHUNK, so a flagless
    #: `CDSFL_CHUNK=12 python3 scripts/chunked_suite_2026-11-30.py` -- the
    #: exact command that swept 84 chunks on 2026-12-01 instead of pausing --
    #: would pass straight through if this sat after it.
    #: ON THE JOINED TEXT, not per segment: `export CDSFL_CHUNK_STOP_ON_FAIL=0`
    #: on one line disables the pause for a launch on the next.
    if cy_verdict(text) == 2:
        return 2, CY_MESSAGE
    #: PER SEGMENT, so `pytest` in one command and `bench/tests` in the next do
    #: not read as 1 invocation. The raw pattern crossed 23 newlines to make
    #: that match on 2026-12-12.
    #: Naming the directory AND specific files is a targeted run with a
    #: stray path; only a bare directory run is the monolith.
    whole = _whole_suite(segments)
    if whole and not (_OVERRIDE.search(text) or _CHUNKED.search(text)):
        return 2, MESSAGE
    for kind in sorted(_would_start(segments, whole)):
        why = _not_his_word(kind, cmd, transcript)
        if why:
            what = "the whole board" if kind == "BOARD" else "the FULL SUITE"
            return 2, ASK.format(what=what, why=why, kind=kind, n=_ENOUGH)
    return 0, ""


def main() -> int:
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            return 0
        payload = json.loads(raw)
        if payload.get("tool_name") != "Bash":
            return 0
        cmd = (payload.get("tool_input") or {}).get("command") or ""
        if not cmd:
            return 0
        code, message = verdict(cmd, payload.get("transcript_path"))
        if code == 2:
            print(message, file=sys.stderr)
        return code
    except Exception:                                      # noqa: BLE001
        #: FAIL OPEN, deliberately. See the module docstring.
        return 0


if __name__ == "__main__":
    sys.exit(main())
