# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d97c13b272cdef8dc852d5959e8dae4cc9cb69dc9a578607aaa5cb1d2cca48f9
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question B(a): what does a REAL record hold at the moment it is sealed?

usage: python3 -B qb_what_a_real_record_holds_when_it_is_sealed.py <REPO> <SCRATCH>

The driver PLAYS of bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py is run with
1 addition: `reference_runner_v3._floats_to_strings` is wrapped, so that every record handed
to the seal is walked BEFORE it is converted, and every value that is not plain JSON is
counted with the first place it stood at: a pair, a set, a key that is no text, a dict whose
keys are of 2 kinds, 2 keys that become the same text, a float that is no number, and any
other type. The wrapped function then runs unchanged. Nothing else is planted.

Ends played: converged (closeU), halted (haltU), out of rounds (through), and the run that is
stopped 4 times and carried on (cut0, stop1, pause1, cut2, on), each as in the test.
"""
import ast
import json
import pathlib
import subprocess
import sys

REPO, TMP = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
TEST = REPO / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py"
tree = ast.parse(TEST.read_text(encoding="utf-8"))
PLAYS = next(ast.literal_eval(n.value) for n in tree.body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PLAYS")

SPY = r'''
import atexit, json as _json, math as _math
_real, _seen, _first, _calls = R._floats_to_strings, collections.Counter(), {}, []
def _note(what, at):
    _seen[what] += 1
    _first.setdefault(what, at[:160])
def _walk(o, at):
    if isinstance(o, dict):
        if type(o) is not dict:
            _note(f"a dict of type {type(o).__name__}", at)
        kinds = {type(k).__name__ for k in o}
        if len(kinds) > 1:
            _note(f"a dict with keys of {sorted(kinds)}", at)
        texts = collections.Counter(str(k) for k in o)
        if any(n > 1 for n in texts.values()):
            _note("2 keys that become the same text", f"{at}: {[t for t, n in texts.items() if n > 1][:4]}")
        for k, v in o.items():
            if type(k) is not str:
                _note(f"a key of type {type(k).__name__}", f"{at}/{k!r}")
            _walk(v, f"{at}/{k}")
    elif isinstance(o, (list, tuple, set, frozenset)):
        if type(o) is not list:
            _note(f"a {type(o).__name__}", at)
        for v in o:
            _walk(v, at + "[]")
    elif isinstance(o, float):
        if type(o) is not float:
            _note(f"a float of type {type(o).__name__}", at)
        if _math.isnan(o) or _math.isinf(o):
            _note(f"the float {o!r}", at)
    elif type(o) not in (str, int, bool, type(None)):
        _note(f"a value of type {type(o).__module__}.{type(o).__name__}", at)
def _spy(obj):
    kind = "report" if isinstance(obj, dict) and "registry" in obj and "rounds" in obj else (
        "round" if isinstance(obj, dict) and "round" in obj else "answer")
    _walk(obj, f"<{kind}>")
    try:
        out = _real(obj)
    except BaseException as exc:
        _calls.append([kind, f"REFUSED: {type(exc).__name__}: {exc}"[:300]])
        raise
    _calls.append([kind, "converted"])
    return out
R._floats_to_strings = _spy
def _tell():
    calls = collections.Counter(tuple(c) for c in _calls)
    pathlib.Path(f"{RUN}_sealed_types_{HOW}.json").write_text(_json.dumps({
        "how": HOW, "calls": [[k, v, n] for (k, v), n in sorted(calls.items())],
        "not_plain_json": dict(_seen), "first_place": _first}, indent=1))
atexit.register(_tell)
'''
marker = "core = REPO / \"bench/directives/universal/cdsfl_core_formal.md\"\n"
assert PLAYS.count(marker) == 1
DRIVER_TEXT = PLAYS.replace(marker, SPY + marker)
for old, new in [
    ('if HOW == "close":', 'if HOW in ("close", "closeU"):'),
    ('if HOW == "halt":', 'if HOW in ("halt", "haltU"):'),
    ('resume=HOW not in ("through", "agree", "cut0", "close", "halt", "clock"))',
     'resume=HOW not in ("through", "agree", "cut0", "close", "halt", "clock", "closeU", "haltU"))'),
]:
    assert DRIVER_TEXT.count(old) == 1, old
    DRIVER_TEXT = DRIVER_TEXT.replace(old, new)
TMP.mkdir(parents=True, exist_ok=True)
driver = TMP / "driver_spy.py"
driver.write_text(DRIVER_TEXT)

CHAINS = {"conv_uncut": [("closeU", 0)], "halted_uncut": [("haltU", 0)], "whole": [("through", 0)],
          "carried": [("cut0", 137), ("stop1", 137), ("pause1", 42), ("cut2", 137), ("on", 0)]}
out = {}
ONLY = set(sys.argv[3:])
kept = pathlib.Path(__file__).with_name("qb_what_a_real_record_holds_when_it_is_sealed.json")
if ONLY and kept.exists():
    out = json.loads(kept.read_text())
for name, legs in CHAINS.items():
    if ONLY and name not in ONLY:
        continue
    for how, expected in legs:
        p = subprocess.run([sys.executable, "-B", str(driver), str(REPO), str(TMP / name), how],
                           capture_output=True, text=True, timeout=600)
        assert p.returncode == expected, (name, how, p.returncode, p.stdout[-2000:], p.stderr[-2000:])
        seen = pathlib.Path(f"{TMP / name}_sealed_types_{how}.json")
        if seen.exists():
            out[f"{name}:{how}"] = json.loads(seen.read_text())
            print(f"== {name}:{how}")
            print("   calls:", out[f"{name}:{how}"]["calls"])
            for what, n in sorted(out[f"{name}:{how}"]["not_plain_json"].items()):
                print(f"   {n:5d} x {what:55s} first at {out[f'{name}:{how}']['first_place'][what]}")
            if (TMP / name / "played_report.json").is_file() and out[f"{name}:{how}"]["calls"]:
                report = json.loads((TMP / name / "played_report.json").read_text())
                print("   the report's merkle_chain:", {k: (v if k != "path" else "...") for k, v in report["merkle_chain"].items()})
pathlib.Path(__file__).with_name("qb_what_a_real_record_holds_when_it_is_sealed.json").write_text(json.dumps(out, indent=1))
