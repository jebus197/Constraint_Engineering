# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d6a00ac3a5efc125490226292a9f16ac45658859dc1367d9f1df37e0a35ff7d4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D: what `notice_of_a_filter` takes for the Claude program's own notice. Nothing is started."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_scratch_shadow")
sys.path.insert(0, str(ROOT / "bench"))
import experiment_11_orchestrator as O
O.CLAUDE_CLI = "/bin/echo"
REVIEW = ("FINDING_ID: F001\nSEVERITY: 0.7\nDESCRIPTION: TP-04 gives 58 kg where 12 modules of 4.5 kg weigh 54 kg.\n\n"
          "FINDING_ID: F002\nSEVERITY: 0.4\nDESCRIPTION: TP-09 states 10 V where its own formula gives 12 V.\n")
NOTICE = "API Error: Claude Code is unable to respond to this request, which appears to violate our Usage Policy (https://www.anthropic.com/legal/aup)."
cases = [
 ("review, exit 0, quotes the words of a filter in its text", 0, REVIEW + "\nThe text says the input was flagged by the sensor; that is no fault.\n", "", False),
 ("notice alone, exit 0", 0, NOTICE, "", True),
 ("part of a review, then the notice, exit 0", 0, REVIEW + "\n" + NOTICE, "", True),
 ("part of a review, then the notice, exit 1", 1, REVIEW + "\n" + NOTICE, "", True),
 ("whole review, exit 1, filter words only in what the program wrote to stderr", 1, REVIEW, "error_type: refusal", True),
 ("whole review, exit 1, stderr of another kind", 1, REVIEW, "Error: socket hang up", False),
 ("part of a review, then a notice of 2 paragraphs, exit 0", 0, REVIEW + "\n" + NOTICE.replace("request, ", "request,\n\n"), "", True),
 ("review whose own line begins 'API Error' and is followed by more review, exit 0", 0, "API Error handling in TP-02 is described wrongly.\n\n" + REVIEW, "", False),
]
bad = []
for name, code, said, err, want in cases:
    got = bool(O.notice_of_a_filter(code, said, err))
    print(f"{'ok ' if got == want else 'NOT'} | notice={got!s:5} wanted={want!s:5} | {name}")
    if got != want:
        bad.append(name)
print("differs from what I expected:", bad or "nothing")
