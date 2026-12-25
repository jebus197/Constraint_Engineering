#!/usr/bin/env python3
"""REFUSE A SECOND HEAVY COMMAND THROUGH Bash. The gap that crashed his machine.

★ WHAT HAPPENED, 2026-11-29. His Mac's WindowServer was killed by the watchdog
at 14:17:51 UTC -- main thread unresponsive for 40 s, thermal pressure Nominal,
so not heat. At that moment 2 pytest trees were running concurrently, launched
by me at 14:01:46 and about 14:04, on a machine with 8 GiB and a measured heavy
budget of 1. In the very turn that launched the second I wrote that I had
breached the budget. He lost every open application and a login window greeted
him. His words: *"We have explicit agreements telling you not to do this."*

★ WHY THE EXISTING AGREEMENT DID NOT HOLD, AND IT IS NOT THAT I FORGOT.
`~/.claude/hooks/local_resource_budget.py` is matched on `Agent|Task|Workflow`.
**NOTHING gated Bash.** So that hook REFUSED 2 subagent briefs earlier the same
day merely for containing the word "pytest" -- in a sentence FORBIDDING it --
while 6 commit boards, 3 guard cuts, a full suite and a 24-file probe all went
through Bash unchecked. The rule was enforced on a surface I was not using.
That is `feedback_wire_the_checker_into_the_sequence_not_into_a_rule_2026-11-24`
and the same shape as the churn finding of the same night: stated globally,
never evaluated at the point of the act.

★ IT GATES AT 1, NOT AT THE DERIVED BUDGET, AND THE EVIDENCE OUTRANKS THE MODEL.
`scripts/local_resource_budget_2026-10-11.py` currently derives
`max_concurrent_agents` of 2 from 1,696 MiB of headroom against a 364.7 MiB
per-process peak. 2 is what crashed the machine. The derived figure also moved
between 1 and 2 within seconds on 2 consecutive calls the same day, because live
headroom is sampled per call. So this refuses the SECOND concurrent heavy
command outright and reports the derived budget for information only.

★ IT CANNOT TRAP A SESSION. Any exception exits 0, like every other Stop and
PreToolUse gate here -- and that is the NORM on this machine rather than this
gate's peculiarity. Measured 2026-12-15 across all 4 registered PreToolUse
hooks: 0 of 4 fail closed on an internal error. `chunk_the_board.py` says
"IT FAILS OPEN" in its own docstring, `material_impact_gate.py` returns 0 from
its blanket handler, and `local_resource_budget.py` exits 1 on a crash, which
does not block either, because only exit 2 blocks in the hook protocol.

★ THE SENTENCE THAT STOOD HERE WAS TRUE WHEN WRITTEN AND IS NOW FALSE, which
is why it is replaced rather than annotated. It read: "It refuses only on a
POSITIVE detection of an already running heavy process, so the failure mode is
permitting, never blocking." The `exit_code_is_not_the_payloads` refusal added
2026-12-06 is SHAPE-BASED with no live detection at all -- its own comment says
it is checked before the heavy-command return, deliberately -- so this gate now
has a refusal path that fires when nothing whatever is running. The concurrency
refusal still needs a positive detection; the gate as a whole no longer does.
`docs-defect-parity`: a stale instruction is a defect of equal standing.

★ IT IS A NEW FILE DELIBERATELY.
`bench/tests/test_the_local_resource_budget_binds_2026-10-11.py:292`
holds a boundary test that goes red if
`FOUNDER_SUBAGENT_CAP` appears in the OTHER hook, so that a hook edit cannot
arrive without his permission on record (entry B113, unruled). This adds a
surface rather than editing that one.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

#: A command that loads the project and runs its tests, or drives a run.
#: `git commit` is here because the pre-commit board IS a full pytest board.
#: ★ 3 DEFECTS FOUND 2026-11-29 BY EXECUTING THIS PATTERN RATHER THAN READING
#: IT, after an adversarial review found the `sv` route open.
#:  (1) THE PREFIX CLASS EXCLUDED "/" so every PATH-QUALIFIED name missed:
#:      `/usr/bin/pytest` -> False, and
#:      `bench/tools/run_simulated_resumable_2026-11-08.py` -> False, which is
#:      the experiment launcher this gate was written to cover.
#:  (2) `\w*` EXCLUDES "-", and every script here is date-stamped, so
#:      `dev_board_2026-11-26.py` missed on the hyphens even bare.
#:  (3) `_NOT_A_RUN` matched ANYWHERE in the command, so
#:      `python3 -m pytest ... | grep FAILED` was EXCLUDED -- a real board
#:      run bypassed the gate because it was piped into a reader.
#: (3) is fixed by judging each pipeline SEGMENT separately in
#: `_is_heavy_command` below: a heavy run piped into a reader is still heavy,
#: and a reader looking FOR a heavy name is still not.
#:  (5) WIDENING THE PREFIX TO "/" FIXED (1) AND BROKE SOMETHING ELSE: any
#:      command that merely NAMED a script's path became heavy. The gate
#:      refused its own author twice more --
#:      `python3 -c "ast.parse(open('.../chunked_suite_v2.py').read())"` and a
#:      file write whose heredoc quoted the names. A path mention is not an
#:      invocation. The missing discipline is COMMAND POSITION.
#:
#: SO THE PATTERN IS SPLIT IN 2, because the 2 halves have different grammars.
#: A bare COMMAND NAME (`pytest`, `git commit`) is imperative wherever it
#: appears as a word, path-qualified or not. A SCRIPT PATH is imperative only
#: in command position: at the start of a segment, or directly after an
#: interpreter and its flags.
#:
#: THE PATH CHARACTER CLASS IS DELIBERATELY NARROW. `\S*` was tried first and
#: is too permissive: inside `-c "open('/a/chunked_suite_v2.py')"` it happily
#: consumes `"open('/a/` and the false positive returns. `[\w.~$/-]` excludes
#: the quote and the parenthesis, so a path buried in a code string cannot
#: reach the script name, while a genuinely quoted argument -- `python3
#: "$SCR/chunked_suite_v2.py"` -- is still caught through the optional leading
#: quote.
_HEAVY_CMD = re.compile(
    r"(?:^|[;&|\s])(?:[\w.~$/-]*/)?"
    r"(?:python3?\s+-m\s+pytest\b|pytest\b|git\s+commit\b)", re.I)

_HEAVY_SCRIPT = re.compile(
    r"(?:^|[;&|]\s*|\b(?:python3?|pypy3?)\s+(?:-[A-Za-z]\S*\s+)*)"
    r"[\"']?(?:[\w.~$/-]*/)?"
    r"(?:cdsfl_sv|chunked_suite[\w.-]*|dev_board[\w.-]*"
    r"|run_simulated[\w.-]*|reference_runner[\w.-]*)\.py\b", re.I)


class _Heavy:
    """Union of the 2 grammars, exposing the `.search` the callers already use.

    Kept as an object rather than 2 call sites so `_HEAVY.search` stays the
    single predicate the matrix and the mutation harness both anchor on.
    """

    @staticmethod
    def search(text: str):
        return _HEAVY_CMD.search(text) or _HEAVY_SCRIPT.search(text)

    @property
    def pattern(self) -> str:
        return f"CMD<{_HEAVY_CMD.pattern}> OR SCRIPT<{_HEAVY_SCRIPT.pattern}>"


_HEAVY = _Heavy()

#: Shapes that merely MENTION a heavy tool without running one. A brief that
#: forbids pytest must not be read as instructing it -- the other hook makes
#: exactly that mistake and refused 2 well-formed briefs for it on 2026-11-29.
#: ANCHORED AT THE SEGMENT START, deliberately. Unanchored it created defect
#: (3) above. A read-only command that merely NAMES a heavy path is not a run;
#: a heavy run that happens to be piped into one still is.
#: ★ A COMMAND THAT STOPS PROCESSES CAN NEVER ADD LOAD, SO IT IS EXCLUDED
#: UNCONDITIONALLY AND WHEREVER IT APPEARS. Defect (7), 2026-11-30, and it is a
#: SAFETY defect rather than an inconvenience: the gate REFUSED THE COMMAND THAT
#: WOULD HAVE KILLED THE WEDGED PROCESS IT WAS PROTECTING AGAINST, because
#: `pgrep -fl "m pytest"` was not on the exclusion list and the quoted argument
#: matched the heavy pattern. A gate that can block its own remedy is worse than
#: no gate; whatever else this pattern gets wrong, it must never refuse a stop.
_A_STOP = re.compile(r"\b(pkill|killall|kill)\b", re.I)

_NOT_A_RUN = re.compile(
    r"--help\b|--version\b"
    r"|^\s*#"
    #: readers and inspectors. `pgrep`, `ps`, `lsof` and `vm_stat` are here
    #: because diagnosing a run must never be gated BY that run -- the same
    #: defect as the kill above, one step earlier.
    r"|^\s*(grep|rg|ag|pgrep|echo|printf|cat|head|tail|less|more|wc|sed|awk"
    r"|cut|sort|uniq|ls|stat|file|find|basename|dirname|realpath|md5|shasum"
    r"|diff|tee|ps|lsof|vm_stat|top|date|pwd|which|command|cp|mv|mkdir|touch"
    r"|env|export|true|false|test|\[)\b"
    r"|^\s*git\s+(log|grep|show|diff|status|ls-files|rev-parse|rev-list|blame)\b",
    re.I)

#: ★ THE SPLITTER IS QUOTE-AWARE, AND THAT IS THE ROOT CAUSE OF DEFECTS (4) AND
#: (6) RATHER THAN A 3RD PATTERN FOR THEM. A plain regex split on `|`, `;` and
#: `&&` tears QUOTED PROGRAM TEXT into fragments that are not commands:
#:   `ps -ax -o command= | awk '$0 ~ /x/ && $0 !~ /pytest/'`
#: splits inside the awk program and leaves `$0 !~ /pytest/` standing alone as a
#: "segment", which then matches the heavy pattern. That refused this file's own
#: author while diagnosing a stalled run.
#:
#: WHY THIS IS NOT A 6TH PREDICATE, which matters because this project's
#: `when_a_surface_defeats_three_predicates_stop` rule would otherwise forbid it:
#: the earlier 5 repairs all changed WHAT COUNTS AS HEAVY. This one changes the
#: TOKENIZER BELOW that question -- what counts as a command at all -- and it
#: fixes 2 recorded defects with 1 change instead of adding a pattern per shape.
#: Heredoc stripping stays as well, because a heredoc body is multi-line data
#: that quote tracking alone would not bound.
def _segments(cmd: str) -> list[str]:
    """Split a command line on pipes and lists, NOT inside quotes.

    Single and double quotes both suppress splitting. An unbalanced quote means
    the rest of the line is one segment, which errs toward treating text as
    data -- the safe direction, since the heavy patterns still see the whole of
    whatever segment they are given.
    """
    out: list[str] = []
    buf: list[str] = []
    quote = ""
    i, n = 0, len(cmd)
    while i < n:
        c = cmd[i]
        if quote:
            buf.append(c)
            if c == quote:
                quote = ""
            i += 1
            continue
        if c in "'\"":
            quote = c
            buf.append(c)
            i += 1
            continue
        if c in ";|&\n":
            #: consume a doubled operator whole, so `&&` and `||` are 1 break
            if i + 1 < n and cmd[i + 1] == c:
                i += 1
            out.append("".join(buf))
            buf = []
            i += 1
            continue
        buf.append(c)
        i += 1
    out.append("".join(buf))
    return out

#: ★ A HEREDOC BODY IS DATA, NOT COMMANDS. Defect (4), found 2026-11-29 within
#: minutes of shipping the segment-wise fix above, by this gate REFUSING ITS OWN
#: AUTHOR'S next command. That command wrote a delegation brief with a heredoc
#: whose prose said "Never run a git commit"; the newline split turned that
#: sentence into a segment, `_NOT_A_RUN` is anchored at the segment start so
#: "Never" did not excuse it, and `_HEAVY` matched the 2 words inside the
#: prohibition. The gate then refused a file write that starts no process at
#: all.
#:
#: This is the SAME failure the file's own header already warns about -- "the
#: false positive the OTHER budget hook already has" -- and the project records
#: it twice, as `a detector must not spell out its own pattern` and
#: `a watcher is part of what it watches`. The segment fix was right; applying
#: it to quoted data was not.
#:
#: Stripping the body is the narrow repair: the delimiter is read from the
#: redirection itself, so an arbitrary word works, and `<<-` with tab-stripping
#: and a quoted delimiter are both handled.
#:
#: ★ THE COMMAND CARRYING THE REDIRECTION SURVIVES BY CONSTRUCTION, and the
#: first version of this comment claimed credit for that wrongly. The pattern
#: begins matching AT the `<<` operator, so everything to its left -- which is
#: the whole command -- is never inside the match and is untouched whatever the
#: replacement is. A first version used a lambda keeping the opening line, on
#: the stated ground that it preserved that command; the mutation harness
#: proved the 2 forms EQUIVALENT (mutation M7, no distinguishing input exists,
#: because the matched region holds only the operator and the body). So
#: `sub("")` is the simplest sufficient form and the rationale above is now the
#: true one. `python3 -m pytest - <<EOF ... EOF` is still heavy, and the
#: 26-arm matrix has an arm for exactly that.
#: ★ THE OPENING LINE MAY CARRY MORE SHELL AFTER THE DELIMITER, 2026-12-14.
#: Group 3 is that remainder (`| tail -5`, `> out.txt`, `&& next`) and it is
#: KEPT, because it is command text. The earlier form demanded a newline
#: directly after the delimiter, so `python3 - <<'EOF' | tail -5` was not
#: recognised as a heredoc at all: its body was split on newlines and judged
#: line by line as shell, which is wrong in both directions (executed below as
#: matrix arms, 1 each way). Group 4 is the body.
_HEREDOC = re.compile(
    r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1([^\n]*)\n(.*?)^\s*\2\s*$",
    re.S | re.M)


_FD_DUPLICATION = re.compile(r"\d*>&\d+")


def _split_heredocs(cmd: str) -> tuple:
    """(the command with heredoc BODIES removed, [(consumer, rest, body), ...]).

    `consumer` is the text of the pipeline segment to the LEFT of the `<<`,
    which is the command that will read the body on its standard input, and
    `rest` is what follows the delimiter on the opening line.
    """
    out: list[str] = []
    payloads: list[tuple] = []
    pos = 0
    for m in _HEREDOC.finditer(cmd):
        out.append(cmd[pos:m.start()])
        #: `2>&1` holds an `&` that the splitter would read as a list operator,
        #: leaving `1` as the consumer; it duplicates a descriptor and names
        #: no command, so it is blanked before the consumer is cut out.
        left = _FD_DUPLICATION.sub(" ", "".join(out)).replace("&>", ">")
        payloads.append((_segments(left)[-1], m.group(3), m.group(4)))
        out.append(m.group(3))
        pos = m.end()
    out.append(cmd[pos:])
    return "".join(out), payloads


def _strip_heredocs(cmd: str) -> str:
    """Remove heredoc BODIES. Quoted data is not a command list."""
    return _split_heredocs(cmd)[0]


#: ★ A HEREDOC BODY IS DATA -- UNLESS ITS CONSUMER EXECUTES IT. Defect (8),
#: 2026-12-14, and it is the false-negative half of defect (4)'s repair.
#:
#: WHAT HAPPENED. A 14-file pytest was running and a second command went
#: through this gate as `python3 - <<'EOF' ... EOF`. Stripping reduced it to
#: the 10 characters `python3 - ` and the whole program was erased before
#: classification. His machine ran out of memory and froze.
#:
#: MEASURED BEFORE THE REPAIR by calling `_is_heavy_command` on 9 commands whose
#: executed program launches a heavy run by NAME: 7 passed ungated -- every one
#: carried as a heredoc program or as a `python3 -c` argument.
#:
#: THE PREDICATE, AND WHY IT IS NOT A 9TH PATTERN FOR "WHAT COUNTS AS HEAVY".
#: It asks 2 questions the stripper never asked, and reuses the existing answer
#: to the 3rd:
#:   1. WHO READS THE BODY? `cat > brief.txt <<EOF` writes it to a file: data,
#:      exactly as before, and the quoted-mention false positive stays closed.
#:      `python3 - <<EOF` and `bash <<EOF` EXECUTE it: it is a program.
#:   2. WHERE IN THE PROGRAM IS THE NAME? Only COMMAND POSITION counts, the
#:      same discipline as defect (5). In a shell program that is the existing
#:      segment rule, applied recursively. In a Python program it is the
#:      argument of a call that starts a process -- `subprocess.run([...])`,
#:      `os.system("...")` -- found with `ast`, which PARSES and never runs.
#:      A string that is printed, searched for or written to a file is in no
#:      such position, so `print("never run pytest")` is not a run.
#:   3. IS THAT COMMAND HEAVY? `_is_heavy_command` itself. Nothing new.
#:
#: ★ WHAT THIS DOES NOT DO, STATED SO NOBODY RELIES ON IT. It classifies by
#: NAME, like everything above it. The command that actually ran on 2026-12-14
#: was a loop of 900 `git` readers; no heavy NAME occurs anywhere in it, so
#: this predicate passes it and no name-based predicate can do otherwise.
#: Whether such a command is heavy is a question about its EFFECT, which only
#: a measurement can answer. An unparseable Python body (a shell-interpolated
#: `<<EOF` with `$VAR` in it) is judged line by line with the shell rule, which
#: sees a heavy name only where a shell would have run it.
_WRAPPERS = (r"^\s*(?:(?:env|nohup|time|exec|command|caffeinate|nice)(?:\s+-\S+)*\s+"
             r"|timeout\s+\S+\s+|\w+=\S*\s+)*")
_STDIN_PYTHON = re.compile(
    _WRAPPERS + r"(?:[\w.~$/-]*/)?(?:python3?(?:\.\d+)?|pypy3?)"
    r"(?:\s+-(?![cm]\b)[A-Za-z]+)*(?:\s+-)?\s*$", re.I)
_STDIN_SHELL = re.compile(
    _WRAPPERS + r"(?:[\w.~$/-]*/)?(?:bash|sh|zsh|dash)"
    r"(?:\s+-(?!c\b)[A-Za-z]+)*\s*$", re.I)
#: A redirection on the consumer (`python3 - > out.txt <<EOF`) and a command
#: substitution around it (`OUT=$(python3 - <<EOF`) do not change who reads
#: the body, so both are removed before the consumer is matched.
_REDIRECT = re.compile(r"(?:\d+|&)?>>?\s*&?\s*[^\s|;&<>]+")
_SUBSTITUTION = re.compile(r"^\s*(?:\w+=)?[\"']?(?:\$\(|\(|`)\s*")


def _executor(consumer: str, rest: str) -> str:
    """`python`, `shell` or `` -- what EXECUTES a heredoc body, if anything.

    The consumer itself, or the stage it is piped into: `cat <<EOF | bash`
    hands the body to a shell exactly as `bash <<EOF` does.
    """
    stages = [consumer]
    piped = rest.lstrip()
    if piped.startswith("|") and not piped.startswith("||"):
        stages.append(_segments(piped[1:])[0])
    for stage in stages:
        stage = _REDIRECT.sub(" ", _SUBSTITUTION.sub("", stage))
        if _STDIN_PYTHON.match(stage):
            return "python"
        if _STDIN_SHELL.match(stage):
            return "shell"
    return ""


#: ★ A BODY WRITTEN TO A FILE THAT THE SAME COMMAND THEN RUNS IS A PROGRAM.
#: Defect (9), 2026-12-15, and it is the carrier defect (8)'s repair left open
#: by name: "a program written to a file and then run".
#:
#: MEASURED ON THE RECORD, not constructed, by
#: `scripts/what_the_chunk_gate_refuses_on_the_record_2026-12-15.py` over the 5
#: session transcripts dated 2026-12-07 or later: 4698 distinct Bash calls hold
#: 1685 with a recognised heredoc, and 135 of those write a file from the body
#: and run that file in the SAME call (0.080119, Wilson [0.068091, 0.094056]).
#: In 12 of the 135 this gate answers heavy ONLY because the written body is
#: read -- 0.088889, Wilson [0.051579, 0.148948], closed form and statsmodels
#: agreeing to 2.8e-17 -- measured by switching `_written_then_run` off on the
#: loaded module and asking again. Without it `cat > sweep.py <<EOF` is a
#: writer, so the body was data, and `python3 sweep.py` names nothing heavy. 2
#: of the 12 are the sweep of 2026-12-14 23:58, which ran 3 pytest files, 1 of
#: them nesting a whole commit board. RE-RUN THE PRODUCER BEFORE QUOTING.
#:
#: THE PREDICATE IS THE SAME QUESTION ASKED 1 STEP LATER: who consumes the
#: body. A writer hands it to a file; if an interpreter is then run on that
#: same path, spelled the same way, the interpreter is the consumer.
#:
#: ★ WHAT IT DOES NOT DO. A file written by one call and run by the NEXT is
#: invisible to any gate that reads 1 command, and so is a file made with the
#: Write tool. Neither is closed here and neither can be from this surface.
#: NOR CAN ANY LAUNCH GATE BOUND WHAT A COMMAND DOES ONCE IT IS RUNNING. The
#: freeze of 2026-12-14 was 1 Python process that named nothing heavy and
#: reached 17,828.3 MiB on an 8 GiB machine; this gate answers NOT heavy for
#: it, correctly. `scripts/what_the_jetsam_reports_say_about_the_freeze_2026-12-15.py`
#: prints that from the operating system's own reports.
#: THE ARMS THAT PIN THIS REPAIR are in `_MATRIX_GATE` and `_MATRIX_PASS`, and
#: `scripts/the_bash_gate_write_then_run_mutations_2026-12-15.py` shows each
#: one goes red when the rule is undone on the loaded module.
_WRITE_TARGET = re.compile(r"(?:>>?|\btee\s+(?:-a\s+)?)\s*[\"']?([^\s\"'|;&<>()]+)")


def _written_then_run(consumer: str, rest: str, shell_line: str) -> str:
    """`python`, `shell` or `` -- what later RUNS the file this body is written to."""
    for m in _WRITE_TARGET.finditer(consumer + " " + rest):
        path = m.group(1)
        if len(path) < 3 or path.startswith("&"):
            continue
        ran = re.search(
            r"(?:^|[;&|\s(])(?:[\w.~$/-]*/)?(python3?(?:\.\d+)?|pypy3?|bash|sh|zsh|dash)"
            r"\s+(?:-(?![cm]\b)\S+\s+)*[\"']?" + re.escape(path) + r"(?=[\"'\s;&|)]|$)",
            shell_line, re.I)
        if ran:
            return ("python" if ran.group(1).lower().startswith(("python", "pypy"))
                    else "shell")
    return ""


_PYTHON_WORD = re.compile(r"^(?:[\w.~$/-]*/)?(?:python3?(?:\.\d+)?|pypy3?)$", re.I)

#: Calls that start a process or run a module in this one, by their LAST name,
#: so `sp.run`, `subprocess.run` and a bare imported `run` are 1 case. Matching
#: on the name alone is safe because the name decides nothing: the ARGUMENT
#: must be a literal command that `_is_heavy_command` already calls heavy.
_SPAWN_NAMES = frozenset((
    "run", "Popen", "call", "check_call", "check_output", "getoutput",
    "getstatusoutput", "system", "popen", "execv", "execve", "execvp",
    "execvpe", "execl", "execlp", "spawnv", "spawnvp", "spawnl", "spawnlp",
    "posix_spawn", "posix_spawnp", "create_subprocess_exec",
    "create_subprocess_shell", "run_path", "run_module"))


def _python_program_is_heavy(source: str, depth: int = 0) -> bool:
    """True when a Python PROGRAM starts a heavy run from command position.

    Parses, never executes. A body `ast` cannot parse -- a shell-interpolated
    `<<EOF` holding `$VAR` -- is judged line by line with the shell rule
    instead, which is what this gate did, by accident, for every heredoc
    whose opening line carried a trailing pipe.
    """
    import ast
    try:
        tree = ast.parse(source)
    except Exception:                                       # noqa: BLE001
        return _is_heavy_command(source, depth + 1)
    assigned: dict = {}
    for node in ast.walk(tree):
        if (isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)):
            assigned.setdefault(node.targets[0].id, []).append(node.value)

    def lit(node, seen=()) -> str:
        """The command text a node spells, with `X` for what is not literal."""
        if isinstance(node, ast.Constant):
            return str(node.value)
        if isinstance(node, (ast.List, ast.Tuple)):
            return " ".join(lit(e, seen) for e in node.elts)
        if isinstance(node, ast.Starred):
            return lit(node.value, seen)
        if isinstance(node, ast.JoinedStr):
            return "".join(str(v.value) if isinstance(v, ast.Constant) else "X"
                           for v in node.values)
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            return lit(node.left, seen) + " " + lit(node.right, seen)
        if isinstance(node, ast.Attribute):
            return "python3" if node.attr == "executable" else "X"
        if isinstance(node, ast.Name):
            if node.id in seen or len(seen) > 4:
                return "X"
            vals = assigned.get(node.id)
            return ("; ".join(lit(v, seen + (node.id,)) for v in vals)
                    if vals else "X")
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "split" and not node.args):
            #: `"python3 -m pytest".split()`
            return lit(node.func.value, seen)
        if isinstance(node, ast.Call) and node.args:
            #: `shlex.split("...")`
            return lit(node.args[0], seen)
        return "X"

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
        if (name == "main" and isinstance(f, ast.Attribute)
                and isinstance(f.value, ast.Name) and f.value.id == "pytest"):
            return True                       # `pytest.main(...)`, in-process
        if name not in _SPAWN_NAMES or not node.args:
            continue
        if _is_heavy_command(" ".join(lit(a) for a in node.args), depth + 1):
            return True
    return False


def _python_c_program(seg: str):
    """The program text of `python3 -c '<program>'`, or None."""
    import shlex
    try:
        toks = shlex.split(seg, posix=True)
    except Exception:                                       # noqa: BLE001
        return None
    for i, t in enumerate(toks):
        if _PYTHON_WORD.match(t):
            for j in range(i + 1, len(toks) - 1):
                if toks[j] == "-c":
                    return toks[j + 1]
                if not toks[j].startswith("-") or toks[j] in ("-", "-m"):
                    return None
            return None
    return None


def _is_heavy_command(cmd: str, _depth: int = 0) -> bool:
    """True when ANY pipeline segment is itself a heavy run.

    Executed, not assumed: the matrix in `_self_check()` below is the evidence,
    and `--self-check` runs it. Heredoc bodies are removed from the SHELL line
    first, because quoted data is not a command list; a body whose consumer
    EXECUTES it is then judged as the program it is.
    """
    stripped, payloads = _split_heredocs(cmd)
    #: A stop is never heavy, checked on the whole SHELL line before anything
    #: else. ★ ON THE SHELL LINE, NOT ON PROGRAM TEXT, since 2026-12-14: read
    #: over the raw command, any Python body holding `proc.kill()` -- which is
    #: how a driver cleans up after a timeout -- made its whole command "a
    #: stop" and so never heavy. A stop INSIDE a shell program is still seen,
    #: by the recursion below, and a Python program that only stops things
    #: starts no heavy run and passes on that ground.
    if _A_STOP.search(stripped):
        return False
    for seg in _segments(stripped):
        seg = seg.strip()
        if not seg or _NOT_A_RUN.search(seg):
            continue
        if _HEAVY.search(seg):
            return True
        if _depth < 3:
            program = _python_c_program(seg)
            if program and _python_program_is_heavy(program, _depth):
                return True
    if _depth < 3:
        for consumer, rest, body in payloads:
            executor = _executor(consumer, rest)
            if not executor:
                executor = _written_then_run(consumer, rest, stripped)
            if executor == "python" and _python_program_is_heavy(body, _depth):
                return True
            if executor == "shell" and _is_heavy_command(body, _depth + 1):
                return True
    return False

#: What counts as an already-running heavy process.
_RUNNING = re.compile(r"(-m pytest|/pytest\b|git commit|run_simulated|reference_runner)")


#: ★ A SHELL RUNNING A COMMAND THAT MENTIONS pytest IS NOT pytest, and the
#: first version of this gate could not tell the difference. Found 2026-11-29
#: within an hour of writing it: a `ps | grep` of mine matched its own command
#: line and reported 2 heavy processes when 0 were running. Left unfixed the
#: gate would REFUSE legitimate work whenever any shell command mentioned the
#: tool -- which is precisely the false positive the OTHER budget hook already
#: has, and which refused 2 well-formed briefs the same day. That is
#: `feedback_a_detector_must_not_spell_out_its_own_pattern_2026-11-02` and
#: `feedback_a_watcher_is_part_of_what_it_watches_2026-11-22`.
#:
#: The fix is to require the EXECUTABLE to be a Python interpreter, not merely
#: for the command text to contain a tool's name. A `/bin/zsh -c ...` wrapper
#: is excluded however its arguments read.
_SHELL_WRAPPER = re.compile(r"^\s*\S*/?(zsh|bash|sh|dash)\b")
_IS_PYTHON = re.compile(r"(^|/)(Python|python3?)(\s|$)")


def _running_heavy() -> list:
    """Heavy processes the OS reports right now. [] also means CANNOT SEE.

    ★ THE BLINDNESS IS NOW LOUD, fix-list item 20, 2026-12-15. This returned []
    SILENTLY when `ps` failed or hit its 10 s timeout, and the caller reads []
    as "nothing is running" and permits. The timeout is likeliest to expire
    exactly when the machine is thrashing -- the one condition this gate exists
    for -- so the gate was blind at its own worst moment and said nothing.

    It still EXITS 0, and deliberately: refusing here would print a refusal
    naming no pid, whose remedy ("wait for the running process to finish") is
    unactionable, and `_is_heavy_command` runs on EVERY Bash call, so a
    reproducible fault would block its own remedy. The project's own standard
    for a failure it cannot prevent from this side is that it must be LOUD,
    not GUARDED. This makes it loud.
    """
    try:
        out = subprocess.run(["ps", "-eo", "pid,etime,command"],
                             capture_output=True, text=True, timeout=10).stdout
    except Exception as exc:                                # noqa: BLE001
        print("bash_heavy_budget: CANNOT SEE the process table "
              f"({type(exc).__name__}), so the concurrency bound is NOT being "
              "enforced for this call. A `ps` timeout is likeliest while the "
              "machine is thrashing, which is when the bound matters most. "
              "Check for a running pytest or board by hand before launching "
              "another.", file=sys.stderr)
        return []
    rows = []
    me = str(os.getpid())
    for line in out.splitlines()[1:]:
        parts0 = line.split(None, 2)
        cmdtext = parts0[2] if len(parts0) == 3 else ""
        if _SHELL_WRAPPER.match(cmdtext):
            continue                     # a shell QUOTING the name is not the tool
        if not _IS_PYTHON.search(cmdtext) and "git commit" not in cmdtext:
            continue                     # the executable must BE the heavy thing
        if not _RUNNING.search(line):
            continue
        if "bash_heavy_budget" in line or line.split()[:1] == [me]:
            continue
        parts = line.split(None, 2)
        if len(parts) == 3:
            rows.append((parts[0], parts[1], parts[2][:90]))
    return rows


def _derived() -> str:
    try:
        import importlib.util
        import pathlib
        p = (pathlib.Path.home() / "Developer_Projects" / "Constraint_Engineering"
             / "scripts" / "local_resource_budget_2026-10-11.py")
        if not p.is_file():
            return "derived budget unavailable"
        spec = importlib.util.spec_from_file_location("_lrb", p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        b = m.budget("heavy")
        return (f"derived heavy budget {b['max_concurrent_agents']} "
                f"({b['live_headroom_mib']:.0f} MiB headroom, "
                f"{b['per_process_peak_mib']} MiB per tree, "
                f"binding: {b['binding_constraint']})")
    except Exception:                                       # noqa: BLE001
        return "derived budget unavailable"


#: ★ THE EVIDENCE, EXECUTABLE. `python3 bash_heavy_budget.py --self-check`
#: runs this matrix and exits 1 on any disagreement, so the pattern cannot
#: silently rot. Every MUST-GATE row below returned False before the
#: 2026-11-29 repair except the first 2.
_MATRIX_GATE = (
    "python3 -m pytest -q bench/tests/",
    "/usr/bin/pytest bench/tests/",
    "git commit -m 'x'",
    "python3 scripts/cdsfl_sv.py",
    "python3 scripts/cdsfl_sv.py --push",
    "python3 bench/tools/run_simulated_resumable_2026-11-08.py --config x.json",
    "python3 scripts/dev_board_2026-11-26.py",
    "cd /tmp && python3 scripts/chunked_suite_v2.py",
    "python3 -m pytest -q bench/tests/ | grep FAILED",
    "python3 -m pytest -q 2>&1 | tail -5",
    #: the redirection sits on a heavy command, so stripping the BODY must not
    #: lose the command
    "python3 -m pytest -q - <<'EOF'\nsome input\nEOF",
    #: ★ COMMAND POSITION, the MUST-GATE side of defect (5). A script named
    #: directly after an interpreter is an invocation, quoted or not, and
    #: whether or not interpreter flags sit between.
    "python3 /abs/path/chunked_suite_v2.py",
    'python3 "$SCR/chunked_suite_v2.py"',
    "python3 -u scripts/cdsfl_sv.py --push",
    "cd /tmp; scripts/dev_board_2026-11-26.py",
    #: ★ THE ARM THAT MAKES THE SEGMENT SPLIT TESTABLE. A reader FIRST and a
    #: heavy run SECOND: with the split, segment 2 is heavy and the line gates.
    #: Without it the blob starts with `cat`, the anchored exclusion matches the
    #: whole line, and a real run slips through. The previous arm for this
    #: (`ps aux | grep pytest`) stopped distinguishing once `ps` was added to
    #: the exclusion list, so the mutation SURVIVED and the repair was untested.
    "cat notes.md; python3 -m pytest -q",
    #: ★ DEFECT (8), 2026-12-14: A PROGRAM HANDED TO AN INTERPRETER. Every arm
    #: below returned False before the repair, and each names 1 way the program
    #: reaches the interpreter or 1 way the command reaches the process call.
    "bash <<'EOF'\npython3 -m pytest bench/tests\nEOF",
    "python3 - <<'EOF'\nimport subprocess, sys\nsubprocess.run([sys.executable, '-m', 'pytest', 'bench/tests', '-q'])\nEOF",
    "python3 - <<'EOF'\nimport os\nos.system('python3 -m pytest -q bench/tests')\nEOF",
    "python3 - <<'EOF'\nimport pytest\npytest.main(['bench/tests'])\nEOF",
    "python3 - <<'EOF' 2>&1 | tail -5\nimport subprocess\nsubprocess.run(['python3','-m','pytest','bench/tests'])\nEOF",
    "zsh -s <<EOF\ngit commit -m x\nEOF",
    "cd /tmp && PYTHONPATH=. python3 -u - <<'PY'\nimport subprocess\nsubprocess.check_call('git commit -m x', shell=True)\nPY",
    "python3 - <<'EOF'\nimport subprocess, sys\ncmd = [sys.executable, 'scripts/dev_board_2026-11-26.py']\nsubprocess.run(cmd, check=False)\nEOF",
    "python3 -c \"import subprocess; subprocess.run(['python3','-m','pytest','bench/tests'])\"",
    #: the body reaches a shell through a pipe, not through the consumer
    "cat <<'EOF' | bash\npython3 -m pytest -q bench/tests\nEOF",
    "OUT=$(python3 - <<'EOF'\nimport os\nos.system('pytest bench/tests')\nEOF\n)",
    #: ★ THE ARM THAT MAKES THE STOP CHECK'S NEW SCOPE TESTABLE. A driver that
    #: cleans up with `p.kill()` is a heavy run, and read over the raw command
    #: the word made the whole line "a stop".
    "python3 - <<'EOF'\nimport subprocess\np = subprocess.Popen(['python3','-m','pytest','-q'])\ntry:\n    p.wait(timeout=600)\nexcept Exception:\n    p.kill()\nEOF",
    #: the remainder of the opening line is command text and must survive
    "cat <<EOF > note.txt && python3 -m pytest -q\nsome text\nEOF",
    #: 1 arm per way a command is SPELLED inside a Python program, so that no
    #: branch of the literal reader is an addition nothing reaches
    "python3 - <<'EOF'\nimport subprocess\nsubprocess.run('python3 -m pytest -q bench/tests'.split())\nEOF",
    "python3 - <<'EOF'\nimport shlex, subprocess\nsubprocess.run(shlex.split('python3 -m pytest -q bench/tests'))\nEOF",
    "python3 - <<'EOF'\nimport subprocess, sys\nbase = [sys.executable, '-m', 'pytest']\nsubprocess.run([*base, '-q'] + ['bench/tests'])\nEOF",
    "python3 - <<'EOF'\nimport os\ntarget = 'bench/tests'\nos.system(f'python3 -m pytest {target} -q')\nEOF",
    "python3 - <<'EOF'\nimport runpy\nrunpy.run_path('scripts/dev_board_2026-11-26.py')\nEOF",
    "python3 - <<'EOF'\nimport runpy\nrunpy.run_module('pytest')\nEOF",
    #: 1 arm per way the consumer is dressed: a wrapper, a time limit, and a
    #: redirection standing between the interpreter and the `<<`
    "env PYTHONPATH=. python3 - <<'EOF'\nimport os\nos.system('pytest bench/tests')\nEOF",
    "timeout 600 python3 - <<'EOF'\nimport os\nos.system('pytest bench/tests')\nEOF",
    "python3 - > out.txt 2>&1 <<'EOF'\nimport os\nos.system('pytest bench/tests')\nEOF",
    #: a body `ast` cannot parse is judged by the shell rule, line by line
    "python3 - <<EOF\nimport os\nprint($HOME)\nos.system('python3 -m pytest $ARGS')\nEOF",
    #: ★ DEFECT (9), 2026-12-15: THE BODY IS WRITTEN TO A FILE AND THE FILE IS RUN.
    #: Every arm below returned False before the repair.
    "cat > /tmp/sweep.py <<'EOF'\nimport subprocess, sys\nsubprocess.run([sys.executable, '-m', 'pytest', '-q', 'bench/tests/test_a.py'])\nEOF\npython3 /tmp/sweep.py",
    "S=/tmp/scratch && cat > $S/land.sh <<'SH'\ngit commit -m x\nSH\nbash $S/land.sh",
    "cd /repo && cat > /tmp/s.py <<'EOF'\nimport os\nos.system('python3 -m pytest -q')\nEOF\nnohup python3 -u /tmp/s.py > /tmp/s.log 2>&1",
    "tee /tmp/t.py <<'EOF' > /dev/null\nimport subprocess\nsubprocess.run(['python3', 'scripts/dev_board_2026-11-26.py'])\nEOF\npython3 /tmp/t.py",
    #: the arm that makes the python/shell answer REACH something: `pytest` alone is a
    #: valid Python expression that starts nothing, and a shell command that starts a run
    "cat > /tmp/run.sh <<'SH'\npytest\nSH\nsh /tmp/run.sh",
)
_MATRIX_PASS = (
    "ps aux | grep pytest",
    "echo pytest",
    "grep -rn pytest .",
    "python3 -m pytest --help",
    "git commit --help",
    "cat bench/logs/pytest.log",
    "ls -la scripts/dev_board_2026-11-26.py",
    "git log --oneline -5",
    "git grep -l cdsfl_sv.py",
    "wc -l bench/tools/run_simulated_resumable_2026-11-08.py",
    #: ★ DEFECT (4)'s arms. The first is the exact shape that refused this
    #: file's own author: a heredoc whose PROSE carries the words. The others
    #: cover an unquoted delimiter, a tab-stripped `<<-`, an arbitrary
    #: delimiter word, and a heavy name appearing only inside quoted data.
    "cat > brief.txt <<'EOF'\nNever run a git commit.\nEOF",
    "cat > brief.txt <<EOF\nNever run a git commit.\nEOF",
    "cat > brief.txt <<-END\n\tnever run pytest here\nEND",
    "cat > b.md <<'MARKER'\nrun pytest and git commit\nMARKER",
    "printf '%s' 'python3 -m pytest' > note.txt",
    #: ★ DEFECT (5)'s MUST-NOT side: a script path that appears as DATA inside
    #: another command's argument is not an invocation. These 3 are the exact
    #: commands this gate wrongly refused its own author on 2026-11-29.
    "python3 -c \"import ast; ast.parse(open('/tmp/chunked_suite_v2.py').read())\"",
    "python3 -c \"print('dev_board_2026-11-26.py')\"",
    "python3 -c \"x = 'pytest'\"",
    "sed -n '1,40p' scripts/cdsfl_sv.py",
    "python3 /tmp/gate_check.py /tmp/wf.js",
    #: ★ DEFECTS (6) AND (7). The first 3 are quoted PROGRAM TEXT torn apart by a
    #: quote-blind splitter. The last 3 are the stop and the diagnosis that a
    #: gate must never refuse -- it blocked exactly these while a run was wedged.
    "ps -ax -o command= | awk '$0 ~ /x/ && $0 !~ /pytest/'",
    "awk '$0 ~ /pytest/ && $0 !~ /awk/' log.txt",
    "grep -v 'git commit' notes.md",
    'pgrep -fl "m pytest"',
    "pkill -KILL -P 123",
    "kill -KILL 456; pgrep -fl python3",
    #: ★ THE ARM THAT MAKES `_A_STOP` REACH SOMETHING. Without it this clause was
    #: an addition nothing reached -- the mutation removing it SURVIVED all 41
    #: arms, because `pgrep` and `pkill` at segment start are already excluded by
    #: `_NOT_A_RUN`. Here the kill is NOT at segment start and the first segment
    #: carries the heavy token, so only the unconditional stop check saves it.
    #: A realistic shape, and the one the additive standard's symmetric half
    #: demands before a clause may stay.
    'for p in $(pgrep -f pytest); do kill -9 $p; done',
    #: ★ DEFECT (8)'s MUST-NOT side: the quoted-mention false positive stays
    #: closed. A program that PRINTS, SEARCHES FOR or WRITES the words runs
    #: nothing, and a body handed to a script is that script's data.
    "python3 - <<'EOF'\nimport re\nprint(re.findall(r'pytest', open('x').read()))\nprint('do not run pytest here')\nEOF",
    "python3 - <<'EOF'\nopen('brief.md','w').write('Do not run pytest. Never git commit.')\nEOF",
    "python3 tools/reader.py <<'EOF'\nrun pytest and git commit\nEOF",
    "python3 - <<'EOF'\nimport subprocess\nsubprocess.run(['grep','-rn','pytest','.'])\nEOF",
    "python3 - <<'EOF'\nimport asyncio\nasync def main(): pass\nasyncio.run(main())\nEOF",
    #: both of these were REFUSED before the repair: a heredoc whose opening line
    #: carried anything after the delimiter was not recognised as one
    "python3 - <<'EOF' | tail -5\nx = 'please run pytest now'\nprint(x)\nEOF",
    "cat <<EOF > brief.txt\nNever run a git commit.\nEOF",
    #: a stop is still never refused, in a shell program or a Python one
    "bash <<'EOF'\npkill -f pytest\nEOF",
    "python3 - <<'EOF'\nimport os, signal\nos.kill(123, signal.SIGKILL)\nEOF",
    "python3 - <<'EOF'\nimport subprocess\nsubprocess.run(['pkill','-f','pytest'])\nEOF",
    #: an unparseable body that only holds the word is still not a run
    "python3 - <<EOF\nprint($HOME)\nx = 'pytest'\nEOF",
    #: ★ DEFECT (9)'s MUST-NOT side: a written file that is run but only MENTIONS
    #: the names, a written file that is never run, and a run of a DIFFERENT file.
    "cat > /tmp/study.py <<'EOF'\nCASES = ['python3 -m pytest bench/tests', 'git commit -m x']\nprint(len(CASES))\nEOF\npython3 /tmp/study.py",
    "cat > /tmp/note.md <<'EOF'\nrun pytest and git commit\nEOF\ncat /tmp/note.md",
    "cat > /tmp/a.py <<'EOF'\nimport os\nos.system('pytest bench/tests')\nEOF\npython3 /tmp/b.py",
)


def _self_check() -> int:
    bad = []
    for c in _MATRIX_GATE:
        if not _is_heavy_command(c):
            bad.append(("MISSED (should gate)", c))
    for c in _MATRIX_PASS:
        if _is_heavy_command(c):
            bad.append(("FALSE POSITIVE (should pass)", c))
    total = len(_MATRIX_GATE) + len(_MATRIX_PASS)
    for why, c in bad:
        print(f"  {why}: {c!r}", file=sys.stderr)
    print(f"bash_heavy_budget self-check: {total - len(bad)}/{total} arms correct")
    return 1 if bad else 0



#: ★ A LAUNCH WHOSE EXIT CODE CANNOT BE THE PAYLOAD'S. Added 2026-12-06.
#:
#: PROVEN BY EXPERIMENT, not supposed. The same payload exiting 2:
#:     nohup payload > log 2>&1 & ; sleep 1; echo ok   -> outer exit 0
#:     payload > log 2>&1                              -> outer exit 2
#: The harness notifies on the OUTER code, so a launch of the first shape
#: reports SUCCESS for a run that refused to start.
#:
#: MEASURED COST, 2026-12-06: a commit board REFUSED TO START at 01:26 because
#: its derived memory ceiling sat below the peak expected at 12 files per chunk.
#: A background-task notification had already reported "completed (exit code
#: 0)". The refusal was not noticed until 02:21 -- 55 minutes in which nothing
#: ran and the session believed a board was in progress. A second instance the
#: same night hid a board that PAUSED at chunk 5 with real exit 1.
#:
#: THE PREDICATE IS ARITHMETIC, NOT A HEURISTIC: if a command backgrounds a
#: payload and then runs anything else, the command's status is the
#: anything-else's. It therefore does NOT read `run_in_background`, a field
#: never observed on a real payload here -- and tonight's lesson is that an
#: unverified assumption IS the defect.
#:
#: IT DOES NOT FIRE on a bare `payload &` with nothing after it, where the exit
#: code genuinely is the launch's own. 8 of 8 cases, including that one and 4
#: other negative controls, were checked before this was installed.
_BACKGROUNDED = re.compile(r"&\s*(?:\n|$)")
_AFTER_BACKGROUND = re.compile(
    r"&\s*\n?\s*(?:sleep|echo|head|tail|cat|while|until|printf|date)\b")


def exit_code_is_not_the_payloads(cmd: str) -> bool:
    """True when this command's exit status cannot be its payload's."""
    if "nohup" not in cmd and not _BACKGROUNDED.search(cmd):
        return False
    return bool(_AFTER_BACKGROUND.search(cmd))


def main() -> int:
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:                                       # noqa: BLE001
        return 0
    cmd = ((payload.get("tool_input") or {}).get("command") or "")
    #: ★ WIRED 2026-11-29. This line used to read
    #: `not _HEAVY.search(cmd) or _NOT_A_RUN.search(cmd)`, which is where
    #: defect (3) lived: an unanchored exclusion anywhere in the line let a
    #: real board run through whenever it was piped into a reader. The
    #: segment-wise predicate replaces BOTH tests, so `_is_heavy_command` is
    #: reached by the only caller that decides anything -- an addition
    #: nothing reaches is not additive, and this project has 11 of those.
    #: ★ CHECKED BEFORE THE HEAVY-COMMAND RETURN, deliberately: a launch whose
    #: exit code is masked need not be heavy, and the 2026-12-06 board that was
    #: lost for 55 minutes would have passed a heaviness test.
    if cmd and exit_code_is_not_the_payloads(cmd):
        print(
            "REFUSED by bash_heavy_budget: THIS LAUNCH'S EXIT CODE CANNOT BE "
            "THE PAYLOAD'S.\n"
            "  The command backgrounds a payload and then runs something else, "
            "so its\n"
            "  status is that something else's. The harness notifies on THAT "
            "code, so a\n"
            "  run which refuses to start is reported as 'completed (exit code "
            "0)'.\n"
            "  MEASURED 2026-12-06: a commit board refused at 01:26 and it was "
            "not\n"
            "  noticed until 02:21 -- 55 minutes, with a success notification "
            "already\n"
            "  delivered for it.\n"
            "  DO THIS INSTEAD: make the payload the command itself and let the "
            "harness\n"
            "  background it --  python3 script.py > log 2>&1  with "
            "run_in_background.\n"
            "  To watch it, arm a Monitor or open a terminal tail in a SEPARATE "
            "call.",
            file=sys.stderr)
        return 2

    if not cmd or not _is_heavy_command(cmd):
        return 0

    live = _running_heavy()
    if not live:
        return 0

    names = "; ".join(f"pid {p} up {e}: {c}" for p, e, c in live[:3])
    print(
        "REFUSED by bash_heavy_budget: a heavy process is ALREADY RUNNING and "
        "this machine holds 1 at a time.\n"
        f"  running now: {names}\n"
        f"  {_derived()}\n"
        "  ON 2026-11-29 TWO CONCURRENT pytest TREES PRECEDED A WindowServer "
        "WATCHDOG KILL at 14:17:51 UTC, 40 s unresponsive, thermal Nominal. He "
        "lost every open application.\n"
        "  DO THIS INSTEAD: wait for the running process to finish, then launch "
        "yours. If you genuinely must overlap, say so to him first and get his "
        "word -- his machine is a fixed resource (his ruling, 2026-10-11).",
        file=sys.stderr)
    return 2


if __name__ == "__main__":
    if "--self-check" in sys.argv:
        raise SystemExit(_self_check())
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception:                                       # noqa: BLE001
        raise SystemExit(0)        # a broken gate must never fell a session
