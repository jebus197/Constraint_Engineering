"""Orchestrator cross-test, run on COPIES only. Runs finding D's falsifier against
(a) the pristine target, (b) D's own corrected copy, (c) the corrected copy of the
entry the harness folded D onto. Reads runner_state.json read-only."""
import json, os, subprocess, sys, shutil, hashlib, tempfile
RUN = "/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_sim.B5jgP1fO/run"
LOGS = RUN + "/bench/logs/orchestrator_sim_20261225T234012Z"
WORK = "/Users/georgejackson/CDSFL_review_targets/orchestrator_sim_20261225T234012Z"
HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(LOGS + "/runner_state.json"))["registry"]["entries"]
PRISTINE = open(RUN + "/bench/dm/_memory.py").read()
assert hashlib.sha256(PRISTINE.encode()).hexdigest().startswith("b468f3e0dd5754ef")

def run(falsifier, target_src, timeout=90):
    d = tempfile.mkdtemp(dir=HERE)
    os.makedirs(d + "/bench/dm")
    for p in (d + "/_memory.py", d + "/bench/dm/_memory.py"):
        open(p, "w").write(target_src)
    code = falsifier.replace(WORK, d).replace(RUN, d)
    open(d + "/f.py", "w").write(code)
    env = dict(os.environ, CDSFL_TARGET_ROOT=d, CDSFL_TARGET_FILE=d + "/_memory.py", PYTHONPATH=d)
    try:
        p = subprocess.run([sys.executable, "f.py", d + "/_memory.py"], cwd=d, env=env,
                           capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        shutil.rmtree(d, ignore_errors=True); return "ERROR(timeout)", ""
    out = p.stdout + p.stderr
    shutil.rmtree(d, ignore_errors=True)
    if "FALSIFIED" in p.stdout or "AssertionError" in p.stderr:
        v = "CONFIRMED"
    elif p.returncode == 0:
        v = "REFUTED(quiet)"
    else:
        v = "ERROR(rc=%d)" % p.returncode
    return v, out.strip().splitlines()[-1][:150] if out.strip() else ""

if __name__ == "__main__":
    pairs = json.loads(sys.argv[1])
    for d_id, targets in pairs:
        f = E[d_id]["falsifier_code"]
        print(f"== falsifier of {d_id} ({E[d_id]['source_model']}, round {E[d_id]['open_since_round']})")
        v, last = run(f, PRISTINE); print(f"   on PRISTINE target            : {v:16s} | {last}")
        for t in targets:
            cc = E[t].get("corrected_copy")
            if not cc:
                print(f"   on corrected copy of {t}     : (entry carries no corrected copy)"); continue
            v, last = run(f, cc); print(f"   on corrected copy of {t}     : {v:16s} | {last}")
