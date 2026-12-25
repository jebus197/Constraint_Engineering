# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 523c1669b6b542bd9875078f5a88f0a942cc993300fb91b6547bf2c81c5ec19b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0f16a3a7aa271b8b58e5c4110c273482b519b9bcdec6580011857e9c58d6d498
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""G, item 42 ('cc2, run it'): run the deliberate breaks of the item's groups WITHOUT pytest.

scripts/break_it_on_purpose_2026-12-23.py runs pytest, which the brief forbids. This keeps its
data, its copy (made as its main() makes it: every top-level entry but NOT_COPIED, cloned, the
tests re-pointed from the installed hooks to the copy's) and its rule (a break is CAUGHT when
the test it names goes red), and replaces only the test runner: each test's function is called
directly by call_test_functions.py. A named test the harness cannot call (UNRUN) leaves its
break UNDECIDED, never MISSED and never caught.

    python3 -B <this> GROUP [GROUP ...]
"""
import importlib.util, json, pathlib, re, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; REPO = HERE.parents[2]
spec = importlib.util.spec_from_file_location("bop", REPO / "scripts/break_it_on_purpose_2026-12-23.py")
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
groups = json.loads(B.DATA.read_text(encoding="utf-8"))


def calls(args):
    """[(file, [harness args])] from pytest arguments: node ids and 1 `-k` of `or` terms."""
    k = [t.strip() for t in args[args.index("-k") + 1].split(" or ")] if "-k" in args else []
    out = []
    for a in args:
        if not a.startswith("bench/tests/"):
            continue
        f, *ids = a.split("::")
        out.append((f, (["%s." % ids[0] if len(ids) == 1 else ".".join(ids)] if ids else []) + k))
    return out


def run(root, args):
    red, unrun, last = [], [], []
    for f, inc in calls(args):
        p = subprocess.run([sys.executable, "-B", str(HERE / "call_test_functions.py"), f, *inc], cwd=root,
                           capture_output=True, text=True, timeout=600)
        lines = p.stdout.splitlines()
        red += [ln.split()[1] for ln in lines if ln.startswith("FAIL ")]
        unrun += [ln.split()[1] for ln in lines if ln.startswith("UNRUN ")]
        if p.returncode:
            red.append(f"{f}: could not be imported: {p.stderr.strip().splitlines()[-1][:120] if p.stderr.strip() else p.returncode}")
        last.append(lines[-1] if lines else p.stderr[-160:])
    return red, unrun, last


base = pathlib.Path(tempfile.mkdtemp(prefix="cc2_breaks_"))
try:
    root = base / REPO.name; root.mkdir()
    for entry in REPO.iterdir():
        if entry.name not in B.NOT_COPIED:
            subprocess.run(["cp", "-Rc", str(entry), str(root / entry.name)], check=True)
    for t in (root / "bench" / "tests").glob("test_*.py"):
        text = t.read_text(encoding="utf-8")
        if B.LIVE_HOOKS in text:
            t.write_text(text.replace(B.LIVE_HOOKS, B.COPIED_HOOKS), encoding="utf-8")
    for name in sys.argv[1:]:
        g = groups[name]; print(name, flush=True)
        if g.get("git"):
            for a in (["init", "-q"], ["-c", "user.name=x", "-c", "user.email=x@localhost", "commit", "-q", "--allow-empty", "-m", "x"]):
                subprocess.run(["git", *a], cwd=root, check=True)
        red, unrun, last = run(root, g["tests"])
        print("  before any break:", "; ".join(last), "| red:", red[:4], flush=True)
        for _ in range(2):          # a test red before any break is asked again, 2 times
            if not red:
                break
            again, _u, last = run(root, g["tests"])
            print("  asked again:", "; ".join(last), "| red:", again[:4], flush=True)
            red = sorted(set(red) & set(again))
        tally = {"caught": 0, "MISSED": 0, "UNDECIDED": 0}
        for file, label, old, new, expect in g["cases"]:
            p = root / file; good = p.read_text(encoding="utf-8")
            assert good.count(old) == 1, (file, label)
            p.write_text(good.replace(old, new, 1), encoding="utf-8")
            try:
                r2, u2, _ = run(root, g["tests"])
            finally:
                p.write_text(good, encoding="utf-8")
            #: pytest names a parametrized case `name[id]`; the harness names it `name{params}`,
            #: so a case is matched on its function name and the id is not compared.
            expect = expect.split("[")[0]
            #: 2026-12-24 (late round): a test that is ALREADY red before any break cannot
            #: be said to catch one. The first run of this script counted 5 of 19 breaks as
            #: caught by a test that failed with no break in place.
            if any(expect in x for x in red):
                v = "UNDECIDED"
            elif any(expect in x for x in r2):
                v = "caught"
            elif any(expect in x for x in u2) or expect in " ".join(red):
                v = "UNDECIDED"
            else:
                v = "MISSED"
            tally[v] += 1
            print(f"  [{v}] {label}  (expects {expect})" + (f" red: {r2[:3]}" if v != "caught" else ""), flush=True)
        print(" ", tally, flush=True)
finally:
    shutil.rmtree(base, ignore_errors=True)
