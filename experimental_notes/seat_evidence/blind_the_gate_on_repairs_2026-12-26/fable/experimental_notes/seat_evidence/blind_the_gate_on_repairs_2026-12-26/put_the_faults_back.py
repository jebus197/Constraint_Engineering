# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8a4662de5a9154420f8fc54e8c62bab3f78508e228a0c4b5f9deb6a5d2f4794a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Each of the 3 repaired tests against the fault it was written for, and against inputs made to slip past its new form.
usage: put_the_faults_back.py COPY      COPY = a copy of the project outside the repository tree (its on_path.py and its
ticket store are changed and put back). The repository itself and the run's folder are only read. No pytest run is started."""
import copy, importlib.util, json, os, pathlib, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent
NAME = "orchestrator_sim_20261225T234012Z"
ROOT = next(p for p in HERE.parents if (p / "bench/logs" / NAME).is_dir())
COPY = pathlib.Path(sys.argv[1]).resolve()
assert ROOT not in COPY.parents and COPY != ROOT
sys.path.insert(0, str(ROOT)); sys.dont_write_bytecode = True
import pytest  # noqa: E402


def load(name, tree=ROOT):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_").replace(".py", ""), tree / "bench/tests" / name)
    mod = importlib.util.module_from_spec(spec); sys.modules[spec.name] = mod; spec.loader.exec_module(mod)
    return mod


def outcome(fn, *a):
    try:
        fn(*a); return "PASS"
    except AssertionError as e:
        return "FAIL: " + (str(e).splitlines() or ["(no message)"])[0][:150]
    except pytest.skip.Exception as e:
        return f"SKIP: {e}"


# ------------------------------------------------------------------------------------------------ 1. the on-path test
print("1. test_unreachable_blockers_are_counted_not_dropped, with on_path.survey changed in the copy")
src = COPY / "bench/on_path.py"; was = src.read_text()
OLD = '    unreachable = tuple(sorted(\n        f"{t.kind}:{t.tid}" for t in blocking if not t.task_ref))\n'
assert was.count(OLD) == 1
FAULTS = {"unchanged": OLD,
          "blockers without an entry are dropped": "    unreachable = ()\n",
          "every blocker is called unreachable": OLD.replace(" if not t.task_ref", ""),
          "dropped only when the live store is read (store=None)": OLD.rstrip("\n") + "\n    unreachable = unreachable if store is not None else ()\n"}
PROBE = r'''
import importlib.util, pathlib, sys, tempfile
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("t", pathlib.Path(sys.argv[1]) / "bench/tests/test_the_on_path_partition_binds_2026-11-29.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def run(fn, *a):
    try: fn(*a); return "PASS"
    except AssertionError as e: return "FAIL"
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t); lst = t / "MINI.md"; lst.write_text(m.MINI, encoding="utf-8")
    new = run(m.TestTheDisagreementIsReportedNotHidden().test_unreachable_blockers_are_counted_not_dropped, lst, m.TicketStore(t / "tickets.jsonl"))
def old_form():                                   # the form before 26 December, from the diff of the brief
    s = m.on_path.survey(); assert s.unreachable; assert all(":" in u for u in s.unreachable)
print("new form", new, "| old form, on the copy's live store:", run(old_form))
'''
tickets = COPY / "bench/tickets"; kept = pathlib.Path(tempfile.mkdtemp()) / "tickets"; shutil.copytree(tickets, kept)
try:
    for live in ("as it is today (no blocker)", "with 1 blocker of B20 that names no entry"):
        if live.startswith("with"):
            r = subprocess.run([sys.executable, "-B", "-c", "import sys; sys.path.insert(0, sys.argv[1]); from bench.ticket_store import TicketStore; s = TicketStore();"
                                " t, _ = s.propose('pf', 'seat probe: a blocker that names no entry', 'seat probe: a blocker that names no entry stops the run', 'test');"
                                " s.set_blocks(t.tid, 'B20', 'seat probe: it stops the run outright'); print('      added to the COPY store:', t.tid)", str(COPY)], capture_output=True, text=True, cwd=COPY)
            print(r.stdout.rstrip() or r.stderr[-300:])
        for name, new in FAULTS.items():
            src.write_text(was.replace(OLD, new))
            r = subprocess.run([sys.executable, "-B", "-c", PROBE, str(COPY)], capture_output=True, text=True, cwd=COPY)
            print(f"   live store {live:42s} | survey {name:55s} -> {(r.stdout.strip() or r.stderr.strip()[-200:])}")
finally:
    src.write_text(was); shutil.rmtree(tickets); shutil.copytree(kept, tickets)
print("   the copy's on_path.py and ticket store are as they were:", src.read_text() == was)

# ------------------------------------------------------------------------------------------------ 2. the closure test
print("2. test_the_unbacked_closure_count_is_still_what_the_comment_says, on the archive plus 1 made-up run")
m = load("test_a_models_word_does_not_close_a_finding_2026-11-03.py")
REAL = m.LOGS


def old_word():                                   # the form before 26 December, from the diff of the brief
    total = unbacked = 0
    for rep in sorted(m.LOGS.glob("*/*_report.json")):
        if "sandbox_harvest" in str(rep):
            continue
        try:
            d = json.loads(rep.read_text(errors="replace"))
        except Exception:  # noqa: BLE001
            continue
        ents = ((d.get("registry") or {}).get("entries")) or {}
        if not isinstance(ents, dict):
            continue
        for e in ents.values():
            if isinstance(e, dict) and e.get("status") == "CLOSED" and e.get("status_mechanism") == "verified_flag":
                total += 1
                unbacked += not (e.get("falsifier_verdict") == "CONFIRMED" or e.get("bugzilla_verified"))
    assert (unbacked, total) == (34, 412), f"the archive now shows {unbacked} of {total} unbacked closures, not 34 of 412"


def entry(proof, mechanism="verified_flag"):
    return {"status": "CLOSED", "status_mechanism": mechanism, "falsifier_verdict": "CONFIRMED" if proof else "REFUTED"}


CASES = {"nothing added": None,
         "a run begun 27 December, 1 closure without proof": {"start_time": "2026-12-27T10:00:00+00:00", "registry": {"entries": {"C1": entry(False)}}},
         "a run that does not say when it began, 1 without proof": {"registry": {"entries": {"C1": entry(False)}}},
         "a run begun 27 December, start_time as seconds since 1970, 1 without proof": {"start_time": 1798365600.0, "registry": {"entries": {"C1": entry(False)}}},
         "a run dated 1 October, 1 closure without proof": {"start_time": "2026-10-01T10:00:00+00:00", "registry": {"entries": {"C1": entry(False)}}},
         "a run begun 27 December, 2 closures with proof": {"start_time": "2026-12-27T10:00:00+00:00", "registry": {"entries": {"C1": entry(True), "C2": entry(True)}}},
         "a run begun 27 December, 1 closure without proof by another route than verified_flag": {"start_time": "2026-12-27T10:00:00+00:00", "registry": {"entries": {"C1": entry(False, "")}}}}
T = m.TestTheArchiveFigureIsRecomputed()
for name, made in CASES.items():
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for f in REAL.iterdir():
            if f.is_dir():
                os.symlink(f, t / f.name)
        if made:
            (t / "made_up_run").mkdir(); (t / "made_up_run" / "x_report.json").write_text(json.dumps(made))
        m.LOGS = t
        print(f"   {name:88s} | new form {outcome(T.test_the_unbacked_closure_count_is_still_what_the_comment_says)[:60]:60s} | old form {outcome(old_word)[:70]}")
m.LOGS = REAL

# --------------------------------------------------------------------------------------------------- 3. the mode test
print("3. test_no_archived_report_yields_a_disagreement, on the 4 archived reports that disagree plus 1 made-up report")
m = load("test_a_declared_mode_is_reconciled_2026-10-18.py")
REAL_REPO, KNOWN = m.REPO, dict(m.KNOWN_ARCHIVE_DISAGREEMENTS)
reports = {r: next((ROOT / "bench/logs" / r).glob("*_report.json")) for r in KNOWN}
this = json.loads(reports[NAME].read_text())


def changed(**effects):
    d = copy.deepcopy(this); d["mode_effects"].update(effects); return d


MADE = {"nothing added": None,
        "the same report under the name of a next run": ("made_up_next_run_20270105T000000Z", this),
        "a next run, the finer rule fed no round (both rules stood by)": ("made_up_next_run_20270105T000000Z", changed(hierarchical_novelty_convergence={"substituted": [], "fell_back": []})),
        "THIS run's name, but the finer rule fed no round": (NAME + "_", None)}
for name, made in MADE.items():
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for r, p in reports.items():
            (t / "bench/logs" / r).mkdir(parents=True)
            if name.startswith("THIS") and r == NAME:
                (t / "bench/logs" / r / p.name).write_text(json.dumps(changed(hierarchical_novelty_convergence={"substituted": [], "fell_back": []})))
            else:
                os.symlink(p, t / "bench/logs" / r / p.name)
        if made and made[1] is not None:
            (t / "bench/logs" / made[0]).mkdir(); (t / "bench/logs" / made[0] / "x_report.json").write_text(json.dumps(made[1]))
        m.REPO = t
        print(f"   {name:62s} -> {outcome(m.test_no_archived_report_yields_a_disagreement)[:200]}")
m.REPO = REAL_REPO
m.KNOWN_ARCHIVE_DISAGREEMENTS = {k: v for k, v in KNOWN.items() if k != NAME}
print(f"   the real archive, the new row taken out {'':22s} -> {outcome(m.test_no_archived_report_yields_a_disagreement)[:200]}")
m.KNOWN_ARCHIVE_DISAGREEMENTS = KNOWN
