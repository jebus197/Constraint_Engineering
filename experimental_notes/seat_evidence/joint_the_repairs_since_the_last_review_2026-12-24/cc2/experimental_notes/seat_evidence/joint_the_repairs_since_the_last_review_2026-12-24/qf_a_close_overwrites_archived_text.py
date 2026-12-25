# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 89bf2ec2cd3289f167a4215a98c2ab738c53769a0a296d1d693597e95f158d70
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""F: does closing an entry overwrite text already in the archive part of
experimental_notes/data/morning_report_decisions.json? close_entry() moves the live detail with
`d.setdefault("_archived_authored_detail", {})[k] = d.pop(k)`, and 3 live keys of his real file
(task:B94, task:B160, task:B219) already have DIFFERENT text archived under the same key.
Run in a TINY PROJECT OF ITS OWN on a COPY of his real file; his files are never written.
Prints FALSIFIED when the archived text of task:B94 is gone after the close.
Pass `dispatched` to run the closer as dispatched (/tmp/cc2_close_an_entry.orig.py).
"""
import importlib.util, json, shutil, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
closer = Path("/tmp/cc2_close_an_entry.orig.py") if sys.argv[1:] == ["dispatched"] else REPO / "scripts/close_an_entry_2026-11-02.py"
T = Path(tempfile.mkdtemp(prefix="cc2_f2_"))
(T / "scripts").mkdir(); (T / "bench").mkdir(); (T / "experimental_notes/data").mkdir(parents=True)
shutil.copy(closer, T / "scripts/close_an_entry_2026-11-02.py"); shutil.copy(REPO / "bench/ticket_store.py", T / "bench/ticket_store.py")
DETAIL = T / "experimental_notes/data/morning_report_decisions.json"
shutil.copy(REPO / "experimental_notes/data/morning_report_decisions.json", DETAIL)
old_archived = json.loads(DETAIL.read_text())["_archived_authored_detail"]["task:B94"]
LIST = T / "experimental_notes/CDSFL_MASTER_TASK_LIST.md"
LIST.write_text("<!-- task: B94 | state: OPEN | status: TESTED -->\nB94. STAND-IN.\n")
sys.path[:0] = [str(T), str(T / "scripts")]
import bench.ticket_store as TS
assert Path(TS.__file__).resolve().is_relative_to(T.resolve())
spec = importlib.util.spec_from_file_location("closer", T / "scripts/close_an_entry_2026-11-02.py")
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
assert Path(C.DETAIL).resolve() == DETAIL.resolve()
rec = C.close_entry("B94", evidence="bench/tests/test_x.py", resolution="done", verification="bench/tests/test_x.py", dry_run=False)
print("refused:", rec["refused"])
after = json.loads(DETAIL.read_text())
kept = old_archived in (after["_archived_authored_detail"].get("task:B94"),) or any(v == old_archived for v in after["_archived_authored_detail"].values())
print("the text archived before the close is still in the archive:", kept)
shutil.rmtree(T)
print("FALSIFIED: the close overwrote text already in the archive" if not kept else "NOT FALSIFIED: nothing archived was lost")
