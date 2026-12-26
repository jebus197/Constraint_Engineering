# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2f462e907982767c67d526af45a98fef08ca995cdfdaa4b06b28fc49ec354480
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(a)/(b): put the fault back and call the REAL repaired test function.

Old form = the body before 2026-12-26: section_2_the_archive() over every folder,
assert cfg_true == 0.  New form = TestTheRealArchive.test_the_deciding_predicate_is_still_zero
as committed, imported from the test file and called by hand (no pytest run).
Each case is a scratch archive of 120 empty earlier-day folders plus 1 planted folder
whose runner_state.json records hil_review TRUE.  Usage: python3 -B a_loop_test_faults.py REPO
"""
import importlib.util, json, pathlib, sys, tempfile, time
import pytest

REPO = pathlib.Path(sys.argv[1]).resolve()
TEST = REPO / "bench/tests/test_the_unattended_loop_producer_2026-11-04.py"
spec = importlib.util.spec_from_file_location("loop_test", TEST)
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
spec = importlib.util.spec_from_file_location("_loop", T.PRODUCER)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

class Cap:  # stands in for pytest's capsys; output is discarded by the test anyway
    def readouterr(self): return None

def old_form(logs):
    mod.LOGS = logs
    r = mod.section_2_the_archive()
    return "RED" if r["cfg_true"] != 0 else "green"

def new_form(logs):
    mod.LOGS = logs
    mp = pytest.MonkeyPatch()
    try:
        T.TestTheRealArchive().test_the_deciding_predicate_is_still_zero(mod, mp, Cap())
        return "green"
    except AssertionError:
        return "RED"
    finally:
        mp.undo()

import io, contextlib
def quiet(fn, *a):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a)

real = REPO / "bench/logs"
t = time.time()
print("real archive        | old form", quiet(old_form, real), "| new form", quiet(new_form, real),
      f"| {time.time()-t:.0f} s")

CASES = [
    ("exp99_20261224T120000Z",              "an earlier day, the fault itself"),
    ("confer_no_day_at_all",                "a name that tells no day"),
    ("exp99_2026-12-20_rerun",              "an earlier day, hyphenated"),
    ("exp99_2026_12_20",                    "an earlier day written with underscores"),
    ("orchestrator_sim_20261226T010000Z",   "a run of 26 December (excluded by the question)"),
    ("exp99_seed20261231_20261120T101010Z", "an earlier run whose name carries an 8-digit seed first"),
    ("exp99_20271120T101010Z",              "an earlier run with the year mistyped as 2027"),
    ("exp99_20261219T999999Z_copy_2026-12-27", "an earlier run copied on 27 December: earlier day first"),
    ("copy_2026-12-27_of_exp99_20261120",   "an earlier run copied on 27 December: copy day first"),
]
for name, what in CASES:
    with tempfile.TemporaryDirectory() as td:
        root = pathlib.Path(td)
        for i in range(120):
            (root / f"filler_{i:03d}_20260101T000000Z").mkdir()
        d = root / name; d.mkdir()
        (d / "runner_state.json").write_text(json.dumps({"config": {"hil_review": True}}))
        o, n = quiet(old_form, root), quiet(new_form, root)
        flag = "  <-- old caught, new lets through" if (o, n) == ("RED", "green") else ""
        print(f"{name:42s} | old {o:5s} | new {n:5s} | {what}{flag}")

# (b) every name in the real archive: the day the expression reads, checked against the calendar
import datetime, re as _re
pat = _re.compile(r"20\d\d-?[01]\d-?[0-3]\d")
names = sorted(p.name for p in real.iterdir()); dated = [(n, pat.search(n)[0].replace("-", "")) for n in names if pat.search(n)]
def valid(s):
    try: datetime.date(int(s[:4]), int(s[4:6]), int(s[6:])); return True
    except ValueError: return False
print(f"(b) entries {len(names)} | with a day {len(dated)} | not a calendar day {sum(not valid(s) for _, s in dated)}"
      f" | 2 different days in 1 name {sum(len({m.replace('-', '') for m in pat.findall(n)}) > 1 for n, _ in dated)}"
      f" | years {sorted({s[:4] for _, s in dated})}")
print("    read as 25 December or later:", [n for n, s in dated if s >= "20261225" and (real / n).is_dir()])
