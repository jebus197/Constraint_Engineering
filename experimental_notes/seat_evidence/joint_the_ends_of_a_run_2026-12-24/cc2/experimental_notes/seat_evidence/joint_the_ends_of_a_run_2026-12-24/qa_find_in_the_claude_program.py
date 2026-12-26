# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c2ef9afed86d016a94f7c4fe4fbfbd4ccc277b5f4327bfa2d801f832cd08cd87
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# Bounded windows around literal needles in the installed Claude program (2.1.346).
# usage: python3 -B qa_find_in_the_claude_program.py <needle> [before] [after] [max_hits]
# Reads the binary only; sends nothing to any model.
import mmap, sys

B = "/opt/homebrew/lib/node_modules/@anthropic-ai/claude-code/bin/claude.exe"
needle = sys.argv[1].encode()
before = int(sys.argv[2]) if len(sys.argv) > 2 else 200
after = int(sys.argv[3]) if len(sys.argv) > 3 else 200
cap = int(sys.argv[4]) if len(sys.argv) > 4 else 5
with open(B, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
    at, n = 0, 0
    while n < cap:
        i = m.find(needle, at)
        if i < 0:
            break
        w = m[max(0, i - before): i + len(needle) + after]
        print(f"--- hit {n} at offset {i}")
        print(w.decode("utf-8", "replace"))
        n += 1
        at = i + 1
    print(f"=== {n} hit(s) shown for {needle!r}")
