# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7e807f41a71b1fc37de183474c903bc5f4a023280aeacd9b99a3e03fe6a905e7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question C: the close with `apply_fixes_back_enabled=True`, which B20 has and PLAYS has not.

usage: python3 -B qc_the_close_with_fixes_folded_back.py <REPO> <SCRATCH>

RunnerConfig's own default is True and neither proposal for B20 sets it, so B20 folds fixes
back at its close. The rehearsal in the test file plays with it False. Here PLAYS is run with
2 textual changes: `apply_fixes_back_enabled=True, test_cmd="python3 -c pass"` (a check that
always passes and starts no pytest), and a leg `throughC` that is cut off where the sweep
begins, which is AFTER the fold-back of the close. 3 rounds straight through are then held
against 3 rounds cut off in the close and carried on, with the test's own `_differs`.

Both runs have a folder of the SAME name, `run`, below 2 different folders: the run's name
stands in the working copy's path and in every prompt, so 2 names of different length gave
14 differences that were the names' own (first attempt, kept in the report). And the
2 folders above them have names of 1 length, `ab_whole` and `ab_cutxx`: the whole path stands
in each prompt 3 times, and the prompt's length is recorded.
"""
import ast
import json
import pathlib
import re
import subprocess
import sys
import time

REPO, TMP = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
src = (REPO / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py").read_text()
tree = ast.parse(src)
ns = {"re": re}
for node in tree.body:
    if (isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "_CLOCK") or (
            isinstance(node, ast.FunctionDef) and node.name == "_differs"):
        exec(compile(ast.Module([node], []), "from the test", "exec"), ns)
PLAYS = next(ast.literal_eval(n.value) for n in tree.body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PLAYS")
text = PLAYS
for old, new in [
    ("apply_fixes_back_enabled=False,", 'apply_fixes_back_enabled=True, test_cmd="python3 -c pass",'),
    # so that the close has a fix to fold back: the finding whose repair was scored is CLOSED
    # at the moment the close asks, in both legs alike (nothing else in the played data is)
    ("core = REPO / \"bench/directives/universal/cdsfl_core_formal.md\"\n",
     "_promote = R._apply_back_promote\n"
     "def _closed_first(registry, n):\n"
     "    for cid, e in registry.entries.items():\n"
     "        if 'import time  # F1' in (e.get('proposed_fix') or ''):\n"
     "            e['status'] = 'CLOSED'\n"
     "    return _promote(registry, n)\n"
     "R._apply_back_promote = _closed_first\n"
     "core = REPO / \"bench/directives/universal/cdsfl_core_formal.md\"\n"),
    ('if HOW in ("close", "halt"):', 'if HOW in ("close", "halt", "throughC"):'),
    ('resume=HOW not in ("through", "agree", "cut0", "close", "halt", "clock"))',
     'resume=HOW not in ("through", "agree", "cut0", "close", "halt", "clock", "throughC"))'),
]:
    assert text.count(old) == 1, old
    text = text.replace(old, new)
TMP.mkdir(parents=True, exist_ok=True)
driver = TMP / "driver_fold_back.py"
driver.write_text(text)


def play(name, how, expected):
    t0 = time.time()
    (TMP / name).mkdir(exist_ok=True)
    p = subprocess.run([sys.executable, "-B", str(driver), str(REPO), str(TMP / name / "run"), how],
                       capture_output=True, text=True, timeout=900)
    (TMP / f"{name}.{how}.log").write_text(p.stdout + p.stderr)
    print(f"{name:8s} {how:9s} exit {p.returncode} ({'as expected' if p.returncode == expected else 'NOT ' + str(expected)}) {time.time() - t0:.1f} s", flush=True)
    assert p.returncode == expected, (p.stdout + p.stderr)[-3000:]
    return p.stdout + p.stderr


said = {"ab_whole": play("ab_whole", "through", 0)}  # the 2 names are of 1 length now: see below
said["ab_cutxx"] = play("ab_cutxx", "throughC", 137) + play("ab_cutxx", "on", 0)


def record(name, file):
    return json.loads((TMP / name / "run" / file).read_text().replace(str(TMP / name), "<RUN>"))


total = 0
for file in ("played_report.json", "runner_state.json", "completion_signal.json"):
    x, y = record("ab_whole", file), record("ab_cutxx", file)
    for r in (x, y):
        r.pop("merkle_chain", None)
    d = ns["_differs"](x, y)
    total += len(d)
    print(f"{file:24s} {len(d)} difference(s)")
    for s in d[:12]:
        print("     ", s[:240])
for name in ("ab_whole", "ab_cutxx"):
    r = json.loads((TMP / name / "run" / "played_report.json").read_text())
    keys = sorted(k for k in r if "apply" in k.lower() or "fold" in k.lower())
    print(name, "| sealed:", bool(r["merkle_chain"].get("merkle_root")), r["merkle_chain"].get("error"),
          "|", {k: (r[k] if len(json.dumps(r[k], default=str)) < 300 else "...") for k in keys})
    lines = [l for l in said[name].splitlines() if "apply-back" in l or "apply-fixes-back" in l]
    print("   the log:", *lines[:8], sep="\n      ")
    work = sorted(str(p.relative_to(TMP / name)) for p in (TMP / name).rglob("_types.py")
                  if "CDSFL_review_targets" in str(p) or "/working/" in str(p))
    for w in work:
        print("   working copy", w, "holds the fix:", "import time  # F1" in (TMP / name / w).read_text())
print("FALSIFIED: a run cut off in its close and carried on differs from the run never cut, with fixes folded back"
      if total else
      "NOT FALSIFIED: with fixes folded back, the run cut off in its close and carried on is the same run")
