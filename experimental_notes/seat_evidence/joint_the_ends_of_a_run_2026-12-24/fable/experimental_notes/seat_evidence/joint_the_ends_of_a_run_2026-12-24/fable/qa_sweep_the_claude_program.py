# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b427353bb6085ad4a15ff772208ada3125a1799788ef304fbfd3b82ea49caab5
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The Claude program's own texts that can stand where an answer would: a sweep of its string table.
usage: python3 -B qa_sweep_the_claude_program.py      (reads the binary only; never runs it)"""
import mmap, os, re
BIN = os.path.realpath("/opt/homebrew/bin/claude")
PATTERNS = [
    r"API Error", r"limit reached", r"Prompt is too long", r"Credit balance", r"Please run /login",
    r"No response requested", r"\(no content\)", r"unable to respond to this request",
    r"output token maximum", r"Repeated 529", r"Request timed out", r"Not logged in",
    r"issue with the selected model", r"does not support this model", r"Request interrupted",
    r"Execution error", r"You've hit your (?:session|weekly|limit|usage|Opus|Sonnet)",
    r"Overloaded", r"exceeded USD budget|Exceeded USD budget", r"organization has been disabled",
    r"Your account does not have access", r"OAuth token (?:revoked|has expired)", r"Extra usage is required",
    r"Unable to connect to API", r"Usage Policy", r"\[[A-Z_]{3,}\]",
]
with open(BIN, "rb") as f:
    m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    for p in PATTERNS:
        seen, out = set(), []
        for hit in re.finditer(p.encode(), m):
            s, e = max(0, hit.start() - 70), min(len(m), hit.end() + 150)
            t = "".join(ch if ch.isprintable() else "·" for ch in m[s:e].decode("utf-8", "replace"))
            key = t[40:130]
            if key in seen:
                continue
            seen.add(key)
            out.append(t)
            if len(out) >= 7:
                break
        print(f"=== {p}: {len(out)} distinct context(s) shown")
        for t in out:
            print("   ", t)
