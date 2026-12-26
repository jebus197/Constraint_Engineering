# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'cy_and_gates_2026-12-01_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 327d1d79d95cb43675b2b4d1773e703dfbbc89ebd2a2972658288d7c2952ba81
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Does the B217 lock in hooks/pre-commit bind across the scopes it claims?

Drives the hook's OWN lock block (sliced by the guard's `_slice_live_lock`,
not retyped) inside real scratch git repositories:
  A. board live in repository X; hook in UNRELATED repository Y  -> must get the lock
  B. board live in X; 2nd board in X with a different TMPDIR      -> must be refused
  C. board live in X; 2nd board in a linked WORKTREE of X         -> must be refused
Prints FALSIFIED and exits 1 on any wrong outcome. `--hook <path>` selects the hook.
"""
import importlib.util, os, pathlib, subprocess, sys, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "lock_guard", HERE.parent / "bench" / "tests" / "test_the_board_lock_binds_2026-12-01.py")
G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
if "--hook" in sys.argv:
    G.HOOK = pathlib.Path(sys.argv[sys.argv.index("--hook") + 1])

def git(cwd, *a):
    subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True,
                   env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                        "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})

bad = []
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d).resolve()
    h = d / "harness.sh"; h.write_text(G.HARNESS % G._slice_live_lock()); h.chmod(0o755)
    x, y, wt = d / "x", d / "y", d / "x_worktree"
    for r in (x, y):
        r.mkdir(); git(r, "init", "-q"); git(r, "commit", "-q", "--allow-empty", "-m", "i")
    git(x, "worktree", "add", "-q", str(wt))
    t1, t2 = d / "t1", d / "t2"; t1.mkdir(); t2.mkdir()
    for label, cwd, tmp, want in (("A unrelated repository", y, t1, "GOT_THE_LOCK"),
                                  ("B same repository, other TMPDIR", x, t2, "REFUSED"),
                                  ("C linked worktree of the same repository", wt, t1, "REFUSED")):
        holder = subprocess.Popen(["/bin/sh", str(h)], cwd=x, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True,
                                  env={**os.environ, "TMPDIR": str(t1), "HOLD": "4"})
        time.sleep(1.0)
        r = subprocess.run(["/bin/sh", str(h)], cwd=cwd, capture_output=True, text=True,
                           env={**os.environ, "TMPDIR": str(tmp)})
        got = "GOT_THE_LOCK" if "GOT_THE_LOCK" in r.stdout else \
              "REFUSED" if "concurrent-board" in r.stdout + r.stderr else "?" + r.stdout + r.stderr
        hout = holder.communicate()[0]
        assert "GOT_THE_LOCK" in hout, "harness error, the 1st board never held: " + hout
        ok = got == want
        print(f"{label}: 2nd board {got}{'' if ok else '   <-- WRONG, wanted ' + want}")
        if not ok:
            bad.append(label[0])
if bad:
    print(f"FALSIFIED: the lock's scope is wrong on {bad}"); sys.exit(1)
print("clean")
