# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 47237aee6177d4b5378334844eb50a9e12c3a48c77bac1761296060be3190d28
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""How often each text stands in the installed Claude program's binary (case-insensitive count).
usage: python3 -B qa_count_in_the_claude_program.py      (reads the binary only; never runs it)"""
import mmap, os, re, subprocess
BIN = os.path.realpath("/opt/homebrew/bin/claude")
TEXTS = [
    # the 6 markers of `_STALL_MARKERS` (bench/experiment_11_orchestrator.py), without the "api error: " prefix
    "Response stalled mid-stream", "Request was aborted", "Connection error", "terminated",
    "fetch failed", "socket hang up",
    # what this version says of a stream that broke
    "Connection lost mid-response", "The response above may be incomplete",
    "Connection closed before the response finished", "The API is temporarily unavailable",
    "Unable to connect to API", "Request timed out. Check your internet connection",
    "No response from API within the first-byte window", "Repeated 529 Overloaded errors",
    "You've hit your session limit", "You've hit your limit", "Credit balance is too low",
    "Prompt is too long", "Not logged in · Please run /login", "Execution error",
    "No response requested.", "(no content)",
]
print(subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip())
with open(BIN, "rb") as f:
    m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    for t in TEXTS:
        n = len(re.findall(re.escape(t.encode("utf-8")), m, flags=re.I))
        n16 = len(re.findall(re.escape(t.encode("utf-16-le")), m, flags=re.I))
        print(f"{n:5d} (+{n16} as UTF-16)  {t!r}")
