# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e21bba159748e9ab8da11a0d0bfeb458b015570524c8628910311dbb91635457
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QF10. `scripts/build_decisions_file_2026-11-07.py` WRITES "read from the project's own
records at commit <sha>". THE COMMIT CHECK NOW RUNS IT (`hooks/pre-commit`, with `--write
--if-changed`), AND WHILE A COMMIT IS BEING CHECKED `HEAD` IS STILL ITS PARENT.

1. In this copy, which has no git history, the sentence is written with no commit in it.
2. In a tiny git repository of its own, a stand-in for the commit check calls the program's
   own `render` (0 decisions, so nothing else is read) while a commit is being made, and
   the commit named in the sentence is compared with the commit the check was for.
Nothing in the project is written. Exit 1 with FALSIFIED if the sentence names a commit
other than the one whose records it was made from, or none.
"""
import importlib.util
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qf_common as Q

before = Q.real_digests()
PROG = Q.REPO / "scripts" / "build_decisions_file_2026-11-07.py"
LOADER = (
    "import importlib.util, pathlib, sys\n"
    f"sys.path.insert(0, {str(Q.REPO / 'scripts')!r}); sys.path.insert(0, {str(Q.REPO)!r})\n"
    f"spec = importlib.util.spec_from_file_location('qf_bd', {str(PROG)!r})\n"
    "bd = importlib.util.module_from_spec(spec); sys.modules['qf_bd'] = bd\n"
    "spec.loader.exec_module(bd)\n")

exec(LOADER)                                                   # noqa: S102 -- loads `bd`
here = bd.render(None, [], spoken=False)                       # noqa: F821
line = next(l for l in here.splitlines() if l.startswith("None."))
named = re.search(r"at commit (\S*) on ", line)
print(f"1. in this copy (no git history): {line!r}")
print(f"   the commit it names: {named.group(1)!r}")
bad = not (named and re.fullmatch(r"[0-9a-f]{7,40}", named.group(1)))

ENV = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
       "GIT_AUTHOR_NAME": "qf", "GIT_AUTHOR_EMAIL": "qf@example.invalid",
       "GIT_COMMITTER_NAME": "qf", "GIT_COMMITTER_EMAIL": "qf@example.invalid"}
d = pathlib.Path(tempfile.mkdtemp(prefix="qf_fable_dec_")).resolve()
try:
    def git(*a):
        r = subprocess.run(["git", *a], cwd=d, env=ENV, capture_output=True, text=True)
        assert r.returncode == 0, (a, r.stderr)
        return r.stdout.strip()
    git("init", "-q")
    (d / "records.txt").write_text("the records as the 1st commit leaves them\n")
    git("add", "records.txt"); git("commit", "-q", "-m", "first")
    out = d / "written_by_the_check.txt"
    snippet = d / "stand_in_for_the_commit_check.py"
    snippet.write_text(LOADER + "bd.REPO = pathlib.Path.cwd()\n"
                       f"pathlib.Path({str(out)!r}).write_text(bd.render(None, [], spoken=False))\n")
    hook = d / ".git" / "hooks" / "pre-commit"
    hook.write_text(f"#!/bin/sh\nexec {sys.executable} -B {snippet}\n")
    hook.chmod(0o755)
    (d / "records.txt").write_text("the records as the 2nd commit leaves them\n")
    git("add", "records.txt"); git("commit", "-q", "-m", "second")
    made_for, parent = git("rev-parse", "--short", "HEAD"), git("rev-parse", "--short", "HEAD~1")
    line2 = next(l for l in out.read_text().splitlines() if l.startswith("None."))
    said = re.search(r"at commit (\S*) on ", line2).group(1)
    print(f"2. written while the 2nd commit was being checked: {line2!r}")
    print(f"   the commit it names: {said}; the commit the check was for: {made_for}; "
          f"its parent: {parent}")
    print(f"   records at the named commit: {git('show', said + ':records.txt')!r}; "
          f"records the check ran on: {(d / 'records.txt').read_text().strip()!r}")
    bad = bad or said != made_for
finally:
    shutil.rmtree(d, ignore_errors=True)
Q.guard(before)
if bad:
    print("FALSIFIED")
    raise SystemExit(1)
print("NOT FALSIFIED")
