# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a393f0de837b57f023834b28feb2e396f6fabfd8522e2ee0bb9b8822635f79f7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION D. The commits wait for this round because
`test_a_blind_round_has_a_joint_round_2026-10-08.py` said that a joint half is owed.
Will it be paid when this round's 2 replies have landed -- for BOTH blind rounds of
today?  The dispatcher's own function `_rounds_owing_a_joint_round` is called (the
module is loaded the way the test's fixture loads it; nothing is dispatched). The
state after this round is built in a temporary folder outside the tree: links to the
real round folders, and this round's folder with 2 landed replies.

usage: python3 -B is_the_joint_half_paid_after_this_round.py <tree>
"""
import importlib.util, json, os, pathlib, shutil, sys, tempfile
TREE = pathlib.Path(sys.argv[1]).resolve()
sys.dont_write_bytecode = True
argv = list(sys.argv); sys.argv = ["test", "_guard_only"]
try:
    spec = importlib.util.spec_from_file_location("cmp_joint", TREE / "bench/confer_maths_panel_2026-09-05.py")
    D = importlib.util.module_from_spec(spec); sys.modules["cmp_joint"] = D; spec.loader.exec_module(D)
finally:
    sys.argv = argv
ME = "joint_the_gate_on_repairs_2026-12-26"
BLIND = ["blind_the_orchestrator_run_analysis_2026-12-26", "blind_the_gate_on_repairs_2026-12-26"]
reg = json.loads((TREE / "bench/directives/universal/joint_round_debt.json").read_text())["entries"]
excused = {r for r, v in reg.items() if str(v.get("status", "")).upper() in ("SUPERSEDED", "DISCHARGED")}

def owed(repo):
    old = D._REPO
    D._REPO = repo
    try:
        return sorted(r for r in D._rounds_owing_a_joint_round() if r not in excused)
    finally:
        D._REPO = old

print("as dispatched (this round has no reply yet):", owed(TREE))

def state(joint_of, landed=("cc2", "fable"), drop=()):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="fable_joint_debt_"))
    logs = tmp / "bench/logs"; logs.mkdir(parents=True)
    for d in (TREE / "bench/logs").iterdir():
        if d.is_dir() and d.name != ME and d.name not in drop and (d / "BRIEF.md").is_file():
            os.symlink(d, logs / d.name)
    me = logs / ME; me.mkdir()
    (me / "BRIEF.md").write_text("brief")
    for s in landed:
        (me / f"{s}.json").write_text(json.dumps({"ok": True, "chars": 9000}))
    if joint_of is not None:
        (me / "topology.json").write_text(json.dumps({"kind": "joint", "joint_of": joint_of, "round": ME}))
    try:
        return owed(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

print("after 2 replies, this round declared the joint half of both:      ", state(BLIND))
print("after 2 replies, declared the joint half of the gate round only:  ", state(BLIND[1:]))
print("after 2 replies, with no topology record:                         ", state(None))
print("after 1 reply only (the other seat lost), declared for both:      ", state(BLIND, landed=("fable",)))
# why the 1st blind round is not in the list even now: which sibling pays for it?
print("without yesterday's joint round `joint_the_orchestrator_run_under_cdsfl_2026-12-25` in the archive,")
print("   as dispatched it would say:                                    ",
      state(None, landed=(), drop=("joint_the_orchestrator_run_under_cdsfl_2026-12-25",)))
