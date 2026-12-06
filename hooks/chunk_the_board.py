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
because the monolithic board is what LANDS a commit and chunking the gate
itself changes when a live gate refuses and goes to a free panel first.
NOT REFUSED: a deliberate override. `CDSFL_MONOLITHIC_OK=1` in the command
passes, because a final single verification pass before a commit is a real need
and a gate with no stated escape gets switched off whole.

★ IT FAILS OPEN. Any internal error exits 0 and blocks nothing. A gate that
crashes into a refusal would stop all work for a defect in itself, which is the
shape of `an instrument's remedy can destroy work`.
"""
from __future__ import annotations

import json
import re
import sys

#: A pytest invocation naming the suite DIRECTORY rather than files.
_DIR_SUITE = re.compile(r"pytest\b[^|;&]*\bbench/tests/?(?:\s|$|\")")
#: Specific files are fine: `bench/tests/test_foo.py`.
_NAMES_FILES = re.compile(r"bench/tests/test_[A-Za-z0-9_.\-]+\.py")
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

DO THIS INSTEAD -- simply drop the disabling assignment:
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


def _is_a_launch(cmd: str) -> bool:
    """Is a chunked runner being LAUNCHED, or merely NAMED?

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
        if not _CHUNKED_RUN.search(t):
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

DO THIS INSTEAD:
  the BOARD, chunked, pausing on the first failing chunk:
      python3 scripts/chunked_board_2026-11-30.py
  re-check only the chunk you just fixed:
      python3 scripts/chunked_board_2026-11-30.py --only <index>
  resume the rest after a fix:
      python3 scripts/chunked_board_2026-11-30.py --resume-from <index>
  the FULL SUITE, chunked and recordable:
      python3 scripts/chunked_suite_2026-11-30.py

  a run of SPECIFIC FILES is not refused and never was:
      python3 -m pytest bench/tests/test_one_thing.py bench/tests/test_another.py

IF YOU GENUINELY NEED THE MONOLITH -- the single final verification pass before
a commit is the real case -- say so deliberately:
      CDSFL_MONOLITHIC_OK=1 python3 -m pytest bench/tests/ -q --netguard-strict
"""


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
        #: ★ THE cy RULE IS CHECKED FIRST, and the ordering is load-bearing.
        #: `_CHUNKED` allows any command containing CDSFL_CHUNK, so a flagless
        #: `CDSFL_CHUNK=12 python3 scripts/chunked_suite_2026-11-30.py` -- the
        #: exact command that swept 84 chunks on 2026-12-01 instead of pausing --
        #: would pass straight through if this sat after it.
        if cy_verdict(cmd) == 2:
            print(CY_MESSAGE, file=sys.stderr)
            return 2
        if _OVERRIDE.search(cmd) or _CHUNKED.search(cmd):
            return 0
        if not _DIR_SUITE.search(cmd):
            return 0
        #: naming the directory AND specific files is a targeted run with a
        #: stray path; only a bare directory run is the monolith
        if _NAMES_FILES.search(cmd):
            return 0
        print(MESSAGE, file=sys.stderr)
        return 2
    except Exception:                                      # noqa: BLE001
        #: FAIL OPEN, deliberately. See the module docstring.
        return 0


if __name__ == "__main__":
    sys.exit(main())
