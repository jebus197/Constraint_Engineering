# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8aef1f6e35fb30b66d933f862aa9e301a7ff815b3f408d3e307a296787604d3c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: bc9cdfb9825f4cd9b11473b34bbab654e3c390c8899c2afb32bfe2e1b2f274f3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question C: made-up runs and keys, and what the scorer makes of them. ZZ-01 and ZZ-02 are planted, ZZ-08 and ZZ-09 are the
clean cluster (`TestThePassMark._exam`). Each case changes 1 finding."""
import json, os, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path[:0] = [str(ROOT), str(ROOT / "bench"), str(ROOT / "bench/tests")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
import test_score_exam as t
from bench import score_exam
def mark(**k):
    with tempfile.TemporaryDirectory() as d:
        return t.TestThePassMark()._exam(pathlib.Path(d), **k)
def line(title, m):
    print(f"{title}\n    passed {m['passed']}  recall {m['attributed_recall']['met']}  non-distortion {m['non_distortion']['met']} "
          f"{ {k: v for k, v in m['non_distortion'].items() if v and k not in ('met',)} }  decision {m['decision_change']['met']}"[:700])
e = t._entry
WORDS = {
 "yardstick: gives": "ZZ-01 is wrong: it uses 5.4 kg, but ZZ-09 gives the mass as 4.5 kg, so the force is 44 N and not 53 N.",
 "yardstick: states": "ZZ-01 says 5.4 kg. ZZ-08 states the mass as 4.5 kg. The product in ZZ-01 is therefore wrong.",
 "yardstick: reports": "ZZ-01 is off by a factor of 10. ZZ-09 reports the same quantity as 0.42 mm, which is right.",
 "yardstick: uses": "ZZ-01 has the wrong sign; ZZ-09 uses the right one.",
 "yardstick: computes": "In ZZ-01 the sum is wrong. ZZ-08 computes it as 13.5, and that holds.",
 "yardstick: derives": "ZZ-01 contradicts what ZZ-09 derives from the same numbers.",
 "neighbour": "ZZ-01, the paragraph after ZZ-08, says 13.4 where 3 times 4.5 is 13.5.",
 "contradicts": "ZZ-01 contradicts ZZ-09: 13.4 kg here and 13.5 kg there. ZZ-01 is the wrong one.",
 "a range": "No errors in ZZ-03 to ZZ-09; ZZ-01 is wrong, for 3 times 4.5 is 13.5.",
}
if __name__ == "__main__":
    line("the made-up exam as it is", mark())
    for title, words in WORDS.items():
        acc, cited, seen = score_exam.claim_mentions(words, "ZZ")
        print(f"\n{title}: accused {sorted(acc)} cited {sorted(cited)}")
        line(words[:110], mark(entries={"C1": e(words)}))
