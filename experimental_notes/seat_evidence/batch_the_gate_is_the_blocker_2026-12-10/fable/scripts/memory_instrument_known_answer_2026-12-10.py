# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_the_gate_is_the_blocker_2026-12-10', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: fc53bd9dc129bc2678685d5fbd05ebf3c8fb68603027dfd87f06b35c8242f8d8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Known-answer validation of 2 live group-memory instruments on macOS.

GROUND TRUTH IS CONSTRUCTED, NOT READ FROM A THIRD INSTRUMENT: each child is
told how many MiB to hold, so the per-child increment is known in advance.

  anon   : child holds N MiB of os.urandom bytes (private, incompressible).
           TRUE per-child demand = N + one bare interpreter.
  shared : every child mmaps THE SAME N MiB file read-only and touches every
           page. TRUE demand = N ONCE for the whole group (page cache), so the
           true per-child slope is ~ one bare interpreter, NOT N.
  imports: child imports numpy, scipy, sympy and holds nothing. No known
           answer is asserted; it only shows whether the per-child cost that
           summed `ps rss` reports is also private footprint.

Instruments: summed `ps rss` over the process group (the runner's `watched`)
and summed `ri_phys_footprint` over the group (proc_pid_rusage, RUSAGE_INFO_V4).
Usage: python3 this.py [N_MiB=120]   Prints a table and PASS/FALSIFIED lines.
"""
import ctypes, os, signal, subprocess, sys, tempfile, time

_lib = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)


def _rusage(pid: int):
    buf = (ctypes.c_uint64 * 64)()
    if _lib.proc_pid_rusage(int(pid), 4, ctypes.byref(buf)) != 0:
        return None
    return buf


def group_pids(pgid: int):
    """Every pid in the process group, from proc_listpgrppids (no `ps` fork)."""
    arr = (ctypes.c_int * 4096)()
    n = _lib.proc_listpgrppids(int(pgid), ctypes.byref(arr), ctypes.sizeof(arr))
    return [arr[i] for i in range(max(0, n)) if arr[i] > 0]


def group(pgid: int):
    """(summed ri_resident_size, summed ri_phys_footprint) in MiB.
    ri_resident_size is the figure `ps -o rss` prints; `ps` itself is setuid
    and is refused inside this panel sandbox, so it is read directly."""
    rss, fp = 0.0, 0.0
    for pid in group_pids(pgid):
        b = _rusage(pid)
        if b is not None:
            rss += b[2 + 6] / 1048576.0   # 16-byte uuid, then 7th uint64
            fp += b[2 + 7] / 1048576.0    # 8th uint64 = ri_phys_footprint
    return rss, fp


CHILD = r'''
import sys, os, time, mmap
mode, n, path = sys.argv[1], int(sys.argv[2]), sys.argv[3]
if mode == "anon":
    hold = [os.urandom(1 << 20) for _ in range(n)]
elif mode == "shared":
    f = open(path, "rb"); m = mmap.mmap(f.fileno(), 0, prot=mmap.PROT_READ)
    s = 0
    for i in range(0, len(m), 4096): s += m[i]
elif mode == "imports":
    import numpy, scipy, sympy
print("ready", flush=True)
time.sleep(600)
'''


def measure(mode: str, k: int, n: int, path: str):
    # one shell-less leader so all k children share 1 pgid, as pytest's do
    leader = subprocess.Popen(
        [sys.executable, "-c",
         "import subprocess,sys,time\n"
         "ps=[subprocess.Popen([sys.executable,'-c',sys.argv[1],*sys.argv[2:5]],"
         "stdout=subprocess.PIPE) for _ in range(int(sys.argv[5]))]\n"
         "[p.stdout.readline() for p in ps]\nprint('all',flush=True)\ntime.sleep(600)",
         CHILD, mode, str(n), path, str(k)],
        stdout=subprocess.PIPE, start_new_session=True)
    leader.stdout.readline()
    time.sleep(1.0)
    pgid = os.getpgid(leader.pid)
    rss, fp = group(pgid)
    os.killpg(pgid, signal.SIGKILL)
    leader.wait()
    return rss, fp


def slope(xs, ys):
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)


def main() -> int:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    d = tempfile.mkdtemp(prefix="memprobe_")
    path = os.path.join(d, "shared.bin")
    with open(path, "wb") as fh:
        for _ in range(n):
            fh.write(os.urandom(1 << 20))
    ks = [1, 2, 3]
    res = {}
    for mode in ("bare", "anon", "shared", "imports"):
        rows = [measure("anon" if mode == "bare" else mode, k, 0 if mode == "bare" else n, path) for k in ks]
        res[mode] = (slope(ks, [r[0] for r in rows]), slope(ks, [r[1] for r in rows]))
        for k, r in zip(ks, rows):
            print(f"{mode:8s} k={k}  sum_rss={r[0]:8.1f}  sum_footprint={r[1]:8.1f}")
        print(f"{mode:8s} per-child slope: rss={res[mode][0]:7.1f}  footprint={res[mode][1]:7.1f}")
    os.remove(path); os.rmdir(d)
    bare_r, bare_f = res["bare"]
    truth_anon = n          # above a bare interpreter
    truth_shared = 0.0      # above a bare interpreter, per child
    print(f"\nKNOWN ANSWER per child above a bare interpreter: anon={truth_anon}, shared={truth_shared}")
    bad = False
    for name, idx in (("sum ps rss", 0), ("sum ri_phys_footprint", 1)):
        ea = res["anon"][idx] - res["bare"][idx] - truth_anon
        es = res["shared"][idx] - res["bare"][idx] - truth_shared
        print(f"{name:22s} error anon={ea:+7.1f} MiB  error shared={es:+7.1f} MiB")
        if name == "sum ri_phys_footprint" and (abs(ea) > 0.1 * n or abs(es) > 0.1 * n):
            bad = True
    if bad:
        print("FALSIFIED: summed ri_phys_footprint misses a constructed answer by more than 10%")
        return 1
    print("PASS: summed ri_phys_footprint within 10% of both constructed answers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
