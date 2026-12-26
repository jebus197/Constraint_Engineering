# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d06d5b0cd43089d07be55dc5dbce0fa0c126ef89300dba5d134cd5efa6c770ce
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Apply 2 small changes (the Edit tool is refused here):
1. the triage script says WHY it cannot measure in a copy without the commit, in 1 line,
   and still ends with an error;
2. the analysis names the 5th test file's condition, in the room left on its own line.
usage: python3 -B apply_the_reason_and_the_5th.py <tree>"""
import pathlib, sys
tree = pathlib.Path(sys.argv[1])
f = tree / "scripts/my_triage_covered_a_third_of_the_failing_files_2026-11-30.py"
s = f.read_text(encoding="utf-8")
old = '''    rec = json.loads(subprocess.run(["git", "show", RECORD], cwd=REPO, check=True,
                                    capture_output=True, text=True).stdout)
'''
new = '''    try:
        rec = json.loads(subprocess.run(["git", "show", RECORD], cwd=REPO, check=True,
                                        capture_output=True, text=True).stdout)
    except (subprocess.CalledProcessError, FileNotFoundError) as err:
        #: NOT "nothing to compare", and never exit 0: a copy without the commit
        #: cannot work the published share out again, and it has to say so.
        raise SystemExit(f"CANNOT MEASURE HERE: `git show {RECORD}` failed ({type(err).__name__}: "
                         f"{(getattr(err, 'stderr', '') or str(err)).strip()[:120]}). This copy does not "
                         f"hold the project's history, so the record of 23 November 2026 cannot be read "
                         f"and no figure is printed.") from None
'''
assert s.count(old) == 1, s.count(old)
f.write_text(s.replace(old, new), encoding="utf-8")
n = tree / "experimental_notes/The_Orchestrator_Run_Analysis_2026-12-26.md"
t = n.read_text(encoding="utf-8")
old_n = "   `pf:697ee0104e0d`, tests that expect an earlier day).\n"
new_n = "   `pf:697ee0104e0d`, tests that expect an earlier day). A 5th turns red when B237 and B244 are closed (same ticket).\n"
assert t.count(old_n) == 1, t.count(old_n)
t = t.replace(old_n, new_n)
n.write_text(t, encoding="utf-8")
lines = t.splitlines()
print("note: lines", len(lines), "| longest", max(map(len, lines)), "| the changed line", len(new_n) - 1)

# ADDED AFTER THE FIRST RUN: the message now says "does not hold that commit of the project's
# history", which is exact for all 3 causes (no history, a shallow one, no git). Applied by hand
# in the same sitting; the file in the tree is the one that was tested by triage_script_both_paths.py.
