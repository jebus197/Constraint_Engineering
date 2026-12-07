# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'chunked_recordability_2026-12-06_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b207fba9a269ac1f575e668caa94fe6d17ac658532794085142793ca33572a4a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Does `source_digest` move when a panel round harvests a seat file?

`bench/tests/test_a_foldback_credits_the_origin_not_the_copy_2026-11-02.py`
walks `experimental_notes/seat_evidence/**/*.py` and asserts on their BODIES.
That folder is not gitignored, so git reports a new file there. This script
imports the REAL `suite_record`, points it at a scratch git repository holding
the real `.gitignore`, writes a seat file, and checks the digest. Prints
FALSIFIED when the digest does not move, i.e. a stitch would accept a chunk whose
guard read a population that has since changed.
"""
import importlib.util, pathlib, shutil, subprocess, sys, tempfile

REAL = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("_sr", REAL / "scripts" / "suite_record.py")
sr = importlib.util.module_from_spec(spec)
sys.path.insert(0, str(REAL / "scripts"))
spec.loader.exec_module(sr)

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    shutil.copy(REAL / ".gitignore", d / ".gitignore")
    (d / "x.py").write_text("x = 1\n")
    g = lambda *a: subprocess.run(["git", *a], cwd=d, check=True, capture_output=True)
    g("init", "-q"); g("add", "-A")
    g("-c", "user.email=a@b", "-c", "user.name=a", "commit", "-qm", "init")
    sr.REPO = d
    sr.OUT_OF_TREE_INPUTS = ()          # isolate the in-tree route
    before = sr.source_digest()
    seat = d / "experimental_notes" / "seat_evidence" / "rnd" / "fable" / "scripts"
    seat.mkdir(parents=True)
    (seat / "f.py").write_text("# seat fable round rnd\nprint(1)\n")
    ignored = subprocess.run(["git", "check-ignore", "-q", str(seat / "f.py")],
                             cwd=d).returncode == 0
    reported = "seat_evidence" in subprocess.run(
        ["git", "status", "--porcelain", "-uall"], cwd=d,
        capture_output=True, text=True).stdout
    after = sr.source_digest()
    print(f"gitignored={ignored} git_reports_it={reported} "
          f"digest_before={before} digest_after={after}")
    if reported and before == after:
        print("FALSIFIED: git sees the harvested seat file, the digest does not")
        sys.exit(1)
    print("digest moved (or git cannot see the file): not falsified")
