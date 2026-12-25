# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 18c2f6799a2c0cc925b71fa7a9fd68e6bef83b275f10661cc445be1943321dd8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION D(b), seat `fable` fork C, 2026-12-24.

`bench/tests/test_target_mutation_blast_radius_2026-09-10.py::TestTheAnswerToB::
test_the_file_has_only_the_sizes_its_record_accounts_for` asserts that bench/dm/_memory.py has
had EXACTLY 2 byte sizes in every commit on every ref. bench/dm/_memory.py is the target proposed
first for B20. So the first COMMIT of any repair that changes its size by 1 byte turns the board
red, with no fault in the code.

Played in a made-up repository (this copy has no .git): the REAL test method is called on the
REAL script, whose REPO is the made-up repository. The history there holds the real file and 1
older size, as his history does by the test's own figures (2 sizes, 20605 among them).

usage: python3 -B <this file> <project folder>
exit 1 and FALSIFIED when the committed repair turns the test red; exit 0 otherwise.
"""
import importlib.util
import os
import pathlib
import subprocess
import sys
import tempfile

PROJECT = pathlib.Path(sys.argv[1]).resolve()
sys.path[:0] = [str(PROJECT), str(PROJECT / "bench"), str(PROJECT / "bench" / "tests")]
NAME = "test_target_mutation_blast_radius_2026-09-10.py"
spec = importlib.util.spec_from_file_location("blast_test", PROJECT / "bench/tests" / NAME)
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)


def git(root, *words, when):
    env = {**os.environ, "GIT_COMMITTER_DATE": when, "GIT_AUTHOR_DATE": when}
    subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@localhost", *words],
                   cwd=root, env=env, check=True, capture_output=True)


def asked(br):
    try:
        T.TestTheAnswerToB().test_the_file_has_only_the_sizes_its_record_accounts_for(br)
        return "PASSES"
    except AssertionError as e:
        return f"FAILS: {str(e)[:150]}"


with tempfile.TemporaryDirectory(prefix="qd_b1_") as tmp:
    root = pathlib.Path(tmp)
    (root / "scripts").mkdir()
    (root / "bench" / "dm").mkdir(parents=True)
    script = root / "scripts" / "target_mutation_blast_radius_2026-09-10.py"
    script.write_bytes((PROJECT / "scripts" / script.name).read_bytes())
    real = (PROJECT / "bench/dm/_memory.py").read_bytes()
    target = root / "bench/dm/_memory.py"
    git(root, "init", "-q", when="2026-08-01T00:00:00Z")
    target.write_bytes(real[:-40])                         # an older size
    git(root, "add", "-A", when="2026-08-01T00:00:00Z")
    git(root, "commit", "-q", "-m", "older", when="2026-08-01T00:00:00Z")
    target.write_bytes(real)                               # today's: 20605 bytes
    git(root, "add", "-A", when="2026-09-17T16:27:57Z")
    git(root, "commit", "-q", "-m", "today", when="2026-09-17T16:27:57Z")

    spec = importlib.util.spec_from_file_location("blast_radius_tiny", script)
    br = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(br)
    assert br.REPO == root.resolve() or br.REPO.resolve() == root.resolve(), br.REPO
    before = asked(br)
    print(f"the history as it is said to be ({sorted(set(br.committed_sizes('bench/dm/_memory.py')))}): {before}")

    target.write_bytes(real + b"# a repair of 1 line, as the run would fold in\n")
    git(root, "add", "-A", when="2026-12-27T10:00:00Z")
    git(root, "commit", "-q", "-m", "the repair B20 found", when="2026-12-27T10:00:00Z")
    after = asked(br)
    print(f"after 1 commit of a repair to the target ({sorted(set(br.committed_sizes('bench/dm/_memory.py')))}): {after}")

assert before == "PASSES", before
if after.startswith("FAILS"):
    print("FALSIFIED: the first committed repair of bench/dm/_memory.py turns this test red, "
          "with no fault in the code")
    raise SystemExit(1)
print("NOT FALSIFIED: the test still passes after a committed repair")
