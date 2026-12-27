# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1c4de9eb733659982c5419ba3200e9f0892147cce963a6f41f72a48f81d8fe7f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Call the test functions of 1 test file without pytest, each parametrised case on its own.

    python3 call_tests.py <test file> <words in the test name, or ""> [--source <file>=<path of a copy>]
         [--break "<group>|<fault>"]

--source runs the cases on another copy of a module of bench/ (the dispatched 1, say);
--break puts in 1 row of experimental_notes/data/deliberate_breaks_2026-12-23.json first.
Prints 1 line per failing case and the counts. A fixture other than capsys is not supplied.
"""
import contextlib, importlib, io, itertools, json, os, pathlib, sys, traceback, types
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/opus_last/shadow")
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
args = sys.argv[1:]
test_file, words = args[0], args[1]
sources = {}
breaks = []
for i, a in enumerate(args):
    if a == "--source":
        mod, path = args[i + 1].split("=")
        sources[mod] = pathlib.Path(path).read_text()
    if a == "--break":
        group, fault = args[i + 1].split("|")
        rows = json.loads((ROOT / "experimental_notes/data/deliberate_breaks_2026-12-23.json").read_text())
        [row] = [r for r in rows[group]["cases"] if r[1] == fault]
        breaks.append(row)
for row in breaks:
    mod = row[0].split("/")[-1][:-3]
    text = sources.get(mod) or (ROOT / row[0]).read_text()
    assert text.count(row[2]) == 1, ("the break does not find its line", row[1], text.count(row[2]))
    sources[mod] = text.replace(row[2], row[3])
for mod, text in sources.items():
    for name in (mod, f"bench.{mod}"):
        m = importlib.import_module(name)
        exec(compile(text, m.__file__, "exec"), m.__dict__)

spec = importlib.util.spec_from_file_location("t_mod", ROOT / test_file)
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)


import collections
Result = collections.namedtuple("Result", "out err")


class Capsys:
    def __init__(self):
        self.out, self.err = io.StringIO(), io.StringIO()

    def readouterr(self):
        r = Result(self.out.getvalue(), self.err.getvalue())    # as pytest's, a pair
        self.out.seek(0); self.out.truncate(); self.err.seek(0); self.err.truncate()
        return r


def cases(fn):
    marks = [m for m in getattr(fn, "pytestmark", []) if m.name == "parametrize"]
    grids = []
    for m in marks:
        names = [n.strip() for n in (m.args[0].split(",") if isinstance(m.args[0], str) else m.args[0])]
        values = [v if len(names) > 1 else (v,) for v in m.args[1]]
        values = [tuple(getattr(v, "values", v)) for v in values]
        grids.append([dict(zip(names, v)) for v in values])
    for combo in itertools.product(*grids) if grids else [()]:
        kw = {}
        for c in combo:
            kw.update(c)
        yield kw


passed = failed = 0
targets = []
for name, obj in vars(T).items():
    if name.startswith("test") and callable(obj) and (not words or any(w in name for w in words.split(" or "))):
        targets.append((name, obj, None))
    if name.startswith("Test") and isinstance(obj, type):
        for meth in dir(obj):
            if meth.startswith("test") and (not words or any(w in meth for w in words.split(" or "))):
                targets.append((f"{name}.{meth}", getattr(obj, meth), obj))
for label, fn, cls in targets:
    for kw in cases(fn):
        cap = Capsys()
        call = dict(kw)
        if "capsys" in fn.__code__.co_varnames[:fn.__code__.co_argcount]:
            call["capsys"] = cap
        try:
            with contextlib.redirect_stdout(cap.out), contextlib.redirect_stderr(cap.err):
                if cls is not None:
                    fn(cls(), **call)
                else:
                    fn(**call)
            passed += 1
        except Exception as exc:          # noqa: BLE001
            failed += 1
            print(f"FAIL {label} {str(kw)[:110]}: {type(exc).__name__} {str(exc)[:160]}")
print(f"{passed} passed, {failed} failed" + (f"  [with the break: {breaks[0][1]}]" if breaks else ""))
