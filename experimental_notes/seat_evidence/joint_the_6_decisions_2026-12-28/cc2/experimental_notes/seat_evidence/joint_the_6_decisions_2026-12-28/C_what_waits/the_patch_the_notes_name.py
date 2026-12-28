# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cae50c5df538e30cae3b2d12e2f7bc938b9656a6fbb12364802e0f5cb87a73c9
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER, seat cc2, joint 2026-12-28, question C: do the texts a January session follows name the patch that waits?

resources/RECOVERY.md step 1 ("PUT THE RUNNER'S PART IN, FIRST THING") and the design note of experiment 56
("Where the code waits") each name 1 patch. On a scratch copy of the state that is committed now (the waiting
patch reversed out of this tree), the named patch is applied as the step says, and then the waiting patch is
checked. FALSIFIED where a named patch is not the waiting one and leaves it unable to go on, or does not
carry what the note says it carries. Clean otherwise. Writes only to its own temporary folder.

  python3 -B experimental_notes/seat_evidence/joint_the_6_decisions_2026-12-28/C_what_waits/the_patch_the_notes_name.py
"""
import pathlib, re, shutil, subprocess, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[4]
NEW = "experimental_notes/evidence/the_6_decisions_2026-12-28/runner_waiting_new.patch"
recovery = (REPO / "resources/RECOVERY.md").read_text(encoding="utf-8")
step = re.search(r"PUT THE RUNNER'S PART IN, FIRST THING\.\*\*[^\n]*", recovery).group(0)
named_r = re.search(r"`git apply` on `([^`]+\.patch)`", step).group(1)
note = (REPO / "experimental_notes/D9_D11_Experiment_Design_2026-09-05.md").read_text(encoding="utf-8")
where = re.search(r"\*\*Where the code waits\.\*\*[^\n]*", note).group(0)
named_n = re.search(r"`([^`]+\.patch)`", where).group(1)
files = lambda p: [l.split()[2][2:] for l in (REPO / p).read_text(encoding="utf-8").splitlines() if l.startswith("diff --git")]
bad = []
for who, named in (("RECOVERY.md step 1", named_r), ("design note of exp 56", named_n)):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="cc2_C_"))
    for f in set(files(NEW)) | set(files(named)):
        (tmp / f).parent.mkdir(parents=True, exist_ok=True)
        if (REPO / f).exists():
            shutil.copy2(REPO / f, tmp / f)
    git = lambda *a: subprocess.run(["git", "apply", *a], cwd=tmp, capture_output=True, text=True)
    assert git("-R", str(REPO / NEW)).returncode == 0, "the waiting patch does not reverse out of this tree"
    first = git(str(REPO / named))
    after = git("--check", str(REPO / NEW))
    carries_d = "d9_same_model_five_instances.json" in "\n".join(files(named))
    print(f"{who} names {named}\n   applies to the committed state: {first.returncode == 0}; "
          f"the waiting patch goes on after it: {after.returncode == 0}; carries arm D's file: {carries_d}")
    if named != NEW and (after.returncode != 0 or (who.startswith("design") and not carries_d)):
        bad.append(who)
    shutil.rmtree(tmp, ignore_errors=True)
if bad:
    print("FALSIFIED:", "; ".join(bad), "name a patch other than the one that waits")
