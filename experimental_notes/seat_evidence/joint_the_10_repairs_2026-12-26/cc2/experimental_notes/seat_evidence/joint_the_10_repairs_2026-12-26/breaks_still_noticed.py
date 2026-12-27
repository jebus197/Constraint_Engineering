# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c4b0a25846851b4d57351919239bca71376b62089c16c0549aa25f984dea58a6
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Put back each deliberate break of experimental_notes/data/deliberate_breaks_2026-12-23.json whose
text stands in a file I changed (argument 1: that file; argument 2: a word its break text must hold),
call the test the row names with call_tests.py, and put the file back. A break whose test still
PASSES is no longer noticed: printed as NOT NOTICED. The file is restored byte for byte."""
import json, pathlib, subprocess, sys, shutil
REPO = pathlib.Path(__file__).resolve().parents[3]
target, word = sys.argv[1], sys.argv[2]
rows = json.loads((REPO / "experimental_notes/data/deliberate_breaks_2026-12-23.json").read_text())
path = REPO / target
keep = path.read_bytes()
done = 0
try:
    for group, g in rows.items():
        for f, what, old, new, test in g["cases"]:
            if f != target or word not in old:
                continue
            text = keep.decode()
            if text.count(old) < 1:
                print(f"TEXT GONE   {what}"); continue
            path.write_text(text.replace(old, new, 1))
            tfile = next(t for t in g["tests"] if t.endswith(".py") or "::" in t).split("::")[0]
            r = subprocess.run([sys.executable, str(REPO / "experimental_notes/seat_evidence/joint_the_10_repairs_2026-12-26/call_tests.py"), str(REPO / tfile), test],
                               capture_output=True, text=True, timeout=600)
            last = [ln for ln in r.stdout.splitlines() if ln.startswith("{")]
            res = last[-1] if last else r.stderr[-300:]
            noticed = "'FAIL': 0" not in res
            print(f"{'noticed    ' if noticed else 'NOT NOTICED'} {what} | {test} | {res}")
            done += 1
            path.write_bytes(keep)
finally:
    path.write_bytes(keep)
print(f"{done} break(s) put back; file restored: {path.read_bytes() == keep}")
