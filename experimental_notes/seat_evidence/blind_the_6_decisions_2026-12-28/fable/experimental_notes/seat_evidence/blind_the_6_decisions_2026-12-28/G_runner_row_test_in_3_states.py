# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 16246f81350199585bd1f65f50d12cb2ce4c942264b7146a9fd43e46d1fdcf1c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable: the new test of the runner's record must hold in every state the tree can stand in:
(1) the runner WITHOUT the waiting patch (what stands after "lands now"), (2) the runner as dispatched (patch applied),
(3) the runner with my 4 lines. Works on private copies under a scratch folder; the tree is not touched."""
import importlib.util, os, pathlib, shutil, subprocess, sys, tempfile
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
spec = importlib.util.spec_from_file_location("t", REPO / "bench/tests/test_score_exam.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
scratch = pathlib.Path(tempfile.mkdtemp(prefix="fable_G_"))
(scratch / "bench").mkdir()
head = scratch / "bench/reference_runner_v3.py"
shutil.copy("/tmp/fable_RR_as_dispatched.py", head)
patch = (REPO / "experimental_notes/evidence/the_6_decisions_2026-12-28/runner_waiting_new.patch").read_text(encoding="utf-8")
parts = ["diff --git" + p for p in patch.split("diff --git")[1:]]
rr = [p for p in parts if p.splitlines()[0].endswith("b/bench/reference_runner_v3.py")]
(scratch / "rr.patch").write_text("".join(rr), encoding="utf-8")
done = subprocess.run(["patch", "-R", "-p1", "-s", "-d", str(scratch), "-i", str(scratch / "rr.patch")], capture_output=True, text=True)
print("the waiting patch taken back out of a private copy of the runner: exit", done.returncode, done.stdout.strip()[:200], done.stderr.strip()[:200])
for name, path in (("runner without the waiting patch", head), ("runner as dispatched", pathlib.Path("/tmp/fable_RR_as_dispatched.py")),
                   ("runner with my 4 lines", REPO / "bench/reference_runner_v3.py")):
    try:
        T.TestThePassMark().test_the_runner_names_the_specialist_beside_the_cut_evidence(runner_file=path)
        print(f"{name}: the test PASSES ('specialist' in the record: {chr(34) + 'specialist' + chr(34) + ': (getattr' in path.read_text(encoding='utf-8')})")
    except Exception as exc:                                    # the output names it; nothing is swallowed
        print(f"{name}: the test FAILS: {type(exc).__name__}: {str(exc)[:200]}")
