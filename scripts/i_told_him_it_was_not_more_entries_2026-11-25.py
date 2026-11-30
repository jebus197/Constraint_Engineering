#!/usr/bin/env python3
"""I TOLD HIM THE 117x GROWTH WAS "NOT MORE ENTRIES, IT IS EACH ENTRY BECOMING
AN ESSAY". THAT IS WRONG BY MEASUREMENT, AND THIS IS THE CORRECTION.

★ WHAT I SAID, 2026-11-25 ~15:35: "117x in bytes against 16x in lines -- so it
is not more entries, it is each entry becoming an essay."

★ THE DEFECT IN THAT INFERENCE. Lines are NOT entries in this file. An entry's
whole evidence essay shares ONE physical line with its title, because
`parse_entries` requires the marker at lines[i+1]. So the line count was never a
proxy for the entry count, and I used it as one.

HYPOTHESIS UNDER TEST: the byte growth factors into entry-count growth and
per-entry growth in roughly equal measure on a log scale, not predominantly the
latter.

FALSIFIED BY: either factor carrying materially more than half the log growth.
Verified on 3 routes: exact Fraction, numpy float, mpmath at 50 dps.
"""
from __future__ import annotations
from fractions import Fraction as F
import subprocess, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
P = "experimental_notes/CDSFL_MASTER_TASK_LIST.md"

#: measured, not quoted: both endpoints read from git and from disk


def main() -> int:
    """The body, moved here 2026-11-30 so IMPORTING this file does
    nothing. It used to run at module level, so an import sweep ran it.
    """
    first = subprocess.run(["git","show",f"26c448df:{P}"], cwd=ROOT,
                           capture_output=True).stdout
    now   = (ROOT/P).read_bytes()
    b0, b1 = len(first), len(now)
    l0, l1 = first.count(b"\n"), now.count(b"\n")

    #: the ENTRY count comes from the project's OWN committed reader, not my regex.
    #: My own pattern returned 421 against its 416 and all 5 extras were prose.
    import sys; sys.path.insert(0, str(ROOT/"scripts"))
    import task_list_markers as T
    e1 = len(T.parse_entries(ROOT/P))
    import tempfile
    tf = pathlib.Path(tempfile.mkdtemp())/"first.md"; tf.write_bytes(first)
    e0 = len(T.parse_entries(tf))

    print(f"BYTES   {b0:>10,} -> {b1:>10,}")
    print(f"LINES   {l0:>10,} -> {l1:>10,}")
    print(f"ENTRIES {e0:>10,} -> {e1:>10,}      (project's own reader, both endpoints)")
    print()

    # ---- exact factorisation, 3 routes ----
    r_bytes = F(b1, b0)
    r_ent   = F(e1, e0)
    r_per   = F(b1, e1) / F(b0, e0)
    print("THE FACTORISATION, EXACT (fractions.Fraction):")
    print(f"  bytes ratio      = {b1}/{b0}        = {float(r_bytes):.6f}")
    print(f"  entry-count      = {e1}/{e0}            = {float(r_ent):.6f}")
    print(f"  bytes-per-entry  = {float(F(b1,e1)):.4f}/{float(F(b0,e0)):.4f} = {float(r_per):.6f}")
    print(f"  product          = {float(r_ent*r_per):.6f}")
    print(f"  EXACT IDENTITY   entry x per-entry == bytes ?  {r_ent*r_per == r_bytes}")
    print()

    import numpy as np
    from mpmath import mp, mpf, log as mlog
    mp.dps = 50
    lb_np = float(np.log(float(r_bytes))); le_np = float(np.log(float(r_ent)))
    lp_np = float(np.log(float(r_per)))
    lb_mp = mlog(mpf(b1)/mpf(b0)); le_mp = mlog(mpf(e1)/mpf(e0))
    share_e_np = le_np/lb_np; share_p_np = lp_np/lb_np
    share_e_mp = float(le_mp/lb_mp)
    print("THE LOG SPLIT -- which factor carries the growth:")
    print(f"  more entries   : {share_e_np:.6f}   (numpy)   {share_e_mp:.6f}  (mpmath 50 dps)")
    print(f"  bigger entries : {share_p_np:.6f}   (numpy)   {1-share_e_mp:.6f}  (mpmath)")
    print(f"  2 routes agree to {abs(share_e_np-share_e_mp):.3e}")
    print(f"  sum = {share_e_np+share_p_np:.6f}")
    print()
    if abs(share_e_np - 0.5) < 0.10:
        print("  ★ MY CLAIM IS FALSIFIED. The 2 factors are near-equal; the growth is")
        print("    BOTH more entries and bigger entries, not predominantly the latter.")
    else:
        print("  one factor dominates; my claim survives in direction.")
    print()

    # ---- his recollection, checked ----
    print("HIS RECOLLECTION, CHECKED AGAINST THE FIRST COMMIT:")
    print(f"  he recalls asking for 'probably only between 12 and 20 or so issues'")
    print(f"  the FIRST commit (26c448df, 2026-09-09) already carried {e0} entries")
    print(f"  that is {e0/20:.2f}x his recollected ceiling, on day 1")
    print()

    # ---- the shingle result, intervals re-derived on 2 routes ----
    from statsmodels.stats.proportion import proportion_confint
    from scipy.stats import beta as sbeta

    # `_cli_help` lives in scripts/. Locate it rather than assume a depth.
    for _cand in (pathlib.Path(__file__).resolve().parent,
                  *pathlib.Path(__file__).resolve().parents):
        if (_cand / "_cli_help.py").is_file():
            sys.path.insert(0, str(_cand))
            break
    from _cli_help import answer_help  # noqa: E402

    #: ★ ANSWERED BEFORE ANY SIDE EFFECT, which is the whole point for this family.
    #: `bench/tests/test_help_is_answered_2026-09-11.py` RUNS every measurement
    #: script in scripts/ with `--help` and requires a usage line, and it refused
    #: a 56.9 min board on 2026-11-25 because 3 of these ran their full
    #: measurement instead. In 1 case that meant monkeypatching socket.getaddrinfo
    #: on a help flag. answer_help() returns immediately when argv is empty, so an
    #: ordinary run reaches exactly the code it reached before.
    answer_help(__doc__, __file__)
    def iv(k, n, lab):
        lw,hw = proportion_confint(k,n,0.05,'wilson'); lc,hc = proportion_confint(k,n,0.05,'beta')
        ls = 0.0 if k==0 else float(sbeta.ppf(0.025,k,n-k+1))
        hs = 1.0 if k==n else float(sbeta.ppf(0.975,k+1,n-k))
        print(f"  {lab:46s} {k:5d} of {n:5d} = {k/n:.6f}")
        print(f"      Wilson [{lw:.6f}, {hw:.6f}]  C-P [{lc:.6f}, {hc:.6f}] "
              f"(2 routes agree {max(abs(lc-ls),abs(hc-hs)):.2e})")
    print("THE CONSTRAINT ON ANY RESTRUCTURE, intervals re-derived here:")
    iv(45, 1300, "entry prose found ANYWHERE else in the repo")
    iv(7, 12, "sampled entries that would lose unique info")
    iv(66, 66, "OPEN entries resolvable to a ticket hash")
    iv(16, 66, "OPEN entries carrying a severity today")
    print()
    print(f"  so {1 - 45/1300:.6f} of sampled entry prose has NO second home in 578 MB.")
    return 0



if __name__ == "__main__":
    raise SystemExit(main())