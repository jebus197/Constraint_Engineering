# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 504c52ed22486a55e919946b794efcba4da6fda3aa5b2ee1a01cee46f3635671
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QF11. `scripts/raise_an_entry_2026-11-02.py:check` USED TO START THE SAME PROGRAM TWICE
(for its surfaces 5 and 7) AND NOW READS SURFACE 5's ANSWER AGAIN. IS EVERY LINE IT GIVES
THE SAME? The old function is rebuilt from the minus lines of the diff in a temporary copy
beside nothing of the project, both are called for the same entries, and their answers are
compared line by line. `check` writes nothing; HOME is a temporary folder for the run, so
no file outside this copy is read either. Exit 1 on any difference.
"""
import os
import pathlib
import shutil
import sys
import tempfile
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qf_common as Q

before = Q.real_digests()
NEW = Q.REPO / "scripts" / "raise_an_entry_2026-11-02.py"
src = NEW.read_text(encoding="utf-8")
BACK = [
    ('''        # Read from surface 5's answer: it is the same program, and it was started
        # twice until 2026-12-24.
        blob = (asked.stdout + asked.stderr).split("generated report")[-1].split(''',
     '''        agree = REPO / "scripts" / "do_the_two_decision_surfaces_agree_2026-11-01.py"
        rendered: set = set()
        g = subprocess.run([sys.executable, str(agree)], capture_output=True,
                           text=True, cwd=str(REPO), timeout=600)
        blob = (g.stdout + g.stderr).split("generated report")[-1].split('''),
    ("unreadable = _producer_unreadable(asked.returncode)",
     "unreadable = _producer_unreadable(g.returncode)"),
]
old_src = src
for new, old in BACK:
    assert old_src.count(new) == 1, (old_src.count(new), new[:50])
    old_src = old_src.replace(new, old)
tmp = pathlib.Path(tempfile.mkdtemp(prefix="qf_fable_raise_")).resolve()
home, os.environ["HOME"] = os.environ.get("HOME"), str(tmp)
bad = 0
try:
    p = tmp / "raise_an_entry_old.py"
    p.write_text(old_src, encoding="utf-8")
    new_m = Q.load_closer(NEW, "qf_raise_new")
    old_m = Q.load_closer(p, "qf_raise_old")
    for name in ("REPO", "LIST"):
        if hasattr(new_m, name):
            setattr(old_m, name, getattr(new_m, name))       # the old copy stands outside the project
    for ident in sys.argv[1:] or ["B20", "B306"]:
        t0 = time.perf_counter(); a = new_m.check(ident)
        t1 = time.perf_counter(); b = old_m.check(ident)
        t2 = time.perf_counter()
        diff = [(x, y) for x, y in zip(a, b) if x != y]
        print(f"{ident}: {len(a)} lines from the new, {len(b)} from the old, {len(diff) + abs(len(a) - len(b))} differ; "
              f"new {t1 - t0:.0f} s, old {t2 - t1:.0f} s")
        for what, ok, why in a:
            if what.startswith(("5", "7")):
                print(f"     {what}: {ok} | {why[:110]}")
        for x, y in diff[:3]:
            print(f"     DIFFERS: new {x}  |  old {y}")
        bad += bool(diff) or len(a) != len(b)
finally:
    if home is not None:
        os.environ["HOME"] = home
    shutil.rmtree(tmp, ignore_errors=True)
Q.guard(before)
if bad:
    print("FALSIFIED"); raise SystemExit(1)
print("NOT FALSIFIED: old equals new, line for line")
