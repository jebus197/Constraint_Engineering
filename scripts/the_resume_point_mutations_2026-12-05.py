#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED
"""REVERT EACH HALF OF FIX 7 AND CONFIRM ITS GUARD GOES RED.

A guard that passes is not evidence the fix works; it is evidence the guard runs.
What makes it evidence is that UNDOING the fix turns it red. Measured 2026-11-04:
2 of 5 misses in an earlier harness were defects in the PROBE and not the subject.

★ ANCHORS ARE DERIVED FROM THE SUBJECT, NEVER TYPED. Each mutation locates its
target by reading the live file and asserting the anchor occurs exactly once; an
anchor that has moved makes the harness REFUSE rather than silently apply 0
mutations and report 0 misses, which is the shape of a vacuous pass.

★ IT RESTORES IN A `finally`, AND VERIFIES BYTE-IDENTITY AFTERWARDS, because 1
of these files is the live commit hook and a crash mid-run would leave the gate
broken for every later commit.

HYPOTHESIS: every substantive half of fix 7 is covered by a predicate that
fails without it.
FALSIFIED BY: a mutation the guard does not notice. Each such miss is printed
and the script exits 2.
WHY NOT ONE CONTEXT: not applicable; this runs in one.
"""
from __future__ import annotations

import hashlib
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
GUARDFILE = "bench/tests/test_the_gate_failure_is_a_resume_point_2026-12-05.py"

CY = "scripts/cy_resume_2026-12-01.py"
CB = "scripts/chunked_board_2026-11-30.py"
HOOK = "hooks/pre-commit"
#: ★ ADDED 2026-12-05: the run-marker half of fix 7 lives in the PRODUCER,
#: and the first falsifier written for it tested the READER instead -- the
#: recorded failure `verify the deciding layer`.
CS = "scripts/chunked_suite_2026-11-30.py"

#: (name, file, anchor-that-must-occur-once, replacement)
MUTATIONS = [
    ("stage-awareness removed: any naming row wins", CY,
     'if why in pre:\n            continue                        # the board never ran on this row',
     'if why in pre:\n            pass                            # MUTATED: no longer skipped'),
    ("a passing board no longer retires the position", CY,
     'if r.get("exit") in (0, None):\n            last = ("passed", "")\n            continue',
     'if r.get("exit") in (0, None):\n            continue  # MUTATED'),
    ("chunk index off by one", CY,
     'return i // chunk + 1',
     'return i // chunk if i >= chunk else 1  # MUTATED'),
    ("the full-re-run warning is dropped", CY,
     '"; and no chunked failure log -- this is a FULL re-run, not a resume"',
     '"; nothing further"  # MUTATED'),
    ("resume_point indexes without a population", CY,
     '    if files is None:\n        return 1, (why + ", but no population was supplied',
     '    if False:\n        return 1, (why + ", but no population was supplied'),
    ("a corrupt ledger row becomes fatal", CY,
     'except (ValueError, TypeError):\n            #: A corrupt row is SKIPPED',
     'except (KeyboardInterrupt,):  # MUTATED\n            #: A corrupt row is SKIPPED'),
    ("stage_split stops deriving and answers a fixed set", CY,
     '    return frozenset(pre), board',
     '    return frozenset({"note-lint-ratchet-worsened", "concurrent-board"}), "cheap-guards-red"  # MUTATED'),
    ("--resume-from auto no longer resolves", CB,
     'if str(a.resume_from).strip().lower() == "auto":',
     'if False:  # MUTATED'),
    ("--resume-from stops refusing a malformed value", CB,
     '        if a.resume_from < 1:',
     '        if False:  # MUTATED'),
    ("the hook stops advising a resume", HOOK,
     '        echo "pre-commit: RESUME RATHER THAN RE-RUN. The first failing guard was" >&2',
     '        : # MUTATED'),

    #: ★ THE RUN-MARKER HALF. Without a marker a CLEAN run appends nothing, so
    #: the previously paused run's failing chunk stays the answer and `auto`
    #: re-runs a chunk already repaired -- or worse, SKIPS the chunks before it.
    ("the run marker is never written", CS,
     '_FAILLOG.write("=== RUN " + time.strftime("%Y-%m-%dT%H:%M:%S%z")\n'
     '                       + " chunk=" + str(CHUNK) + " start=" + str(START) + " ===\\n")',
     'pass  # MUTATED: no run marker is written at all'),
    ("the marker is written but never flushed", CS,
     '        _FAILLOG.flush()\n    return _FAILLOG',
     '        pass  # MUTATED: unflushed, so a killed run loses the stamp\n    return _FAILLOG'),
    ("the stamp is removed from main()", CS,
     '        faillog()\n        say_where("running", of=len(chunks))',
     '        pass  # MUTATED: no stamp\n        say_where("running", of=len(chunks))'),
    ("the stamp becomes conditional", CS,
     '        faillog()\n        say_where("running", of=len(chunks))',
     '        if _ONLY:  # MUTATED: gated, so a full sweep never stamps\n            faillog()\n        say_where("running", of=len(chunks))'),
    ("the stamp moves ahead of the refusals", CS,
     '    global START\n    if not shutil.which("vm_stat"):',
     '    global START\n    faillog()  # MUTATED: stamps before a run that may refuse\n    if not shutil.which("vm_stat"):'),
    ("the handle is re-opened and re-stamped on every call", CS,
     '    global _FAILLOG\n    if _FAILLOG is None:',
     '    global _FAILLOG\n    if True:  # MUTATED: restamps per call'),
    ("the stamp happens at import", CS,
     'FAILLOG_PATH = FAILLOG_DIR / "suite_chunked_failures.log"',
     'FAILLOG_PATH = FAILLOG_DIR / "suite_chunked_failures.log"\nFAILLOG_PATH.parent.mkdir(parents=True, exist_ok=True)\nFAILLOG_PATH.write_text("=== RUN import-time ===\\n")  # MUTATED'),
]


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def guard_is_red() -> bool:
    r = subprocess.run([sys.executable, "-m", "pytest", GUARDFILE, "-q", "-x"],
                       cwd=str(REPO), capture_output=True, text=True)
    return r.returncode != 0


def main() -> int:
    targets = sorted({m[1] for m in MUTATIONS})
    originals = {t: (REPO / t).read_bytes() for t in targets}
    before = {t: sha(REPO / t) for t in targets}

    if guard_is_red():
        print("REFUSING: the guard is ALREADY RED on the unmutated tree, so no "
              "mutation below could be attributed to anything.", file=sys.stderr)
        return 2
    print("baseline: the guard is GREEN on the unmutated tree\n")

    red, missed = 0, []
    try:
        for i, (name, rel, anchor, repl) in enumerate(MUTATIONS, 1):
            p = REPO / rel
            text = p.read_text(encoding="utf-8")
            n = text.count(anchor)
            if n != 1:
                print(f"REFUSING: anchor for mutation {i} ({name}) occurs {n} "
                      f"times in {rel}; a harness that cannot find its target "
                      f"reports 0 misses for the wrong reason.", file=sys.stderr)
                return 2
            p.write_text(text.replace(anchor, repl), encoding="utf-8")
            caught = guard_is_red()
            p.write_bytes(originals[rel])
            print(f"  {i:2d}. {'RED  ' if caught else 'MISS '} {name}")
            if caught:
                red += 1
            else:
                missed.append(name)
    finally:
        for t in targets:
            (REPO / t).write_bytes(originals[t])
        after = {t: sha(REPO / t) for t in targets}
        for t in targets:
            assert before[t] == after[t], f"RESTORE FAILED for {t}"
        print(f"\nall {len(targets)} mutated file(s) restored byte-identically")

    print(f"\n{red} of {len(MUTATIONS)} mutations turned the guard RED")
    if missed:
        print("\nUNCOVERED -- the guard does not notice these:")
        for m in missed:
            print(f"  {m}")
        return 2
    print("Every substantive half of fix 7 is covered by a predicate that fails "
          "without it.")
    return 0


if __name__ == "__main__":
    #: ★ A `--help` MUST NOT RUN THIS. The script WRITES: it mutates tracked
    #: files IN PLACE -- hooks/pre-commit among them -- and restores them
    #: afterwards, so an interrupted `--help` run would leave the live commit
    #: hook mutated. Added 2026-12-06: the file was UNTRACKED, so `git ls-files`
    #: excluded it from both help-guard populations and they were green only
    #: for that reason; staging it would have redded 2 guards at once. This is
    #: the form scripts/the_restore_mutations_2026-11-22.py:137-144 carries and
    #: the one the widened matcher credits -- the sys.path.insert is derived
    #: from __file__, which is what stops the swallowed ImportError being
    #: discounted as an unreachable call.
    sys.path.insert(0, str(REPO / "scripts"))
    try:
        from _cli_help import answer_help
        answer_help(__doc__, __file__)
    except ImportError:
        pass
    raise SystemExit(main())
