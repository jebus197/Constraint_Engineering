# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: fe8a98f05ec7e103cba8c83ed306e34a67a67df73776eb7cb0e2df1054d2bc5a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Does the added test class discriminate? Run its cases against the verifier AS
DISPATCHED (a copy saved before the repair, passed as argv[1]) and as repaired.
Prints FALSIFIED if any non-compiling case is refused by the OLD verifier too
(then the test would not have caught the fault), or if the repaired one closes it.
    python3 -B <this file> /tmp/cc2_bugzilla_loop.orig.py
"""
import importlib.util, sys, tempfile
from pathlib import Path
REPO = Path.cwd()
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import bugzilla_loop as repaired  # noqa: E402
spec = importlib.util.spec_from_file_location("bugzilla_loop_as_dispatched", sys.argv[1])
old = importlib.util.module_from_spec(spec); sys.modules[spec.name] = old; spec.loader.exec_module(old)
spec = importlib.util.spec_from_file_location("t", REPO / "bench/tests/test_bugzilla_loop.py")
t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
K = t.TestAFixThatCannotBeCompiledIsNeverVerified
news = [m.args[1] for m in K.test_a_fix_that_cannot_be_compiled_is_refused.pytestmark
        if m.name == "parametrize"][0]
bad = []
for which, mod in (("as dispatched", old), ("repaired", repaired)):
    t.bugzilla_loop = mod
    for new, said in news:
        a = K()._close(Path(tempfile.mkdtemp()), new)
        print(f"{which:14s} closed={a.closed!s:5s} {said}")
        if (which == "as dispatched") != a.closed:
            bad.append((which, said))
print(f"FALSIFIED: {bad}" if bad else "NOT FALSIFIED: the old verifier closes all 3, the repaired one refuses all 3")
