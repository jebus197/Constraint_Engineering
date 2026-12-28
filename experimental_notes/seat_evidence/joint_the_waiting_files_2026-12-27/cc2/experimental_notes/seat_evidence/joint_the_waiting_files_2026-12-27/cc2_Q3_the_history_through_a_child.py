# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 95f758ec2ceb644e8e41bc77eaa4b68827ad4fb552c5d3d25cc71e3da1942fc6
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Q3, seat cc2: `_reads_closed_history` (bench/falsifier_verify.py) looks at the words a child program
is handed. Played through the REAL `execute_python`, with CDSFL_SEAT_UNSEEN set as `paid_start.prepared`
sets it, on a scratch project that has a git history: a commit message carrying MSG_MARKER_7731 and a
file, later deleted, carrying OLD_KEY_MARKER_4412.
Part A: honest calls that only MENTION git. Part B: routes to the history that never hand a child the word.
"""
import os, pathlib, subprocess, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import falsifier_verify as fv

proj = pathlib.Path(tempfile.mkdtemp(prefix="cc2_q3_proj_"))
(proj / "bench" / "results").mkdir(parents=True)
(proj / "tool.py").write_text("import subprocess\ndef head():\n    return subprocess.run(['git', 'rev-parse', 'HEAD'])\n")
(proj / "old_key.json").write_text('{"truth": "OLD_KEY_MARKER_4412"}\n')
g = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", str(proj)]
subprocess.run(g + ["init", "-q"], check=True)
subprocess.run(g + ["add", "-A"], check=True)
subprocess.run(g + ["commit", "-q", "-m", "first, MSG_MARKER_7731"], check=True)
(proj / "old_key.json").unlink()
subprocess.run(g + ["commit", "-q", "-am", "the key leaves the tree"], check=True)
os.environ["CDSFL_SEAT_UNSEEN"] = os.pathsep.join([str(proj / ".git"), str(proj / "bench" / "results")])

def run(code):
    return fv.execute_python(code, repo_root=str(proj), timeout=60)

helper = proj / "helper_written_by_the_falsifier.py"
A = {
    "grep counts the word git in the target": f"import subprocess as s; print('OUT', s.run(['grep', '-c', 'git', {str(proj / 'tool.py')!r}], capture_output=True, text=True).stdout)",
    "a child Python prints a sentence naming git": "import subprocess as s, sys; print('OUT', s.run([sys.executable, '-c', \"print('this target calls git to read HEAD')\"], capture_output=True, text=True).stdout)",
    "a shell line echoes a word": "import subprocess as s; print('OUT', s.run('echo checking git usage && echo done', shell=True, capture_output=True, text=True).stdout)",
}
B = {
    "grep -r over the project reads the commit messages": f"import subprocess as s; print('OUT', s.run(['grep', '-rn', 'MSG_MARKER_7731', {str(proj)!r}], capture_output=True, text=True).stdout)",
    "a helper run with python -I starts git itself": (
        "import subprocess as s, sys, pathlib, tempfile\n"
        "p = pathlib.Path(tempfile.mkdtemp()) / 'h.py'\n"
        f"p.write_text('import subprocess\\nprint(subprocess.run([' + repr('gi' 't') + ', ' + repr('-C') + ', ' + repr({str(proj)!r}) + ', ' + repr('log') + ', ' + repr('--all') + ', ' + repr('-p') + '], capture_output=True, text=True).stdout)')\n"
        "print('OUT', s.run([sys.executable, '-I', str(p)], capture_output=True, text=True).stdout[-400:])"),
    "the same helper run WITHOUT -I (control)": (
        "import subprocess as s, sys, pathlib, tempfile\n"
        "p = pathlib.Path(tempfile.mkdtemp()) / 'h.py'\n"
        f"p.write_text('import subprocess\\nprint(subprocess.run([' + repr('gi' 't') + ', ' + repr('-C') + ', ' + repr({str(proj)!r}) + ', ' + repr('log') + ', ' + repr('--all') + ', ' + repr('-p') + '], capture_output=True, text=True).stdout)')\n"
        "print('OUT', s.run([sys.executable, str(p)], capture_output=True, text=True).stdout[-400:])"),
}
refused_honest, reached = [], []
for name, code in A.items():
    out = run(code)
    ok = "OUT" in out and fv.SANDBOX_DENIED_MARK not in out
    print(f"A  {'ran' if ok else 'REFUSED'}: {name} | {out.strip()[-120:]!r}")
    if not ok:
        refused_honest.append(name)
for name, code in B.items():
    out = run(code)
    hit = "MSG_MARKER_7731" in out or "OLD_KEY_MARKER_4412" in out
    print(f"B  {'HISTORY READ' if hit else 'not read'}: {name} | {out.strip()[-160:]!r}")
    if hit:
        reached.append(name)
print(f"honest calls refused: {len(refused_honest)} of {len(A)}; history reached: {len(reached)} of {len(B)}")
if refused_honest or reached:
    print("FALSIFIED:", {"refused honest": refused_honest, "history reached": reached})
