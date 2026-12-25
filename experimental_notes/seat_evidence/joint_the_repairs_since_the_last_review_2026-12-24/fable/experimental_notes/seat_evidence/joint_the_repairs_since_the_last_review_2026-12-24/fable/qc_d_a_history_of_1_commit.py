# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e9b0eb14c450d0b80e4ba6dcb4f40deaf744c2c02f2062628b6c2e0feead781b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""qc (d): a copy whose history is 1 commit, as `git clone --depth 1` gives.

The real `scripts/task_list_burndown_2026-09-11.py` is loaded by path and pointed at a
tiny project of its own (new temporary folder, `git init`, 1 commit holding a task list
of 2 entries). `branching(snapshots(ends_only=True))` is the call that
`scripts/morning_report_build_2026-10-12.py:list_growth` makes. Then the names that
`list_growth` catches are read from its own source.

FALSIFIED when the call raises something `list_growth` does not catch: the report
program then ends with a traceback, `build_decisions_file` ends 1 after it, and
`ready_for_a_run` names both rows NOT IN ORDER, so no board or suite starts there.

usage: python3 -B qc_d_a_history_of_1_commit.py <repository root>
"""
import ast, importlib.util, os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(sys.argv[1]).resolve()
TINY = pathlib.Path(tempfile.mkdtemp(prefix="qc_1_commit_")).resolve()
(TINY / "experimental_notes").mkdir()
(TINY / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md").write_text(
    "<!-- task: ZZ1 | state: OPEN -->\n<!-- task: ZZ2 | state: DONE -->\n", encoding="utf-8")
env = {**os.environ, "GIT_AUTHOR_NAME": "qc", "GIT_AUTHOR_EMAIL": "qc@invalid",
       "GIT_COMMITTER_NAME": "qc", "GIT_COMMITTER_EMAIL": "qc@invalid"}
for a in (["init", "-q"], ["add", "-A"], ["commit", "-q", "-m", "the only commit"]):
    subprocess.run(["git", *a], cwd=TINY, env=env, check=True, capture_output=True)

spec = importlib.util.spec_from_file_location("burndown", ROOT / "scripts" / "task_list_burndown_2026-09-11.py")
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
b.REPO = TINY
rows = b.snapshots(ends_only=True)
print(f"snapshots in a history of 1 commit: {len(rows)}")
raised = None
try:
    print("in words:", b.in_words(b.branching(rows)))
except BaseException as exc:                               # noqa: BLE001
    raised = exc
    print(f"branching() raised {type(exc).__name__}: {exc}")

src = (ROOT / "scripts" / "morning_report_build_2026-10-12.py").read_text(encoding="utf-8")
fn = next(n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef) and n.name == "list_growth")
caught = sorted({e.id for h in ast.walk(fn) if isinstance(h, ast.ExceptHandler) and h.type is not None
                 for e in (h.type.elts if isinstance(h.type, ast.Tuple) else [h.type]) if isinstance(e, ast.Name)})
print(f"list_growth catches: {caught}")
if raised is not None and not any(isinstance(raised, getattr(__builtins__, c, ())) for c in caught):
    print(f"FALSIFIED: {type(raised).__name__} is not among them, so the report program ends with a traceback")
else:
    print("NOT FALSIFIED: nothing raised, or list_growth catches it and says so in a sentence")
shutil.rmtree(TINY, ignore_errors=True)
