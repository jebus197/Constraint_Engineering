# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4aa88f4c71e2892fe96ccbf2132a1c5d1a6f52d436a25fe166f7564149236e3f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`. QUESTION D -- the board record, the commit that IS the board run, and a
file that changes while the board runs. REAL `suite_record.py` and `board_budget.py`
(byte copies) in a throwaway git project; no test run is started.

  1. a board record written DURING a commit (changes staged, HEAD old): does it still
     count once the commit has landed?
  2. a NOTE edited while the board runs: does chunk coverage (source_digest) move, and
     does the board record's own digest (harness_digest) move?
  3. a COUNTED file edited after the record is written: is the green record refused?
FALSIFIED is printed iff 1 or 3 gives the unsafe answer.
"""
import importlib.util, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import qa1_enumerate_start_states as Q
root = Q.build()
S = Q.load(root)
_spec = importlib.util.spec_from_file_location("bb_scratch", root / "bench/board_budget.py")
bb = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(bb)
git = lambda *a: Q.git(root, *a)
board = bb.board_files()
(root / "experimental_notes").mkdir(exist_ok=True)
(root / "experimental_notes/plan.md").write_text("plan v1\n")
(root / "bench/runner.py").write_text("X = 1\n")
git("add", "-A"); git("commit", "-qm", "base")

# --- the commit that is the board run: a fix is staged, HEAD is still the old commit
(root / "bench/runner.py").write_text("X = 2\n")
git("add", "-A")
head0, src0, har0 = git("rev-parse", "--short", "HEAD"), S.source_digest(), bb.harness_digest()
bb.record_board(board, passed=10, failed=0, exit_code=0, seconds=1.0)
during = bb.board_record_state()
git("commit", "-qm", "the fix lands")
after = bb.board_record_state()
print(f"1. during the commit (HEAD {head0}): record ok={during[0]}")
print(f"   after it lands   (HEAD {git('rev-parse','--short','HEAD')}): record ok={after[0]}  "
      f"harness digest same={bb.harness_digest() == har0}  source digest same={S.source_digest() == src0}")
bad1 = not (during[0] and after[0])

# --- a note is edited while the board runs
src1, har1 = S.source_digest(), bb.harness_digest()
(root / "experimental_notes/plan.md").write_text("plan v2, written while the board ran\n")
print(f"2. a note edited mid-board: chunk-coverage digest moved={S.source_digest() != src1}  "
      f"board-record digest moved={bb.harness_digest() != har1}")
git("checkout", "-q", "--", "experimental_notes/plan.md")

# --- a counted file changes after the green record
(root / "bench/runner.py").write_text("X = 3\n")
late = bb.board_record_state()
print(f"3. a counted file edited after the green record: record ok={late[0]}  ({str(late[1])[:70]})")
bad3 = bool(late[0])
if bad1 or bad3:
    print("FALSIFIED")
