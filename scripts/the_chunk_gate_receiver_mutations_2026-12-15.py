# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_batch_and_the_heredoc_class_2026-12-15', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 907177d1696deea3c0be36d080a0cc3022728ccdabc125d81260a9d6a66339db
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. EDITED 2026-12-23, 1 thing: the tests it
# drives were folded into the board's own file on 2026-12-15, so it opened a file that is not there.
#!/usr/bin/env python3
"""Do the chunk gate's own tests go RED when the rule is undone?

A guard that cannot fail is not a guard. Each mutant below undoes 1 part of the
receiver-aware rule in `hooks/chunk_the_board.py` and names the 1 test that
must then fail. The run is GREEN only if the baseline passes every test AND
every mutant turns its named test red.

★ NOTHING IN THE TREE IS EDITED, AND THE LIVE HOOK IS NEVER TOUCHED. A mutant is
a 12-line stub written to a temporary directory: it loads the real hook as a
module, replaces 1 attribute on the LOADED OBJECT, and calls the hook's own
`main()`. The subject on disk stays byte-identical, so a run that is killed
half way leaves nothing to restore. (`scripts/the_cy_gate_mutations_2026-12-09.py`
rewrites the hook in place and restores it in a `finally`, which a SIGKILL does
not run; that hazard is why this one does not.)

★ NO TEXT ANCHOR IS TYPED. A text mutant needs a line of the subject copied into
the harness, and a later edit that duplicates or rewords that line leaves the
mutant testing nothing. Each mutant here names an ATTRIBUTE, and refuses with
exit 3 if the subject does not have it.

    python3 scripts/the_chunk_gate_receiver_mutations_2026-12-15.py [HOOK]
It runs no pytest: the test file's functions are called directly.
"""
from __future__ import annotations

import argparse
import importlib.util
import pathlib
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
GUARD = REPO / "bench" / "tests" / "test_the_board_and_suite_are_chunked_2026-11-30.py"

STUB = '''import importlib.util, re, sys
spec = importlib.util.spec_from_file_location("_ctb_mutant", {real!r})
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
bhb = m._sibling()
NEVER = re.compile(r"(?!x)x")
for owner, name in {needs!r}:
    if not hasattr(m if owner == "hook" else bhb, name):
        sys.exit(3)
{mutation}
sys.exit(m.main())
'''

#: (what is undone, attributes it needs, the mutation, the test that must fail)
MUTANTS = [
    ("a body written to a file and run is read as data again",
     [("sibling", "_written_then_run")],
     "bhb._written_then_run = lambda *a: ''",
     "test_every_real_launch_is_still_refused"),
    ("a substitution in a reader's arguments, or an unquoted body, is no longer kept",
     [("hook", "_SUBSTITUTION")],
     "m._SUBSTITUTION = NEVER",
     "test_every_real_launch_is_still_refused"),
    ("the reader list is borrowed from the sibling, so `env` excuses a launch",
     [("hook", "_READER"), ("sibling", "_NOT_A_RUN")],
     "m._READER = bhb._NOT_A_RUN",
     "test_every_real_launch_is_still_refused"),
    ("a Python program's spawned commands are not read",
     [("hook", "_python_spawns")],
     "m._python_spawns = lambda source, bhb: []",
     "test_every_real_launch_is_still_refused"),
    ("no heredoc body is ever a program",
     [("sibling", "_executor"), ("sibling", "_written_then_run")],
     "bhb._executor = lambda c, r: ''\nbhb._written_then_run = lambda *a: ''",
     "test_every_real_launch_is_still_refused"),
    ("the derivation fails into SILENCE instead of the raw rule",
     [("hook", "_executed")],
     "m._executed = lambda cmd: []",
     "test_every_real_launch_is_still_refused"),
    ("`bash -c '<program>'` is not opened",
     [("hook", "_shell_c_program")],
     "m._shell_c_program = lambda seg: None",
     "test_a_launch_spelled_in_single_quotes_is_refused_too"),
    ("a reader's quoted pattern counts as a launch again",
     [("hook", "_READER")],
     "m._READER = NEVER",
     "test_text_that_is_written_or_read_is_never_refused"),
    ("a Python program is judged as raw text again",
     [("hook", "_python_spawns")],
     "m._python_spawns = lambda source, bhb: [re.sub(r'[\\[\\](),]', ' ', source)]",
     "test_text_that_is_written_or_read_is_never_refused"),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("hook", nargs="?", default=str(REPO / "hooks" / "chunk_the_board.py"))
    a = ap.parse_args()
    real = pathlib.Path(a.hook).resolve()
    spec = importlib.util.spec_from_file_location("_chunk_gate_guard", GUARD)
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    tests = sorted(n for n in dir(guard) if n.startswith("test_"))

    guard.SUBJECT = real
    for name in tests:
        try:
            getattr(guard, name)()
        except AssertionError as exc:
            print(f"REFUSING: the baseline is red at {name} before any mutation, so "
                  f"nothing below would be attributable.\n  {str(exc)[:300]}",
                  file=sys.stderr)
            return 2
    print(f"baseline GREEN: {len(tests)} tests on {real}")

    red = 0
    with tempfile.TemporaryDirectory() as d:
        for i, (what, needs, mutation, must_fail) in enumerate(MUTANTS, 1):
            stub = pathlib.Path(d) / f"mutant_{i}.py"
            stub.write_text(STUB.format(real=str(real), needs=needs, mutation=mutation),
                            encoding="utf-8")
            code, _ = guard.ask("true", stub)
            if code == 3:
                print(f"  [UNRESOLVED] M{i} {what}: the subject lacks an attribute it "
                      f"names -- this mutant tested NOTHING", file=sys.stderr)
                return 3
            guard.SUBJECT = stub
            try:
                getattr(guard, must_fail)()
            except AssertionError as exc:
                red += 1
                print(f"  [RED -- caught] M{i} {what}\n      {must_fail}: {str(exc)[:150]}")
            else:
                print(f"  [GREEN -- HOLE] M{i} {what}\n      {must_fail} did not notice")
    print(f"\n{red} of {len(MUTANTS)} mutants turn their named test red")
    return 0 if red == len(MUTANTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
