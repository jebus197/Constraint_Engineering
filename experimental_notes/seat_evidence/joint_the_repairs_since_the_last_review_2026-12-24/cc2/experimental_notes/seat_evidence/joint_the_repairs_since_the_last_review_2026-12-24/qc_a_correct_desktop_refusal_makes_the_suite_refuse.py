# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4ea293ec2194c371f280446c07a0b9b85a35f0eb72688aae6b860cc0e337f6b2
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""C: does scripts/ready_for_a_run_2026-12-23.py call a run NOT READY because the Desktop
mirror program did what it is meant to do in a checkout that is not his?

sync_desktop_mirrors.main() prints 'REFUSED to refresh the Desktop mirrors: ...' and
returns 0 in such a checkout, on purpose ('LOUD, AND EXIT 0 ... Failing the commit would
turn a correct refusal into a broken clone'). ready_for_a_run.rebuild() counts any line
that starts with REFUSED as a refusal. Runs the REAL rebuild() on 1 row whose program is
the REAL main() (see qc_helpers/). Prints FALSIFIED when rebuild() reports it.
"""
import importlib.util, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
spec = importlib.util.spec_from_file_location("ready", REPO / "scripts/ready_for_a_run_2026-12-23.py")
ready = importlib.util.module_from_spec(spec); spec.loader.exec_module(ready)
wrong = ready.rebuild(rows=(("the copies on his Desktop", (str(HERE / "qc_helpers/desktop_mirrors_from_a_second_checkout.py"),)),))
print("rebuild() returned:", wrong)
if wrong:
    print("FALSIFIED: a refusal its own program ends with 0 makes the run NOT READY, so in any clone or "
          "second checkout the full suite (chunked_suite) and a board started by hand refuse to start")
else:
    print("NOT FALSIFIED")
