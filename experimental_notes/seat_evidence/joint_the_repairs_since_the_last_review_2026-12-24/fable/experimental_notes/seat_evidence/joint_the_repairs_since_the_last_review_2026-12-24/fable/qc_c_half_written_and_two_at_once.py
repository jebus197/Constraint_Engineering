# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: daab4c7d2742bdde6fb555d85246a58cade5e0c2f2b1c404bfb2f3cb6613150c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""qc (c) and (d): a made file left HALF WRITTEN, and 2 rebuilds AT THE SAME TIME.

    python3 -B qc_c_half_written_and_two_at_once.py CLONE HOME

CLONE is a private copy of the project with a git history of its own, outside the
project; HOME is an empty folder. The real `ready_for_a_run.rebuild()` is called on 10
of its 11 rows (the row that counts the board's tests starts pytest and is left out).

PART 1. 3 made files are cut to half their bytes, as a run killed in the middle of a
write would leave them, and rebuild() is run ONCE. FALSIFIED if a file is still short
of 0.9 of its committed length afterwards, or rebuild() names something not in order.

PART 2. The same 3 files are cut again, so that both runs have something to write, and
rebuild() is run TWICE AT ONCE, in 2 processes, 2 rounds. FALSIFIED if a made file ends other than the
single run of part 1 left it, or the 2 runs name different things.

HOW 2 FILES ARE COMPARED. The 1-line task list carries the minute it was made, so that
line is taken out before the digest. (MY FIRST VERSION OF THIS SCRIPT COMPARED WITH THE
COMMITTED FILE AND SO CALLED A WHOLE, RE-MADE FILE "STILL CUT". That verdict was this
script's mistake and is withdrawn: in a copy the run ledger is re-made from 44 run
folders where his has 56, because empty folders do not travel with git.)
"""
import concurrent.futures, contextlib, hashlib, importlib.util, io, os, pathlib, re, subprocess, sys

CLONE = pathlib.Path(sys.argv[1]).resolve()
os.environ["HOME"] = sys.argv[2]
os.environ.pop("PYTEST_CURRENT_TEST", None)
spec = importlib.util.spec_from_file_location("ready", CLONE / "scripts" / "ready_for_a_run_2026-12-23.py")
ready = importlib.util.module_from_spec(spec); spec.loader.exec_module(ready)
assert ready.REPO == CLONE
ROWS = tuple(r for r in ready.REBUILDS if "precommit_gate_cost" not in r[1][0])
MADE = ["experimental_notes/EXPERIMENT_RUN_LEDGER.md",
        "experimental_notes/CDSFL_TASK_LIST_ONE_LINE.md",
        "experimental_notes/evidence/panel_records_2026-12-24/"
        "joint_the_repairs_since_the_last_review_2026-12-24/BRIEF.md.txt"]
DATED = re.compile(rb"^\d\d \w+ \d{4}, \d\d:\d\d \S+\.$", re.M)


def digest(rel):
    p = CLONE / rel
    return hashlib.sha256(DATED.sub(b"", p.read_bytes())).hexdigest()[:12] if p.is_file() else "ABSENT"


def size(rel):
    return (CLONE / rel).stat().st_size


def cut():
    for rel in MADE:
        p = CLONE / rel
        b = p.read_bytes()
        p.write_bytes(b[:len(b) // 2])


def one_pass():
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        wrong = ready.rebuild(ROWS)
    return wrong, out.getvalue()


if sys.argv[3:] == ["--pass"]:           # 1 run in a process of its own, for part 2
    import json
    print("WRONG=" + json.dumps(ready.rebuild(ROWS)))
    raise SystemExit(0)


def one_process():
    return subprocess.Popen([sys.executable, "-B", __file__, str(CLONE), os.environ["HOME"], "--pass"],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


full = {rel: size(rel) for rel in MADE}
print("bytes before:", full)

print("\n===== PART 1: cut to half, then 1 run =====")
cut()
print("bytes cut   :", {rel: size(rel) for rel in MADE})
wrong, said = one_pass()
print(said.rstrip())
bad, ref = 0, {}
for rel in MADE:
    ref[rel] = digest(rel)
    ok = size(rel) >= 0.9 * full[rel]
    bad += not ok
    print(f"  {'made whole again' if ok else 'STILL SHORT':16s} {size(rel):6d} of {full[rel]:6d} bytes  {ref[rel]}  {rel}")
print(f"rebuild() named {len(wrong)} thing(s) not in order: {wrong}")
print("NOT FALSIFIED: every half-written file was made whole by the next run, which named nothing wrong"
      if not bad and not wrong else
      f"FALSIFIED: {bad} of {len(MADE)} half-written file(s) still short, {len(wrong)} thing(s) named")

print("\n===== PART 2: 2 runs at once, 2 rounds =====")
differ = 0
for rnd in (1, 2):
    cut()
    import json
    kids = [one_process(), one_process()]
    texts = [k.communicate()[0] for k in kids]
    a, b = [(json.loads(t.rsplit("WRONG=", 1)[1]) if "WRONG=" in t else [f"the run died: {t[-300:]}"], t)
            for t in texts]
    ends = {rel: digest(rel) for rel in MADE}
    same = all(ends[rel] == ref[rel] for rel in MADE)
    print(f"round {rnd}: run A named {a[0]}, run B named {b[0]}")
    for rel in MADE:
        mark = "as 1 run leaves it" if ends[rel] == ref[rel] else "OTHER THAN 1 RUN LEAVES IT"
        print(f"    {mark:28s} {ends[rel]}  {size(rel):6d} bytes  {rel}")
    for tag, (w, text) in (("A", a), ("B", b)):
        for line in text.splitlines():
            if "NOT IN ORDER" in line or line.startswith("                "):
                print(f"    {tag}: {line.strip()[:220]}")
    differ += (a[0] != b[0]) or bool(a[0]) or not same
print("NOT FALSIFIED: 2 runs at once ended as 1 run does, both rounds" if not differ else
      f"FALSIFIED: in {differ} of 2 round(s) 2 runs at once ended otherwise than 1 run, or named something")
r = subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=CLONE, capture_output=True, text=True)
print("\npaths that differ from the last commit at the end:")
print(r.stdout.rstrip())
