"""Turn 8 trial (Orchestrator-SIM). Read-only on the run; writes only under its own cwd (scratch/).
CLAIM: the per-round target-integrity control (reference_runner_v3.py:21494) hashes REPO_ROOT/<test_article>, while the file the
falsifiers are pointed at, and the report names as `target_file` (:19897-19902, :20653), is the STAGED working copy. So
`target_hashes` / `target_integrity_events` describe a file other than `target_file`.
REPAIR B (additive): after the existing record is written, hash the staged copy as well, in its own try, into a separate key;
and after the closing fold record the hash once more as the folded hash.
The REAL `target_hash_event` is lifted from the runner by AST, not retyped.
usage: python3 -I -B keep/turn_008_staged_hash_trial.py <run_root> <logs_dir>
"""
import ast, json, os, sys, shutil, hashlib
from pathlib import Path
RUN, LOGS = sys.argv[1], sys.argv[2]
src = open(RUN + "/bench/reference_runner_v3.py", encoding="utf-8").read()
fn = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "target_hash_event"]
assert len(fn) == 1, "target_hash_event not found exactly once"
pristine = open(RUN + "/bench/dm/_memory.py", "rb").read()
folded = open(LOGS + "/working/_memory.py", "rb").read()
sha = lambda b: hashlib.sha256(b).hexdigest()[:12]
here = Path(os.getcwd()) / "scratch" / "t8"

def fresh(same_path=False):
    if here.exists(): shutil.rmtree(here)
    (here / "repo").mkdir(parents=True); (here / "staged").mkdir()
    (here / "repo" / "_memory.py").write_bytes(pristine)
    st = here / "repo" / "_memory.py" if same_path else here / "staged" / "_memory.py"
    st.write_bytes(pristine)
    ns = {"Path": Path, "_TARGET_HASH_PREV": {}}
    exec(compile(ast.Module(fn, []), "runner(real)", "exec"), ns)
    return here / "repo" / "_memory.py", st, ns["target_hash_event"]

def run(script, variant, same_path=False, staged_first=False):
    """script: {round: callable(staged_path)} run BEFORE that round's check; 'close': callable run after the last round."""
    repo, st, the = fresh(same_path)
    res = {}
    for r in range(6):
        if r in script: script[r](st)
        try:                                           # the existing outer try of the runner (:21493 ... :21718)
            if variant == "B" and staged_first:        # the WRONG placement, to show why the order matters
                h2, p2 = the(st)
                res.setdefault("staged_target_hashes", {})[str(r)] = h2
            h, prev = the(repo)
            res.setdefault("target_integrity_events", [])
            if prev: res["target_integrity_events"].append({"round": r, "file": "repo"})
            res.setdefault("target_hashes", {})[str(r)] = h
        except Exception as e:
            res.setdefault("lost_rounds", []).append(r)
        if variant == "B" and not staged_first:
            try:                                       # REPAIR B: own try, AFTER the existing record
                h2, p2 = the(st)
                res.setdefault("staged_target_events", [])
                if p2: res["staged_target_events"].append({"round": r, "from": p2[:12], "to": h2[:12]})
                res.setdefault("staged_target_hashes", {})[str(r)] = h2
            except Exception as e:
                res.setdefault("staged_target_unreadable", []).append(r)
    if "close" in script:
        script["close"](st)
        if variant == "B":
            res["staged_target_after_close"] = hashlib.sha256(st.read_bytes()).hexdigest()
    return res

def show(name, script, **kw):
    for v in ("A", "B"):
        r = run(script, v, **kw)
        print(f"  {v}: repo hashes {sorted(set(x[:12] for x in r.get('target_hashes', {}).values()))} x{len(r.get('target_hashes', {}))}"
              f" | repo events {len(r.get('target_integrity_events', []))}"
              + (f" | staged hashes x{len(r.get('staged_target_hashes', {}))} {sorted(set(x[:12] for x in r.get('staged_target_hashes', {}).values()))}"
                 f" | staged events {r.get('staged_target_events')}"
                 f" | after close {str(r.get('staged_target_after_close'))[:12]}"
                 f" | unreadable {r.get('staged_target_unreadable')}" if v == "B" else "")
              + (f" | ROUNDS WITH NO RECORD {r['lost_rounds']}" if r.get("lost_rounds") else ""))

print("reviewed", sha(pristine), " folded", sha(folded))
print("1. THIS RUN: staged copy untouched for 6 rounds, then the closing fold overwrites it")
show("this run", {"close": lambda st: st.write_bytes(folded)})
print("2. HAZARD (the Exp 47 pattern): the staged copy is edited before round 2 and put back before round 3")
show("edit", {2: lambda st: st.write_bytes(pristine + b"\n# edited\n"), 3: lambda st: st.write_bytes(pristine)})
print("3. BREAK: apply-back off, so the 'staged' path IS the repo path; edited before round 2")
show("same", {2: lambda st: st.write_bytes(pristine + b"\n# edited\n")}, same_path=True)
print("4. BREAK: the staged copy is deleted before round 4")
show("gone", {4: lambda st: st.unlink()})
print("4b. the same, with the new call placed BEFORE the existing record inside the existing try (wrong placement)")
r = run({4: lambda st: st.unlink()}, "B", staged_first=True)
print("  B-wrong: repo hashes x%d | ROUNDS WITH NO RECORD %s" % (len(r.get("target_hashes", {})), r.get("lost_rounds")))
print("5. BREAK: edited and put back inside one round (between two checks)")
def inside(st): st.write_bytes(pristine + b"#x"); st.write_bytes(pristine)
show("inside", {2: inside})
