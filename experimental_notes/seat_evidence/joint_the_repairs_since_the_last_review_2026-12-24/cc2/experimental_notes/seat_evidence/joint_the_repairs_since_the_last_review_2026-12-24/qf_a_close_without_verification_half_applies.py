# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 177af8309374c43555b83c115536c007ee43d763cccf7a991b2052cebb26f20e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""F: can scripts/close_an_entry_2026-11-02.py leave an entry half closed, the state its
docstring says it must not be able to produce ('IT REFUSES RATHER THAN HALF-APPLYING')?

`--verification` defaults to "", and bench/ticket_store.py:TicketStore.close raises ValueError
on an empty verification. close_entry() writes the DONE marker (step 1) BEFORE it closes the
tickets (step 2). Run in a TINY PROJECT OF ITS OWN: the 2 real programs copied verbatim into
a temporary tree with a stand-in task list, register and authored detail; his files are
never touched. Prints FALSIFIED when the marker says DONE and the ticket is still open.
Pass `repaired` to run the repaired closer from the repository instead of the dispatched one.
"""
import importlib.util, json, shutil, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
closer = REPO / "scripts/close_an_entry_2026-11-02.py"
if len(sys.argv) > 1 and sys.argv[1] == "dispatched":
    closer = Path("/tmp/cc2_close_an_entry.orig.py")
T = Path(tempfile.mkdtemp(prefix="cc2_f_"))
(T / "scripts").mkdir(); (T / "bench").mkdir(); (T / "experimental_notes/data").mkdir(parents=True)
shutil.copy(closer, T / "scripts/close_an_entry_2026-11-02.py")
shutil.copy(REPO / "bench/ticket_store.py", T / "bench/ticket_store.py")
LIST = T / "experimental_notes/CDSFL_MASTER_TASK_LIST.md"
LIST.write_text("# list\n\n<!-- task: Z99 | state: OPEN | status: PROPOSED -->\nZ99. HIS ENTRY TEXT.\n")
DETAIL = T / "experimental_notes/data/morning_report_decisions.json"
DETAIL.write_text(json.dumps({"task:Z99": "his authored detail"}, indent=2) + "\n")
sys.path[:0] = [str(T), str(T / "scripts")]
import bench.ticket_store as TS  # the copy, from T
assert Path(TS.__file__).resolve().is_relative_to(T.resolve()), TS.__file__
st = TS.TicketStore(); tk, how = st.propose(TS.KINDS[0], "Z99", "Z99. HIS ENTRY TEXT.", "stand-in", task_ref="Z99")
print("stand-in ticket:", tk.tid, tk.status, how)
spec = importlib.util.spec_from_file_location("closer", T / "scripts/close_an_entry_2026-11-02.py")
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
assert Path(C.LIST).resolve() == LIST.resolve()
try:
    rec = C.close_entry("Z99", evidence="bench/tests/test_x.py", resolution="done", verification="", dry_run=False)
    print("close_entry returned:", json.dumps(rec, default=str)[:300])
except Exception as e:  # noqa: BLE001
    print("close_entry raised:", type(e).__name__, str(e)[:90])
marker_done = "state: DONE" in LIST.read_text()
ticket = TS.TicketStore().get(tk.tid)
print("marker DONE:", marker_done, "| ticket:", ticket.status, "| detail moved:", "task:Z99" not in json.loads(DETAIL.read_text()))
shutil.rmtree(T)
if marker_done and ticket.status != "CLOSED":
    print("FALSIFIED: the entry is DONE on the task list while its ticket is still open")
else:
    print("NOT FALSIFIED: nothing was half applied")
