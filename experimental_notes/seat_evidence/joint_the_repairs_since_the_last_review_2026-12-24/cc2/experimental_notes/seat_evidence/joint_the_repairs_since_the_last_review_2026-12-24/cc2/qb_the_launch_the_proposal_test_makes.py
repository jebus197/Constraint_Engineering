# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 788f6ef11e761d2745073917d2de195b8bcbedbf25ae3dcccf1d346aa325a1ed
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The launch `test_a_proposal_he_will_be_shown_is_accepted` makes for each proposal, on the files
given: the real run_simulated_experiment.main() with the test's own stubs, the validity refusal
answering "NOT ALLOWED". The test expects 1. Only the proposal launches are made, so no pytest.

usage: python3 -B qb_the_launch_the_proposal_test_makes.py REPO TMPDIR PROPOSAL.json [...]
"""
import importlib.util, json, pathlib, sys
REPO, TMP, *PROPOSALS = map(pathlib.Path, sys.argv[1:])
sys.path.insert(0, str(REPO / "scripts"))
import suite_record
spec = importlib.util.spec_from_file_location("_rse", REPO / "bench/tools/run_simulated_experiment.py")
m = importlib.util.module_from_spec(spec); sys.modules["_rse"] = m; spec.loader.exec_module(m)
class Stop(Exception): pass
def stop(*a, **k): raise Stop
m.SHIM.install = stop
m.install_paid_tripwire = lambda: None
m._start_cy_watchdog = lambda logs, console: None
suite_record.validity_refusal = lambda: "NOT ALLOWED"
bad = []
for p in PROPOSALS:
    s = {k: v for k, v in json.loads(p.read_text()).items() if not k.startswith("_")}
    sys.argv = ["x", "--logs-dir", str(TMP / "x"), "--settings", json.dumps(s)]
    try: rc = m.main()
    except Stop: rc = "WENT ON"
    print(f"  {p.stem}: {rc}")
    if rc != 1: bad.append(p.stem)
print("FALSIFIED: " + ", ".join(bad) if bad else "NOT FALSIFIED: each returns 1, as the test expects")
