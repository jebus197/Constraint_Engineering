# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ff8c6f6c50cfb79173bc0e95598b05df61e83a8011b48ecdb942112c09f12649
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QF5. THE CLOSE TOOL'S OWN 2 TEST FILES, CALLED FUNCTION BY FUNCTION (no pytest run), AND
THE 6 DELIBERATE BREAKS OF THE GROUP "closing an entry loses nothing".

Part 1 calls every test function of the 2 files that guard the tool, handing each the
objects pytest would: the loaded tool, a temporary folder, and a stand-in for
`monkeypatch` that sets an attribute and puts it back.
Part 2 applies each recorded break to a COPY of the tool in a temporary folder and calls
the test the record names. Each break must make that test fail, and the unbroken tool
must pass it; otherwise the repair has blinded the test and this exits 1.
"""
import importlib.util
import inspect
import json
import pathlib
import shutil
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qf_common as Q

before = Q.real_digests()


class Patch:
    def __init__(self):
        self.undo = []

    def setattr(self, obj, name, value):
        self.undo.append((obj, name, getattr(obj, name)))
        setattr(obj, name, value)

    def back(self):
        for obj, name, was in reversed(self.undo):
            setattr(obj, name, was)
        self.undo.clear()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def call(fn, tool):
    mp, tmp = Patch(), pathlib.Path(tempfile.mkdtemp(prefix="qf_fable_t_"))
    have = {"mod": tool, "tool": tool, "tmp_path": tmp, "monkeypatch": mp}
    try:
        fn(**{p: have[p] for p in inspect.signature(fn).parameters if p != "self"})
        return "passed", ""
    except AssertionError as exc:
        return "FAILED", " ".join(str(exc).split())[:160]
    except BaseException as exc:                               # noqa: BLE001
        if type(exc).__name__ == "Skipped":
            return "skipped", str(exc)[:80]
        return "ERROR", f"{type(exc).__name__}: {' '.join(str(exc).split())[:140]}"
    finally:
        mp.back()
        shutil.rmtree(tmp, ignore_errors=True)


tool = Q.load_closer()
bad = 0
print("1. the tool's own tests, each called once against scripts/close_an_entry_2026-11-02.py")
T = {}
for f in ("test_closing_an_entry_touches_all_three_surfaces_2026-11-02.py",
          "test_the_closure_tool_parses_every_marker_2026-11-10.py"):
    T[f] = tm = load(Q.REPO / "bench" / "tests" / f, "qf_" + f[:-3].replace("-", "_"))
    fns = [(n, o) for n, o in vars(tm).items() if n.startswith("test_") and callable(o)]
    for cn, c in vars(tm).items():
        if cn.startswith("Test") and inspect.isclass(c):
            fns += [(f"{cn}.{n}", getattr(c(), n)) for n in vars(c) if n.startswith("test_")]
    tally = {}
    for n, fn in fns:
        how, why = call(fn, tool)
        tally[how] = tally.get(how, 0) + 1
        if how in ("FAILED", "ERROR"):
            bad += 1
            print(f"     {how} {n}: {why}")
    print(f"   {f}: {len(fns)} functions {tally}")

print("2. the 6 recorded breaks of `closing an entry loses nothing`, each on a copy of the tool")
group = json.loads((Q.REPO / "experimental_notes" / "data" / "deliberate_breaks_2026-12-23.json")
                   .read_text(encoding="utf-8"))["closing an entry loses nothing"]
the_test = T["test_closing_an_entry_touches_all_three_surfaces_2026-11-02.py"] \
    .test_closing_changes_all_3_and_loses_nothing
src = Q.CLOSER.read_text(encoding="utf-8")
how, why = call(the_test, tool)
print(f"   unbroken: {how} {why}")
bad += how != "passed"
caught = 0
for n, (_file, what, old, new, _sel) in enumerate(group["cases"]):
    assert src.count(old) == 1, f"the anchor of break {n} is found {src.count(old)} times"
    d = pathlib.Path(tempfile.mkdtemp(prefix="qf_fable_b_"))
    try:
        p = d / "close_an_entry_broken.py"
        p.write_text(src.replace(old, new), encoding="utf-8")
        try:
            broken = Q.load_closer(p, f"qf_broken_{n}")
            broken.REPO = Q.REPO           # the copy stands outside the project; its root is given
            how, why = call(the_test, broken)
        except SyntaxError as exc:
            how, why = "FAILED", f"the broken tool does not parse: {exc}"
    finally:
        shutil.rmtree(d, ignore_errors=True)
    caught += how in ("FAILED", "ERROR")
    print(f"   break {n + 1} ({what}): the test {how}  {why[:110]}")
print(f"   breaks the test catches: {caught} of {len(group['cases'])}")
bad += caught != len(group["cases"])
Q.guard(before)
if bad:
    print("FALSIFIED")
    raise SystemExit(1)
print("NOT FALSIFIED: its own tests pass when called, and every recorded break still fails its test")
