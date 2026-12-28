# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3e1008c4436c2aa5ff5045a9984eb2be1039c233ddcfdeeb4c70a5ca7b777910
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Q4, seat cc2: do the citations of the 1st commit still point inside their symbol
when the runner's part is NOT in the tree?

Builds the 1st-commit state in a scratch folder: the runner and the 6 test files of
`runner_waiting.patch` reverse-applied, everything else the copy as it stands. Then runs
the REAL `check()` of `scripts/citation_content_guard_2026-09-10.py` against both trees.
Prints FALSIFIED if the 1st-commit state has a citation outside its symbol that the
current state does not.
"""
import importlib.util, os, pathlib, shutil, subprocess, tempfile

REPO = pathlib.Path(__file__).resolve().parents[3]
PATCH = REPO / "experimental_notes/evidence/the_lessons_2026-12-27/runner_waiting.patch"
GUARD = REPO / "scripts/citation_content_guard_2026-09-10.py"


def load_guard(root: pathlib.Path):
    spec = importlib.util.spec_from_file_location("cg_" + root.name, GUARD)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.REPO = root
    return m


def first_commit_tree() -> pathlib.Path:
    t = pathlib.Path(tempfile.mkdtemp(prefix="cc2_q4_"))
    touched = [l[6:].strip() for l in PATCH.read_text().splitlines() if l.startswith("+++ b/")]
    for top in ("experimental_notes", "resources", "scripts", ".claude"):
        if (REPO / top).exists():
            os.symlink(REPO / top, t / top)
    (t / "bench" / "tests").mkdir(parents=True)
    for p in (REPO / "bench" / "tests").glob("*.py"):
        rel = f"bench/tests/{p.name}"
        if rel in touched:
            shutil.copy(p, t / rel)
        else:
            os.symlink(p, t / rel)
    shutil.copy(REPO / "bench/reference_runner_v3.py", t / "bench/reference_runner_v3.py")
    r = subprocess.run(["git", "apply", "-R", str(PATCH)], cwd=t, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return t


def report(name, root):
    g = load_guard(root)
    good, bad, unchecked, past_end, n = g.check("bench/reference_runner_v3.py")
    print(f"{name}: {n} lines; inside {len(good)}, OUTSIDE {len(bad)}, unchecked {unchecked}, past end {len(past_end)}")
    for p, line, anchor, lo, hi, *_ in bad:
        print(f"   {os.path.relpath(p, root)}:{line} names `{anchor}` spanning {lo}-{hi}")
    return {(os.path.relpath(p, root), line, anchor) for p, line, anchor, *_ in bad}


if __name__ == "__main__":
    now = report("now (runner part in)", REPO)
    first = report("1st commit (runner part out)", first_commit_tree())
    extra = first - now
    if extra:
        print(f"FALSIFIED: {len(extra)} citation(s) of the 1st commit point outside their symbol "
              f"only when the runner's part is absent")
    else:
        print("NOT FALSIFIED: the 1st commit's citations stand without the runner's part")
