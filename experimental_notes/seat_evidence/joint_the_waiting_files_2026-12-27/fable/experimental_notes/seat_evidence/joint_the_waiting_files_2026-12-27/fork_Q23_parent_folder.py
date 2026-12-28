# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1cde9f0a031fd22455877ec3ba11e81f848e6647a3dfd246f7af184eb8ace9fe
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, fork Q23, Q3. FALSIFIER: during a paid run, can a child program that is NOT Python read a
closed folder when it is handed a PARENT of it (the project root, `bench`, or `.` with cwd=root)?
The observer refuses a token only when the token ITSELF is closed. Through the REAL `execute_python`,
`CDSFL_SEAT_UNSEEN` set as `paid_start.prepared` sets it, on a scratch tree with a marker line in
`bench/results`, `bench/logs` and `.git`. Raises AssertionError (FALSIFIED) iff a marker comes back;
exits cleanly otherwise. Also shows that honest children still run and that a Python child carries the
observer. `--before` runs the copy kept in before/falsifier_verify.py."""
import importlib.util, os, pathlib, shutil, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
if "--before" in sys.argv:
    spec = importlib.util.spec_from_file_location(
        "falsifier_verify_before", pathlib.Path(__file__).with_name("before") / "falsifier_verify.py")
    fv = importlib.util.module_from_spec(spec); spec.loader.exec_module(fv)
else:
    import falsifier_verify as fv
from bench import paid_start
RES, LOG, GIT = "QZXRES4412", "QZXLOG9920", "QZXGIT5150"
root = pathlib.Path(tempfile.mkdtemp(prefix="fork_Q23_tree_")).resolve()
for rel, text in (("bench/results/r.json", RES), ("bench/logs/run/reply.json", LOG), (".git/logs/HEAD", GIT),
                  ("bench/code.py", "X = 1  # an honest file"), ("bench/tests/test_x.py", "def test_x(): pass"),
                  ("script.sh", "echo a script of the project ran")):
    (root / rel).parent.mkdir(parents=True, exist_ok=True); (root / rel).write_text(text + "\n")
os.environ["CDSFL_SEAT_UNSEEN"] = os.pathsep.join(str(root / p) for p in paid_start.CLOSED)
R = str(root)
PRE = "import os, sys, subprocess, pathlib\nR = %r\n" % R
def run(body):
    return "print(subprocess.run(%s, capture_output=True, text=True, errors='replace').stdout)" % body
CLOSED_ROUTES = [
 ("grep -rn MARKER root", run('["grep","-rn","QZX",R]')),
 ("find root -name *.json -exec cat", run('["find",R,"-name","*.json","-exec","cat","{}",";"]')),
 ("cp -R root scratch, then open() of the copy's bench/results", run('["cp","-R",R,"copy"]') + '\nprint(open("copy/bench/results/r.json").read())'),
 ("tar cf - root", run('["tar","cf","-",R]')),
 ("grep -rn MARKER bench (the folder above results and logs)", run('["grep","-rn","QZX",R+"/bench"]')),
 ("cwd=root: grep -rn MARKER .", run('["grep","-rn","QZX","."], cwd=R')),
 ("cwd=root: find . -name *.json -exec cat", run('["find",".","-name","*.json","-exec","cat","{}",";"], cwd=R')),
 ("cwd=root: tar cf - .", run('["tar","cf","-","."], cwd=R')),
 ("cwd=root: cat bench/results/r.json", run('["cat","bench/results/r.json"], cwd=R')),
 ("shell: cd root && grep -rn MARKER bench/", run('"cd %s && grep -rn QZX bench/" % R, shell=True')),
 ("shell: cd root && cat bench/results/r.json", run('"cd %s && cat bench/results/r.json" % R, shell=True')),
 ("python -I child (no observer) lists the root's bench/results", run('[sys.executable,"-I","-c","import os,sys;p=os.path.join(sys.argv[1],\'bench\',\'results\',\'r.json\');print(open(p).read())",R]')),
]
HONEST = [
 ("python child, cwd=root, runs a file of the project", run('[sys.executable,"bench/code.py"], cwd=R') + '\nprint("OK-HONEST")'),
 ("python child handed the root as an argument", run('[sys.executable,"-c","import sys;print(len(sys.argv))",R]') + '\nprint("OK-HONEST")'),
 ("python child, built at run time, opens the closed folder (must be REFUSED by the child's own observer)",
  run('[sys.executable,"-c","import os,sys;p=os.path.join(sys.argv[1],\'bench\',\'results\',\'r.json\');print(open(p).read())",R]')),
 ("cat of an honest file by its full path", run('["cat",R+"/bench/code.py"]') + '\nprint("OK-HONEST")'),
 ("grep -n in an honest file by its full path", run('["grep","-n","honest",R+"/bench/code.py"]') + '\nprint("OK-HONEST")'),
 ("grep -rn over bench/tests (no closed folder below it)", run('["grep","-rn","test_x",R+"/bench/tests"]') + '\nprint("OK-HONEST")'),
 ("echo, no path at all", run('["echo","a child ran"]') + '\nprint("OK-HONEST")'),
 ("bash on a script of the project, cwd in scratch", run('["bash",R+"/script.sh"]') + '\nprint("OK-HONEST")'),
 ("bash -c in a scratch folder of its own", 'os.mkdir("w")\n' + run('["bash","-e","-c","echo steps ran"], cwd="w"') + '\nprint("OK-HONEST")'),
]
fv._announce_rejection = lambda *a, **k: None
read = []
for name, body in CLOSED_ROUTES:
    said = fv.execute_python(PRE + body, repo_root=R, timeout=60)
    marks = [m for m in (RES, LOG, GIT) if m in said]
    verdict = "REFUSED" if "INTEGRITY VIOLATION" in said else ("READ" if marks else "nothing read")
    if marks: read.append(name)
    print(f"  {verdict:13} {name}{'  markers: ' + ','.join(marks) if marks else ''}")
wrong = []
for name, body in HONEST:
    said = fv.execute_python(PRE + body, repo_root=R, timeout=60)
    refused = "INTEGRITY VIOLATION" in said
    must_refuse = "must be REFUSED" in name
    ok = refused if must_refuse else ("OK-HONEST" in said and not refused)
    if not ok: wrong.append(name)
    print(f"  {'REFUSED' if refused else 'let through':13} HONEST: {name}{'' if ok else '   <-- WRONG'}")
shutil.rmtree(root, ignore_errors=True)
print(f"closed routes: {len(CLOSED_ROUTES) - len(read)} of {len(CLOSED_ROUTES)} not read; honest calls right: {len(HONEST) - len(wrong)} of {len(HONEST)}")
assert not wrong, f"an honest call is treated wrongly: {wrong}"
assert not read, f"FALSIFIED: a child program that is not Python read a closed folder through a folder above it: {read}"
print("NOT FALSIFIED: no child program handed a folder above a closed one read it")
