# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f458a3048e63af01e1f062356abd620a5aacff99ca374686240a3f2833e7c6c4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A: does one of my 3 changed patterns cost time on a reply built against it?  Processor time for each reply,
read by the reader as dispatched and by this copy's.  Nothing is written into the project."""
import time

import reader

NOW, ORIG = reader.load("now", reader.REPO / "bench/runner_core.py"), reader.load("orig", "/tmp/fable_last_orig/runner_core.py")
REPLIES = {
    "a name behind words and 20,000 marks on its line": "x FINDING_ID: F001 " + "| " * 5000 + "SEVERITY: 0.7 " + "(" * 10000 + "\nFIND: a\n",
    "400 names behind words, each with fields and brackets": "".join(
        f"see FINDING_ID: F{n:03d} | SEVERITY: 0.7 (a (b) | FLAW_CLASS: 5 ( | " + "-" * 300 + "\n" for n in range(400)),
    "damaged JSON, 1 line of 200,000 marks and backslashes": '[{"finding_id": "F001", "severity": 0.8, "find": "' + '\\"x, ' * 40000 + '", "verified": TRUE}]',
    "damaged JSON, 30,000 keys on 1 line": '[{"finding_id": "F001", "severity": 0.8, "verified": TRUE, ' + ", ".join(f'"k": "{n}"' for n in range(30000)) + "}]",
    "damaged JSON, 20,000 open quotation marks": '[{"finding_id": "F001", "severity": 0.8, "verified": TRUE, "find": "' + 'a "b, ' * 20000 + '\n}]',
}
for title, reply in REPLIES.items():
    took = []
    for module in (ORIG, NOW):
        began = time.process_time()
        found, _ = reader.quiet(module, "S", reply)
        took.append(time.process_time() - began)
    print(f"{len(reply):7d} characters, {title}: as dispatched {took[0]:.2f} s, now {took[1]:.2f} s, {len(found)} finding(s)")
