# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d90a4463cce2f0fff3abb4c6327a48fcca7e2970b685a2c7742fb05d2bab320b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Search the installed Claude program's own embedded text for a pattern, with context.
usage: python3 -B qa_grep_the_claude_program.py <regex> [context_before] [context_after] [max_hits]
Reads the binary only; never runs it."""
import mmap, os, re, sys
BIN = os.path.realpath("/opt/homebrew/bin/claude")
pat = re.compile(sys.argv[1].encode("utf-8"))
before = int(sys.argv[2]) if len(sys.argv) > 2 else 200
after = int(sys.argv[3]) if len(sys.argv) > 3 else 300
limit = int(sys.argv[4]) if len(sys.argv) > 4 else 12
seen = set()
with open(BIN, "rb") as f:
    m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    n = 0
    for hit in pat.finditer(m):
        s, e = max(0, hit.start() - before), min(len(m), hit.end() + after)
        text = m[s:e].decode("utf-8", "replace")
        key = text[before - 40: before + 80]
        if key in seen:
            continue
        seen.add(key)
        n += 1
        print(f"--- hit {n} at {hit.start()} ---")
        print(text.replace("\n", "\\n"))
        if n >= limit:
            break
    print(f"=== {n} distinct hit(s) shown")
