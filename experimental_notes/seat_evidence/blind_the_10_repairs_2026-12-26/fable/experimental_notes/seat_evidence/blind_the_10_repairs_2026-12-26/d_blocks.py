# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 09995774a0dff6849471e5e2984b31f31708e936b760878edd71d5a84931464b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""D: what `repair_of` stores for realistic multi-block replies, and what the steps that
apply a repair read of it. Run: CDSFL_SHADOW_LOG_DIR=/tmp/fable_shadow python3 <this file>"""
import os, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_shadow")
from runner_core import repair_of
import bench.reference_runner_v3 as R
from bench.dm._sk_format import check_sk_format_admissible

def show(name, text):
    stored, where, written, kept = repair_of(text)
    blocks = R.parse_search_replace_blocks(stored)
    print(f"{name}: written={written} kept={kept} file={where!r} "
          f"admissible={check_sk_format_admissible(stored)[0]} "
          f"blocks_the_applier_reads={len(blocks)}")
    return stored, written, kept, blocks

# 1. the file is named on the 1st block only (the aider habit: name it once)
a = """PROPOSED_FIX:
<<<< SEARCH bench/dm/_memory.py
    x = 1
==== REPLACE
    x = 2
>>>>
<<<< SEARCH
    y = 1
==== REPLACE
    y = 2
>>>>
"""
s, w, k, b = show("named once, then bare SEARCH", a)
print(s); print()
# 2. alternative that does not begin with the word ALTERNATIVE
c = """PROPOSED_FIX:
<<<< SEARCH bench/dm/_memory.py
    x = 1
==== REPLACE
    x = 2
>>>>
Or, if the signature must stay as it is, change the caller instead:
<<<< SEARCH bench/dm/_memory.py
    y = 1
==== REPLACE
    y = 2
>>>>
"""
show("an alternative introduced by 'Or, ...'", c)
# 3. the 2nd place of the same repair, introduced by a sentence that begins with a listed word
d = c.replace("Or, if the signature must stay as it is, change the caller instead:",
              "Extend the same guard to the second call site:")
show("2nd place introduced by 'Extend the same guard ...'", d)
e = c.replace("Or, if the signature must stay as it is, change the caller instead:",
              "### 2. the caller")
show("2nd place under a markdown heading", e)
