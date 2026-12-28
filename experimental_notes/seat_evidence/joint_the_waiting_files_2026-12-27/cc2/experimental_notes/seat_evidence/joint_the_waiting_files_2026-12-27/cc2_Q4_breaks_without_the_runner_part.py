# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 637e1f48d901f3535e45b39dcd54c8f8d7ff8931aca09eef5ea5a73be4cc212a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Q4, seat cc2: are all deliberate breaks of the 1st commit's
`experimental_notes/data/deliberate_breaks_2026-12-23.json` still found exactly once
when the runner's part (`runner_waiting.patch`) is NOT in the tree?

Uses the REAL `lost_anchors` of `scripts/break_it_on_purpose_2026-12-23.py` on a scratch
tree: the 7 files of the patch reverse-applied, every other path a symlink to the copy.
Prints FALSIFIED when breaks are lost only in the 1st-commit state.
"""
import importlib.util, json, os, pathlib, shutil, subprocess, tempfile

REPO = pathlib.Path(__file__).resolve().parents[3]
PATCH = REPO / "experimental_notes/evidence/the_lessons_2026-12-27/runner_waiting.patch"


def first_commit_tree() -> pathlib.Path:
    t = pathlib.Path(tempfile.mkdtemp(prefix="cc2_q4b_"))
    touched = {l[6:].strip() for l in PATCH.read_text().splitlines() if l.startswith("+++ b/")}
    def mirror(src: pathlib.Path, dst: pathlib.Path, rel: str):
        dst.mkdir(parents=True, exist_ok=True)
        for c in src.iterdir():
            r = f"{rel}{c.name}"
            if any(x == r or x.startswith(r + "/") for x in touched):
                if c.is_dir():
                    mirror(c, dst / c.name, r + "/")
                else:
                    shutil.copy(c, dst / c.name)
            else:
                os.symlink(c, dst / c.name)
    mirror(REPO, t, "")
    r = subprocess.run(["git", "apply", "-R", str(PATCH)], cwd=t, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return t


spec = importlib.util.spec_from_file_location("bip", REPO / "scripts/break_it_on_purpose_2026-12-23.py")
bip = importlib.util.module_from_spec(spec); spec.loader.exec_module(bip)
groups = json.loads(bip.DATA.read_text(encoding="utf-8"))
n = sum(len(g["cases"]) for g in groups.values())
now = bip.lost_anchors(groups, REPO)
first_root = first_commit_tree()
first = bip.lost_anchors(groups, first_root)
print(f"now: {n} breaks, {len(now)} lost")
print(f"1st commit: {n} breaks, {len(first)} lost")
for line in first[:40]:
    print("   ", line)
files = {}
for name, g in groups.items():
    for file, label, old, _new, _expect in g["cases"]:
        files[file] = files.get(file, 0) + 1
print("breaks per file touched by the patch:",
      {f: c for f, c in files.items() if f in {l[6:].strip() for l in PATCH.read_text().splitlines() if l.startswith('+++ b/')}})
if set(first) - set(now):
    print(f"FALSIFIED: {len(set(first) - set(now))} break(s) of the 1st commit are lost without the runner's part, "
          f"so `break_it_on_purpose --check` exits 1 between the 2 commits")
else:
    print("NOT FALSIFIED")
