# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 62c35362468c57e43c2a776085f079c2b57737617685a020a5b436969c1cce8c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat `fable`, question F(a): put 1 fault into a module IN MEMORY (no file is changed) and call the test that is named for it,
without pytest. The fault is either a row of experimental_notes/data/deliberate_breaks_2026-12-23.json (arguments: `row <part of the
group's title> <part of the row's title>`) or 1 of my own (arguments: `own <file> <test file> <test name> <old> <new>`, where old and
new are Python string literals). Prints whether the test NOTICES the fault; a test that passes with the fault in is `FALSIFIED`.
Each parametrize row is 1 call; tmp_path, capsys and monkeypatch have stand-ins. Needs CDSFL_SHADOW_LOG_DIR."""
import ast, contextlib, importlib.util, inspect, io, itertools, json, os, pathlib, sys, tempfile, types
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_closing_shadow")
import pytest
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
sys.dont_write_bytecode = True


def with_fault(rel, old, new):
    path = REPO / rel
    src = path.read_text(encoding="utf-8")
    assert src.count(old) >= 1, f"the text of the fault is not in {rel}: {old[:70]!r}"
    src = src.replace(old, new, 1)
    stem = path.stem
    mod = types.ModuleType(f"bench.{stem}")
    mod.__file__ = str(path)
    import bench
    sys.modules[f"bench.{stem}"] = sys.modules[stem] = mod      # before it runs: its dataclasses look themselves up
    setattr(bench, stem, mod)
    exec(compile(src, str(path), "exec"), mod.__dict__)
    return mod


def rows(fn):
    sets = []
    for mark in getattr(fn, "pytestmark", []):
        if mark.name != "parametrize":
            continue
        names = [n.strip() for n in mark.args[0].split(",")] if isinstance(mark.args[0], str) else list(mark.args[0])
        vals = []
        for v in mark.args[1]:
            v = v.values if not callable(getattr(v, "values", len)) else v      # a pytest.param; a dict has a METHOD values
            vals.append(dict(zip(names, v if len(names) > 1 else [v[0] if isinstance(v, tuple) and hasattr(mark.args[1][0], "values") else v])))
        sets.append(vals)
    return [dict(itertools.chain.from_iterable(d.items() for d in combo)) for combo in itertools.product(*sets)] or [{}]


class Capsys:
    def __init__(self):
        self.out, self.err = io.StringIO(), io.StringIO()

    def readouterr(self):
        o, e = self.out.getvalue(), self.err.getvalue()
        self.out.seek(0), self.out.truncate(), self.err.seek(0), self.err.truncate()
        return type("R", (tuple,), {"out": o, "err": e})((o, e))


def call(test_file, test_name):
    """(calls that pass, calls that fail, first failure) of every test of that name in the file."""
    spec = importlib.util.spec_from_file_location("t_" + pathlib.Path(test_file).stem[:30].replace("-", "_"), REPO / test_file)
    t = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(t)
    tests = [(f, None) for n, f in vars(t).items() if n == test_name and inspect.isfunction(f)]
    for cn, cls in vars(t).items():
        if cn.startswith("Test") and inspect.isclass(cls):
            tests += [(f, cls) for n, f in vars(cls).items() if n == test_name and inspect.isfunction(f)]
    assert tests, f"no test {test_name} in {test_file}"
    passed = failed = 0
    first = ""
    for fn, cls in tests:
        params = [p for p in inspect.signature(fn).parameters if p != "self"]
        for row in rows(fn):
            cap, mp = Capsys(), pytest.MonkeyPatch()
            given = {"tmp_path": pathlib.Path(tempfile.mkdtemp(prefix="fable_closing_")), "capsys": cap, "monkeypatch": mp}
            kw = dict(row)
            try:
                for p in params:
                    if p not in kw:
                        kw[p] = given[p]
                with contextlib.redirect_stderr(cap.err), contextlib.redirect_stdout(cap.out):
                    try:
                        fn(cls(), **kw) if cls else fn(**kw)
                    finally:
                        mp.undo()
                passed += 1
            except BaseException as exc:                # noqa: BLE001
                failed += 1
                first = first or f"{type(exc).__name__}: {str(exc)[:150]!r}"
    return passed, failed, first


if __name__ == "__main__":
    if sys.argv[1] == "row":
        breaks = json.loads((REPO / "experimental_notes/data/deliberate_breaks_2026-12-23.json").read_text())
        hits = [(g, v["tests"], case) for g, v in breaks.items() if sys.argv[2] in g for case in v["cases"] if sys.argv[3] in case[1]]
        assert len(hits) == 1, [(g, c[1]) for g, _, c in hits]
        group, test_files, (rel, title, old, new, expected) = hits[0]
    else:
        rel, test_files, expected, old, new = sys.argv[2], [sys.argv[3]], sys.argv[4], ast.literal_eval(sys.argv[5]), ast.literal_eval(sys.argv[6])
        group, title = "my own fault", f"{old[:50]!r} -> {new[:50]!r}"
    test_files = sorted({tf.split("::")[0] for tf in test_files})      # a row may name a class of the file
    clean = [call(tf, expected) for tf in test_files if expected in (REPO / tf).read_text()]
    with_fault(rel, old, new)
    faulty = [call(tf, expected) for tf in test_files if expected in (REPO / tf).read_text()]
    print(f"{group} | {title}\n   {rel}; test {expected}")
    print(f"   without the fault: {sum(c[0] for c in clean)} calls pass, {sum(c[1] for c in clean)} fail {clean[0][2] if clean and clean[0][1] else ''}")
    if any(f[1] for f in faulty):
        print(f"   with the fault:    {sum(f[0] for f in faulty)} pass, {sum(f[1] for f in faulty)} fail -> the test NOTICES it ({next(f[2] for f in faulty if f[1])[:110]})")
    else:
        print(f"   with the fault:    {sum(f[0] for f in faulty)} pass, 0 fail -> FALSIFIED: the test passes with the fault in")
