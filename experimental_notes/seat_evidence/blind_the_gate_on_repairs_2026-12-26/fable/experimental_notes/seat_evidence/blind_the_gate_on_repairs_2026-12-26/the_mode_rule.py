# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7d5025847ba33d2285a5e6b417ba76e5acddc5871ea93adb1ed68a64b3966f28
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The rule this seat put into bench/tests/test_a_declared_mode_is_reconciled_2026-10-18.py, against its own faults.
usage: the_mode_rule.py TREE      Functions are called directly; no pytest run is started. It writes into temporary folders only."""
import copy, importlib.util, json, os, pathlib, sys, tempfile
TREE = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(TREE)); sys.dont_write_bytecode = True
NAME = "orchestrator_sim_20261225T234012Z"
spec = importlib.util.spec_from_file_location("mode_test", TREE / "bench/tests/test_a_declared_mode_is_reconciled_2026-10-18.py")
m = importlib.util.module_from_spec(spec); sys.modules["mode_test"] = m; spec.loader.exec_module(m)


def outcome(fn, *a):
    try:
        fn(*a); return "PASS"
    except AssertionError as e:
        return "FAIL: " + " ".join(str(e).split())[:170]


def new_test():
    with tempfile.TemporaryDirectory() as t:
        return outcome(m.test_the_designed_relation_is_read_from_each_report_not_from_its_name, pathlib.Path(t))


rule, known = m._the_finer_rule_fed_every_round, dict(m.KNOWN_ARCHIVE_DISAGREEMENTS)
print("1. AS DELIVERED")
print("   the archive test:", outcome(m.test_no_archived_report_yields_a_disagreement))
print("   the new test on made-up reports:", new_test())
this = json.loads(next((TREE / "bench/logs" / NAME).glob("*_report.json")).read_text())
print("   the rule on the orchestrator run's own report:", rule(this), "| on the 3 other registered runs:",
      [rule(json.loads(next((TREE / "bench/logs" / r).glob("*_report.json")).read_text())) for r in known if r != NAME])
print("2. THE RULE BROKEN ON PURPOSE (the new test must fail both times)")
m._the_finer_rule_fed_every_round = lambda d: True
print("   a rule that excuses everything:", new_test())
m._the_finer_rule_fed_every_round = lambda d: False
print("   a rule that excuses nothing:   ", new_test(), "| the archive test, which then rests on the 4 rows:", outcome(m.test_no_archived_report_yields_a_disagreement))
m._the_finer_rule_fed_every_round = rule
print("3. A NEXT RUN, in a made-up archive beside the 4 registered reports")
reports = {r: next((TREE / "bench/logs" / r).glob("*_report.json")) for r in known}


def changed(**effects):
    d = copy.deepcopy(this); d["mode_effects"].update({k: v for k, v in effects.items() if k in d["mode_effects"]})
    d.update({k: v for k, v in effects.items() if k not in d["mode_effects"]}); return d


MADE = {"the same relation as this run (equal series)": this,
        "the same, but the 2 series differ in round 1": changed(location_crit_series=[2, 1, 0, 0, 0, 0]),
        "the location-keyed rule failed in round 3": changed(location_keyed_convergence={"substituted": [], "fell_back": [3]}),
        "the finer rule fed no round": changed(hierarchical_novelty_convergence={"substituted": [], "fell_back": []})}
real = m.REPO
for name, made in MADE.items():
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for r, p in reports.items():
            (t / "bench/logs" / r).mkdir(parents=True); os.symlink(p, t / "bench/logs" / r / p.name)
        (t / "bench/logs/made_up_next_run_20270105T000000Z").mkdir(); (t / "bench/logs/made_up_next_run_20270105T000000Z/x_report.json").write_text(json.dumps(made))
        m.REPO = t
        print(f"   {name:48s} -> {outcome(m.test_no_archived_report_yields_a_disagreement)}")
m.REPO = real
m.KNOWN_ARCHIVE_DISAGREEMENTS = {k: v for k, v in known.items() if k != NAME}
print("4. THE REAL ARCHIVE WITH THE ROW OF 26 DECEMBER TAKEN OUT:", outcome(m.test_no_archived_report_yields_a_disagreement), "(the rule alone carries this run)")
m.KNOWN_ARCHIVE_DISAGREEMENTS = known
