"""The made-up replies of ../the_10_repairs_2026-12-26/made_up_replies.py, read by 3 readers: the published one (commit 13831b8f), the one before
28 December 2026 (commit 0798b448) and the present one, 2 at a time.

That program calls the 2 readers that it compares `the published one` and `the present one`; the line above each output says which 2 they are.
The 9 labelled replies that count as read worse write `Finding 1: FINDING_ID — F001`, a long dash behind each label, which no stored answer does. The
readers before filed such a reply as 1 block or not at all; the present one files the finding under the number of its heading, so it counts as an added one.
  made_up_replies_again.py [HOW_MANY_OF_EACH_KIND]     (from the project folder; 4 processes, about 4 minutes; it writes nothing)"""
import pathlib
import runpy
import subprocess
import sys

THERE = pathlib.Path(__file__).resolve().parents[1] / "the_10_repairs_2026-12-26"
sys.path.insert(0, str(THERE))
import what_the_reader_lost as W  # noqa: E402

old = subprocess.run(["git", "-C", str(W.ROOT), "show", "0798b448:bench/runner_core.py"], capture_output=True, text=True, check=True).stdout
READERS = {"the published reader": W.BEFORE, "the reader before 28 December 2026": W.load("before_the_heads", old), "the present reader": W.NOW}
PUBLISHED, OLD, PRESENT = READERS
sys.argv = ["made_up_replies.py", *(sys.argv[1:2] or ["15000"])]
for first, second in ((PUBLISHED, OLD), (PUBLISHED, PRESENT), (OLD, PRESENT)):
    W.BEFORE, W.NOW = READERS[first], READERS[second]
    print(f"\n========== `the published one` is here {first}, `the present one` {second}", flush=True)
    runpy.run_path(str(THERE / "made_up_replies.py"), run_name="__main__")
