# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 15a98c95726692ac235e3443f63f6c147a58373aa29fb6242153134b087a37e9
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION F and the brief's sentence "Every repair was broken on purpose and each break was
noticed": the deliberate breaks of the LATE repairs' groups, run WITHOUT pytest.

Keeps the data and the rule of scripts/break_it_on_purpose_2026-12-23.py (a break is CAUGHT when
a test it names goes red; the copy is made as its main() makes it) and replaces only the runner:
each test function is called directly by call_tests.py, which also calls parametrised tests.
A break is UNDECIDED when the named test was not called or was red before the break.

usage: python3 -B qf_...py <REPO> GROUP [GROUP ...]
"""
import importlib.util, json, pathlib, shutil, subprocess, sys, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent
REPO = pathlib.Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location("bop", REPO / "scripts/break_it_on_purpose_2026-12-23.py")
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
groups = json.loads(B.DATA.read_text(encoding="utf-8"))


def run(root, args):
    """-> (red labels, not-called labels, the harness's last lines)"""
    k = [t.strip() for t in args[args.index("-k") + 1].split(" or ")] if "-k" in args else []
    red, unrun, last = [], [], []
    for a in args:
        if not a.startswith("bench/tests/"):
            continue
        f, *ids = a.split("::")
        words = k or ([ids[-1] if len(ids) == 2 or "test_" in ids[-1] else ids[0] + "::"] if ids else [])
        cmd = [sys.executable, "-B", str(HERE / "call_tests.py"), str(root)]
        for w in words:
            cmd += ["-k", w]
        p = subprocess.run(cmd + [f], capture_output=True, text=True, timeout=900)
        lines = p.stdout.splitlines()
        red += [ln for ln in lines if ln.startswith("FAILED ")]
        unrun += [ln for ln in lines if ln.startswith(("NOT CALLED ", "SKIPPED "))]
        if p.returncode:
            red.append(f"FAILED {f}: the harness ended {p.returncode}: {(p.stderr.strip().splitlines() or ['?'])[-1][:160]}")
        last.append(lines[-1] if lines else p.stderr[-160:])
    return red, unrun, last


base = pathlib.Path(tempfile.mkdtemp(prefix="fable_breaks_"))
total = {"caught": 0, "MISSED": 0, "UNDECIDED": 0}
try:
    root = base / REPO.name; root.mkdir()
    for entry in REPO.iterdir():
        if entry.name not in B.NOT_COPIED:
            subprocess.run(["cp", "-Rc", str(entry), str(root / entry.name)], check=True)
    for t in (root / "bench" / "tests").glob("test_*.py"):
        text = t.read_text(encoding="utf-8")
        if B.LIVE_HOOKS in text:
            t.write_text(text.replace(B.LIVE_HOOKS, B.COPIED_HOOKS), encoding="utf-8")
    for name in sys.argv[2:]:
        g = groups[name]; print(name, flush=True)
        t0 = time.time()
        red, unrun, last = run(root, g["tests"])
        print(f"  before any break ({time.time() - t0:.0f} s): {'; '.join(last)} | red: {[r[:90] for r in red[:3]]}", flush=True)
        tally = {"caught": 0, "MISSED": 0, "UNDECIDED": 0}
        for file, label, old, new, expect in g["cases"]:
            p = root / file; good = p.read_text(encoding="utf-8")
            assert good.count(old) == 1, (file, label, good.count(old))
            p.write_text(good.replace(old, new, 1), encoding="utf-8")
            try:
                r2, u2, _ = run(root, g["tests"])
            finally:
                p.write_text(good, encoding="utf-8")
            expect = expect.split("[")[0]
            new_red = [x for x in r2 if x not in red]
            if any(expect in x for x in new_red):
                v = "caught"
            elif any(expect in x for x in u2) or any(expect in x for x in red):
                v = "UNDECIDED"
            else:
                v = "MISSED"
            tally[v] += 1; total[v] += 1
            print(f"  [{v}] {label}  (expects {expect}; {len(new_red)} test(s) newly red)"
                  + (f" red: {[x[:120] for x in r2[:2]]} not called: {[x[:80] for x in u2[:2]]}" if v != "caught" else ""), flush=True)
        print(" ", tally, flush=True)
finally:
    shutil.rmtree(base, ignore_errors=True)
print("ALL GROUPS:", total)
