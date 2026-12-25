# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 85b2586c65729c51ab834bcf0e59964797e8e575ebc61c31ef18aac4036e3391
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Stand-in row for ready_for_a_run.rebuild(): the REAL sync_desktop_mirrors.main(), in the
situation of a fresh clone of the project at a non-scratch path while his Desktop is registered
to his own checkout. The refusal reason comes from the REAL refuse_reason_for(); DESKTOP is a
temporary folder, so nothing of his is read or written even if main() went on.
usage: python3 qc_stand_in_sync_in_a_fresh_clone.py REPO"""
import importlib.util, pathlib, sys, tempfile
repo = pathlib.Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("sdm", repo / "scripts" / "sync_desktop_mirrors.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
tmp = pathlib.Path(tempfile.mkdtemp(prefix="cc2_desk_")); (tmp / "Desktop").mkdir()
m.DESKTOP = tmp / "Desktop"
reason = m.refuse_reason_for(
    desktop=pathlib.Path("/Users/him/Desktop"), passwd_desktop=pathlib.Path("/Users/him/Desktop"),
    passwd_reliable=True, repo=pathlib.Path("/Users/him/code/cdsfl_fresh_clone"),
    under_pytest=False, roots=("/tmp", "/private/tmp", "/var/tmp"), canonical="/Users/him/code/cdsfl")
m.refuse_reason = lambda: reason
sys.argv = ["sync_desktop_mirrors.py"]
sys.exit(m.main())
