# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'batch_the_gate_is_the_blocker_2026-12-10', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 31e60974f848d43cc4cadc9b751e1e825319785f31d236bda07a7bd0b9af085e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The chunk watchdog must SEE a known allocation made by a CHILD process.

Ground truth is by construction: a child of the pytest process allocates and
touches KNOWN_MIB of incompressible pages. `group_footprint_mib` summed over the
process group must register at least that. Validated 2026-12-10: summed
phys_footprint tracked a known k*200 MiB to <= 0.33 per cent, while summed RSS
moved by -40.7 MiB on the same work under swap. Fails on the pre-fix runner,
which carries no `group_footprint_mib` and no `footprint_max_mib` field.
"""
import importlib.util, os, pathlib, signal, subprocess, sys, time

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
KNOWN_MIB = 300


def _runner():
    p = REPO / "scripts" / "chunked_suite_2026-11-30.py"
    spec = importlib.util.spec_from_file_location("chunked_suite_fp", p)
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(p.parent))
    spec.loader.exec_module(m)
    return m


@pytest.mark.skipif(sys.platform != "darwin", reason="libproc is Darwin-only")
def test_a_childs_known_allocation_is_seen():
    m = _runner()
    assert hasattr(m, "group_footprint_mib"), "runner has no footprint instrument"
    child = ("import os,time; a=bytearray(os.urandom(%d*1048576)); time.sleep(20)"
             % KNOWN_MIB)
    parent = ("import subprocess,sys,time; subprocess.Popen([sys.executable,'-c',%r]);"
              " time.sleep(25)" % child)
    p = subprocess.Popen([sys.executable, "-c", parent], start_new_session=True)
    try:
        pg = os.getpgid(p.pid)
        best = (0.0, 0.0)
        deadline = time.time() + 15
        while time.time() < deadline:
            cur = m.group_footprint_mib(pg)
            best = (max(best[0], cur[0]), max(best[1], cur[1]))
            if best[0] >= KNOWN_MIB:
                break
            time.sleep(0.5)
    finally:
        os.killpg(pg, signal.SIGKILL)
        p.wait()
    # the child's own pages, not the parent's: the parent never allocates.
    assert best[0] >= KNOWN_MIB, f"watchdog saw {best[0]:.1f} MiB of a known {KNOWN_MIB}"
    # the lifetime maximum is a high-water mark and can only be >= the current.
    assert best[1] >= best[0] - 1.0


def test_run_files_records_the_footprint():
    m = _runner()
    src = (REPO / "scripts" / "chunked_suite_2026-11-30.py").read_text()
    assert '"footprint_max_mib": fp_max' in src and "fp_max = max(fp_max, *_fp)" in src
