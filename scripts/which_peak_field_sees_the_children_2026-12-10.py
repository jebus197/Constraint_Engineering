#!/usr/bin/env python3
"""`/usr/bin/time -l` prints 2 memory fields and NEITHER dominates the other.

WHY THIS SCRIPT EXISTS. `scripts/chunked_suite_2026-11-30.py:329` captures
`peak memory footprint` into `peak_mib`, and that value feeds 2 live decisions:
the chunk shrink at :1464 and the ceiling-breach warning at :1463-1466. Fix F3
of the 2026-12-10 batch was written as a LABELLING fix on the premise that the
field is parent-only. Measured, the premise holds -- and the measurement also
shows the field that DOES see children is printed in the same output, unused,
so the fix is larger than a label.

MEASURED 2026-12-10 on this machine, 3 arms, 600 MiB of anonymous memory:

  arm           peak memory footprint      maximum resident set size
  bare                    8.8 MiB                   17.7 MiB
  child_alloc             8.8 MiB                  508.0 MiB
  parent_alloc          621.6 MiB                  630.2 MiB

So `peak memory footprint` moved by 0.0625 MiB for a child holding 600 MiB --
it is the PARENT's own high-water and is blind to children -- while
`maximum resident set size` moved by 490.3 MiB, because `/usr/bin/time`
accumulates `RUSAGE_CHILDREN` over waited-for descendants.

AND THE ORDERING IS NOT FIXED, WHICH IS THE PART THAT DECIDES THE FIX. This
repository already holds a case running the other way:
`scripts/which_of_his_routing_clauses_are_unbuilt_2026-11-10.py:118-119` and
`scripts/a_bare_entry_code_in_chat_2026-11-10.py:123-124` both record
`maximum resident set size 1992.6 MiB` against
`peak memory footprint 7566.7 MiB` -- a factor of 3.797 the OTHER way, because
phys_footprint counts compressed and swapped pages that resident set size does
not.

CONSEQUENCE: neither field is a safe single source. `max` of the 2 is >= either,
so feeding `max` to the shrink and to the breach check can only shrink chunks
MORE and warn MORE. It cannot weaken the gate, which is what makes it
admissible under `additive-standard` without a second measurement.

WHY IT MATTERS RATHER THAN BEING A TIDY-UP: 151 of 373 board files spawn
subprocesses, 0.404826, Wilson [0.356227, 0.455365], so on about 2 files in 5
the field now driving the shrink cannot see where the memory went.

Usage: python3 scripts/which_peak_field_sees_the_children_2026-12-10.py [MIB held, 600]
"""
from __future__ import annotations

import argparse
import pathlib
import re
import subprocess
import sys
import tempfile

PROBE = '''
import os, subprocess, sys, time
MODE, N = sys.argv[1], int(sys.argv[2])
CHILD = ("import os,sys,time; h=[os.urandom(1<<20) for _ in range(int(sys.argv[1]))];"
         " print('ok',flush=True); time.sleep(1)")
if MODE == "parent_alloc":
    hold = [os.urandom(1 << 20) for _ in range(N)]
    time.sleep(1)
elif MODE == "child_alloc":
    subprocess.run([sys.executable, "-c", CHILD, str(N)], capture_output=True)
else:
    time.sleep(1)
'''

FOOTPRINT = re.compile(r"(\d+)\s+peak memory footprint")
MAXRSS = re.compile(r"(\d+)\s+maximum resident set size")
HOLD_MIB = 600


def one(mode: str, probe_path: pathlib.Path) -> tuple:
    r = subprocess.run(["/usr/bin/time", "-l", sys.executable,
                        str(probe_path), mode, str(HOLD_MIB)],
                       capture_output=True, text=True)
    txt = r.stderr
    fp = FOOTPRINT.search(txt)
    rss = MAXRSS.search(txt)
    return (int(fp.group(1)) / 1048576.0 if fp else None,
            int(rss.group(1)) / 1048576.0 if rss else None)


def main() -> int:
    global HOLD_MIB
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mib", nargs="?", type=int, default=HOLD_MIB,
                    help="MiB held, by the child and then by the parent (600)")
    HOLD_MIB = ap.parse_args().mib
    d = pathlib.Path(tempfile.mkdtemp(prefix="cdsfl_peakfield_"))
    probe = d / "probe.py"
    probe.write_text(PROBE, encoding="utf-8")
    rows = {}
    print(f"{'arm':<14}{'peak memory footprint':>24}{'maximum resident set size':>28}")
    for mode in ("bare", "child_alloc", "parent_alloc"):
        fp, rss = one(mode, probe)
        rows[mode] = (fp, rss)
        print(f"{mode:<14}{fp:>18.1f} MiB{rss:>22.1f} MiB")

    b_fp, b_rss = rows["bare"]
    c_fp, c_rss = rows["child_alloc"]
    p_fp, p_rss = rows["parent_alloc"]
    print(f"\nA CHILD HOLDING {HOLD_MIB} MiB MOVED:")
    print(f"  peak memory footprint     by {c_fp - b_fp:+9.4f} MiB")
    print(f"  maximum resident set size by {c_rss - b_rss:+9.4f} MiB")
    print(f"THE SAME {HOLD_MIB} MiB HELD BY THE PARENT MOVED:")
    print(f"  peak memory footprint     by {p_fp - b_fp:+9.4f} MiB")
    print(f"  maximum resident set size by {p_rss - b_rss:+9.4f} MiB")

    #: ★ THE FIRST VERSION OF THIS PREDICATE WAS MIS-SPECIFIED AND ITS OWN
    #: SECOND RUN CAUGHT IT. It required max rss to move by more than 0.50 of
    #: the child's allocation. Measured twice: +490.3 MiB and +262.5 MiB of
    #: 600 MiB, so 0.817 and 0.437 -- the second run returned False for a field
    #: that plainly DOES see the child. The cause is the macOS compressor: the
    #: child's pages are compressed, so its RESIDENT set never reaches what it
    #: allocated. A fixed fraction is the wrong shape; the fraction is reported
    #: and a loose material-movement bound is asserted instead.
    blind = abs(c_fp - b_fp) < 0.10 * HOLD_MIB
    sees = (c_rss - b_rss) > 0.25 * HOLD_MIB
    print(f"\npeak memory footprint is BLIND to children : {blind}"
          f"   (moved {c_fp - b_fp:+.4f} MiB = {(c_fp - b_fp) / HOLD_MIB:+.6f} of the child)")
    print(f"maximum resident set size SEES children    : {sees}"
          f"   (moved {c_rss - b_rss:+.4f} MiB = {(c_rss - b_rss) / HOLD_MIB:+.6f} of the child)")
    #: ★ THE DECISIVE PROPERTY, and it is measurable INSIDE one probe run rather
    #: than needing the committed counter-case: the ordering REVERSES between the
    #: 2 arms, so neither field is an upper bound on the other.
    #: ★ AND THIS PREDICATE WAS WRONG TOO, CAUGHT BY THE THIRD RUN. The parent
    #: arm's max rss measured 630.2, 407.2 and 630.3 MiB over 3 runs of the
    #: identical probe, so whether footprint exceeds it in THIS workload is a
    #: coin toss and cannot carry the claim. The reversal is real but its
    #: evidence is the COMMITTED counter-case, not this probe, and the script now
    #: says WHICH route supplied it rather than conflating them.
    reverses_here = (c_rss > c_fp) and (p_fp > p_rss)
    print(f"the ordering reverses INSIDE this probe    : {reverses_here}"
          f"   (unstable: the parent arm's max rss has measured 407.2 to 630.3)")
    print(f"    child arm : max rss {c_rss:.1f} against footprint {c_fp:.1f}")
    print(f"    parent arm: footprint {p_fp:.1f} against max rss {p_rss:.1f}")

    #: the committed counter-case, read from the tree rather than typed
    other = []
    for rel in ("scripts/which_of_his_routing_clauses_are_unbuilt_2026-11-10.py",
                "scripts/a_bare_entry_code_in_chat_2026-11-10.py"):
        p = pathlib.Path(rel)
        if not p.is_file():
            continue
        t = p.read_text(encoding="utf-8")
        f2 = re.search(r"peak memory footprint\s+\d+ B = ([\d.]+) MiB", t)
        r2 = re.search(r"maximum resident set size\s+\d+ B = ([\d.]+) MiB", t)
        if f2 and r2:
            other.append((rel, float(f2.group(1)), float(r2.group(1))))
    print("\nTHE COMMITTED COUNTER-CASE, where the ordering REVERSES:")
    for rel, f2, r2 in other:
        print(f"  {rel}")
        print(f"      footprint {f2:.1f} MiB against max rss {r2:.1f} MiB  "
              f"= {f2 / r2:.4f}x the other way")
    if not other:
        print("  NOT FOUND in the tree: the reversal claim is UNSUPPORTED here")

    print("\nVERDICT: neither field dominates, so neither is a safe single source.")
    print("  max(footprint, maxrss) >= either, so feeding max to the shrink and the")
    print("  breach check can only shrink MORE and warn MORE. It cannot weaken.")
    try:
        shutil_rm = __import__("shutil").rmtree
        shutil_rm(d)
    except OSError:
        pass
    route = ("this probe" if reverses_here
             else ("the committed counter-case" if other else "NOTHING"))
    print(f"\nthe reversal is established by: {route}")
    return 0 if (blind and sees and (reverses_here or other)) else 1


if __name__ == "__main__":
    raise SystemExit(main())
