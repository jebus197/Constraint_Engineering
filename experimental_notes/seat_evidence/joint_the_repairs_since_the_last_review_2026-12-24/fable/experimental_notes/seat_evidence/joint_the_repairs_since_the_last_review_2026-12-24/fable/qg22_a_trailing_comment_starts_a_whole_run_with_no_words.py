# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 12721eabf073d52dd46a20dc67d860dbb8819e9c841f7d7554739d3b0172f6d1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""qg22: a comment after the command is read as "a part of it", so no words are asked.

The real `hooks/chunk_the_board.py` is loaded by path, in a stand-in project laid out
as his is (HOME is a new temporary folder). No runner is launched and no pytest starts.

FALSIFIER. Item 22 says the hook "refuses any command that would start a whole board
or a whole suite unless it quotes his own words". The shell drops everything after
` #`, so each command below reaches the runner with NO argument and starts the whole
run. It prints FALSIFIED if the hook allows any of them with no words quoted.

usage: python3 -B qg22_a_trailing_comment_starts_a_whole_run_with_no_words.py <repository root>
"""
import importlib.util, os, pathlib, shlex, shutil, sys, tempfile

ROOT = pathlib.Path(sys.argv[1]).resolve()
HOME = pathlib.Path(tempfile.mkdtemp(prefix="qg22_home_")).resolve()
os.environ["HOME"] = str(HOME)
TINY = HOME / "Developer_Projects" / "Constraint_Engineering"
(TINY / "bench" / "tests").mkdir(parents=True)
(TINY / "bench" / "tests" / "test_alpha.py").write_text("", encoding="utf-8")
os.chdir(TINY)
spec = importlib.util.spec_from_file_location("hook", ROOT / "hooks" / "chunk_the_board.py")
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)

BARE = ["python3 scripts/chunked_suite_2026-11-30.py",
        "python3 scripts/chunked_board_2026-11-30.py",
        "python3 scripts/chunked_board_2026-11-30.py --resume-from auto",
        "CDSFL_MONOLITHIC_OK=1 python3 -m pytest bench/tests/ -q"]
COMMENTS = ["# after the repair to bench/tests/test_alpha.py",
            "# the whole of it, not --only",
            "# see --help for the flags",
            "# as --list showed"]
allowed = 0
for bare in BARE:
    code, _ = hook.verdict(bare, None)
    kinds = sorted(hook._would_start(hook._executed(bare), hook._whole_suite(hook._executed(bare))))
    print(f"{'REFUSED' if code == 2 else 'allowed'}  starts {kinds}  {bare}")
    assert code == 2, "the bare command must be refused, or this check shows nothing"
    for c in COMMENTS:
        cmd = f"{bare}  {c}"
        #: what the shell hands the program: the comment is not among its arguments
        argv = shlex.split(cmd, comments=True)
        assert argv == shlex.split(bare), argv
        segs = hook._executed(cmd)
        code, _ = hook.verdict(cmd, None)
        kinds = sorted(hook._would_start(segs, hook._whole_suite(segs)))
        allowed += code == 0
        print(f"    {'REFUSED' if code == 2 else 'allowed'}  starts {kinds}  ...  {c}")
print()
n = len(BARE) * len(COMMENTS)
print(f"{allowed} of {n} commands that start a whole run are allowed with no words quoted")
print("FALSIFIED: a comment naming a test file, --only, --help or --list stands in for his words"
      if allowed else "NOT FALSIFIED: every one is refused")
shutil.rmtree(HOME, ignore_errors=True)
