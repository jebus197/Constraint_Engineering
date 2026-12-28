# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2bcd0a716089fce3f213bf289157b2017b93850e1f12043a91165a7dc77e010c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, Q4. Which names exist ONLY with the runner's part (runner_waiting.patch), and which
file of the 1st commit uses them?  Usage: <this> <tree in the state of the 1st commit> <before-copy of the runner>"""
import pathlib, re, sys
c1 = pathlib.Path(sys.argv[1]); full = pathlib.Path(sys.argv[2]).read_text(encoding="utf-8")
rev = (c1 / "bench/reference_runner_v3.py").read_text(encoding="utf-8")
word = re.compile(r"[A-Za-z_][A-Za-z0-9_]{4,}")
only = sorted(set(word.findall(full)) - set(word.findall(rev)))
gone = sorted(set(word.findall(rev)) - set(word.findall(full)))
print(len(only), "names only WITH the runner's part;", len(gone), "names only WITHOUT it")
diff = (c1 / "experimental_notes/evidence/the_lessons_2026-12-27/changed.diff").read_text(encoding="utf-8")
files = sorted(set(re.findall(r"^\+\+\+ b/(.+)$", diff, re.M)) - {"bench/reference_runner_v3.py"})
hits = {}
for f in files:
    p = c1 / f
    if not p.is_file():
        continue
    words = set(word.findall(p.read_text(encoding="utf-8")))
    for n in only:
        if n in words:
            hits.setdefault(n, []).append(f)
for n, fs in sorted(hits.items()):
    print(f"  {n}: {', '.join(fs)}")
print("names only WITHOUT the runner's part, used by a file of the 1st commit:")
for f in files:
    p = c1 / f
    if p.is_file():
        words = set(word.findall(p.read_text(encoding="utf-8")))
        for n in gone:
            if n in words:
                print(f"  {n}: {f}")
