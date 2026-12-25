# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_class_and_the_sanity_question_2026-12-15', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f46730ab557f27002b2c42eccc0270538be2cb033c0eacc7f8a1f7e77577a8f7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: NEITHER-PARK-IT -- panel round
# `joint_the_class_and_the_sanity_question_2026-12-15`, seat `fable`. Runs 1
# command under a cap and accounts for what it started; changes no gate.
"""Run 1 command under a wall-clock cap and SHOW that nothing it started is still alive.

WHY THIS EXISTS. On 2026-12-14 3 guard files were each run under a 400 s cap and
killed by process group, and "0 orphans" was then read from
`pgrep -f precommit_gate_cost`. That check is wrong in 3 separate ways:

  1. IT MATCHES A NAME, NOT A LINEAGE. It asked about 1 of the 3 guards, and a
     descendant whose command line does not carry that string -- git, sh,
     `python -c` -- is invisible to it whoever started it.
  2. A GROUP KILL REACHES ONLY THE GROUP. `os.killpg` misses any descendant that
     left it: `start_new_session=True`, `os.setsid`, `os.setpgid`. 2 guard files
     and 7 scripts in this tree do exactly that.
  3. NO MATCH AND NO INSTRUMENT PRINT THE SAME THING. Where the process table
     cannot be read, an empty answer reads as "0 orphans".

WHAT THIS DOES INSTEAD. A process is identified by (pid, start time), never by
name, so a recycled pid is not mistaken for a survivor. While the command runs,
every process ever observed as its descendant is ACCUMULATED, by 3 routes:

  pgid   it is in the command's process group      (what the suite runner watches)
  ppid   its parent is a process already recorded   (survives `setsid`)
  token  its environment carries this run's token   (survives re-parenting)

At the end the group is killed, then every recorded identity still alive is
killed, and the verdict is the list of recorded identities that are STILL alive.
The runner must first find ITSELF in the process table; if it cannot, the
verdict is UNKNOWN and the exit code is 3, never "0 orphans".

THE 2 ROUTES ARE COMPOSED ON A MEASUREMENT, NOT ON A HUNCH. `--self-check`
builds 7 real process trees and prints which route sees each leaf. `ppid` alone
misses a daemonised leaf, whose parent exits before any poll; `token` alone
misses a leaf started with a scrubbed environment; together they see both. The
table is printed on every run so the claim can be re-read rather than believed.
`pgid` earns its place the same way: a leaf re-parented INSIDE the group with a
scrubbed environment is seen by it and by neither of the others.

THE LIMIT, STATED. A leaf that is daemonised AND started with a scrubbed
environment is seen by none of the 3 unless a poll lands in the instant before
its parent exits. Darwin has no cgroup and no subreaper, so nothing in user
space closes that. The self-check builds that tree and reports it as ESCAPED.

    python3 scripts/a_capped_run_leaves_nothing_behind_2026-12-15.py --cap 400 -- \\
        python3 -m pytest -q bench/tests/test_operational_scripts.py
    python3 scripts/a_capped_run_leaves_nothing_behind_2026-12-15.py --self-check

Exit: the command's own code; 124 when the time cap fired; 125 when the memory
cap fired; 3 when the process table could not be read; 4 when a recorded
descendant survived the reap.

IT IS NOT A REPLACEMENT FOR THE SUITE RUNNER'S WATCHER. `--cap-mib` is off
unless given, and nothing here bisects or chunks. What it adds is the one thing
`scripts/chunked_suite_2026-11-30.py` cannot do while it watches and kills by
process group: follow a descendant out of the group.
"""
from __future__ import annotations

import argparse
import ctypes
import os
import pathlib
import signal
import subprocess
import sys
import tempfile
import time
import uuid

TOKEN_VAR = "CDSFL_CAPPED_RUN_TOKEN"
ROUTES = ("pgid", "ppid", "token")
_PROC_PIDTBSDINFO = 3
_CTL_KERN, _KERN_PROCARGS2 = 1, 49


class _BSDInfo(ctypes.Structure):
    """`struct proc_bsdinfo` from <sys/proc_info.h>; 136 bytes, asserted below."""
    _fields_ = [(n, ctypes.c_uint32) for n in (
        "flags", "status", "xstatus", "pid", "ppid", "uid", "gid", "ruid",
        "rgid", "svuid", "svgid", "rfu_1")] + [
        ("comm", ctypes.c_char * 16), ("name", ctypes.c_char * 32),
        ("nfiles", ctypes.c_uint32), ("pgid", ctypes.c_uint32),
        ("pjobc", ctypes.c_uint32), ("e_tdev", ctypes.c_uint32),
        ("e_tpgid", ctypes.c_uint32), ("nice", ctypes.c_int32),
        ("start_s", ctypes.c_uint64), ("start_us", ctypes.c_uint64)]


def _libs():
    """(libproc, libc), or (None, None) where either is absent. Cached."""
    if not hasattr(_libs, "v"):
        try:
            assert ctypes.sizeof(_BSDInfo) == 136
            _libs.v = (ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True),
                       ctypes.CDLL("/usr/lib/libSystem.B.dylib", use_errno=True))
        except (OSError, AssertionError):
            _libs.v = (None, None)
    return _libs.v


def table():
    """{pid: (ppid, pgid, start)} for every readable process, or None.

    None means NO INSTRUMENT, which a caller must not read as an empty table.
    `start` is seconds and microseconds folded into 1 integer: with the pid it
    is the identity, because a pid alone is reused.
    """
    lib, _ = _libs()
    if lib is None:
        return None
    n = lib.proc_listallpids(None, 0)
    if n <= 0:
        return None
    buf = (ctypes.c_int * (n + 256))()
    n = lib.proc_listallpids(buf, ctypes.sizeof(buf))
    out, info = {}, _BSDInfo()
    for pid in buf[:max(n, 0)]:
        if pid > 0 and lib.proc_pidinfo(pid, _PROC_PIDTBSDINFO, 0, ctypes.byref(info),
                                        ctypes.sizeof(info)) == ctypes.sizeof(info):
            out[pid] = (info.ppid, info.pgid, info.start_s * 1_000_000 + info.start_us)
    return out or None


def args_block(pid: int):
    """The kernel's argv-and-environment block for `pid`, or None if unreadable."""
    _, libc = _libs()
    if libc is None:
        return None
    mib = (ctypes.c_int * 3)(_CTL_KERN, _KERN_PROCARGS2, pid)
    size = ctypes.c_size_t(1 << 20)
    buf = ctypes.create_string_buffer(size.value)
    if libc.sysctl(mib, 3, buf, ctypes.byref(size), None, 0) != 0:
        return None
    return buf.raw[:size.value]


_RUSAGE_INFO_V4, _FOOTPRINT_WORD = 4, 2 + 7   # as scripts/chunked_suite_2026-11-30.py reads it


def footprint_mib(pids):
    """Summed `ri_phys_footprint` of `pids` in MiB, or None with no instrument."""
    lib, _ = _libs()
    if lib is None:
        return None
    buf, tot, ok = (ctypes.c_uint64 * 64)(), 0, 0
    for pid in pids:
        if lib.proc_pid_rusage(int(pid), _RUSAGE_INFO_V4, ctypes.byref(buf)) == 0:
            tot += buf[_FOOTPRINT_WORD]
            ok += 1
    return tot / 1048576.0 if ok else None


def run_capped(cmd, cap_s: float, poll_s: float = 0.05, env=None, cwd=None,
               stdout=None, stderr=None, grace_s: float = 0.4,
               cap_mib: float | None = None) -> dict:
    """Run `cmd` in its own session under `cap_s`; account for every descendant.

    `cap_mib` is a ceiling on the summed footprint of EVERY RECORDED IDENTITY
    still alive, not of the process group: a descendant that left the group
    takes its memory with it, and a watcher keyed on the group reads it as 0.
    """
    token = uuid.uuid4().hex
    needle = f"{TOKEN_VAR}={token}".encode()
    first = table()
    blind = first is None or os.getpid() not in first
    child_env = dict(os.environ if env is None else env)
    child_env[TOKEN_VAR] = token
    floor = int(time.time() * 1_000_000) - 2_000_000
    p = subprocess.Popen(cmd, env=child_env, cwd=cwd, stdout=stdout, stderr=stderr,
                         start_new_session=True)
    seen: dict = {}            # (pid, start) -> set of routes that observed it
    left_group: set = set()
    no_token: set = set()

    def sweep():
        t = table()
        if t is None:
            return {}
        live = {(pid, st): (ppid, pgid) for pid, (ppid, pgid, st) in t.items()}
        for idn, (_, pgid) in live.items():
            if pgid == p.pid:
                seen.setdefault(idn, set()).add("pgid")
        grew = True
        while grew:
            grew = False
            parents = {pid for (pid, st) in seen if (pid, st) in live} | {p.pid}
            for idn, (ppid, _) in live.items():
                if ppid in parents and "ppid" not in seen.get(idn, ()):
                    seen.setdefault(idn, set()).add("ppid")
                    grew = True
        for idn in live:
            if idn[1] >= floor and idn not in no_token and "token" not in seen.get(idn, ()):
                blk = args_block(idn[0])
                if blk is not None and needle in blk:
                    seen.setdefault(idn, set()).add("token")
                elif blk is not None:
                    no_token.add(idn)
        for idn in seen:
            if idn in live and live[idn][1] != p.pid:
                left_group.add(idn)
        return live

    started, timed_out, breached, peak = time.time(), False, False, 0.0
    while p.poll() is None:
        live = sweep()
        fp = footprint_mib([pid for (pid, st) in seen if (pid, st) in live])
        if fp is not None and fp > peak:
            peak = fp
        if cap_mib is not None and fp is not None and fp > cap_mib:
            breached = True
            break
        if time.time() - started > cap_s:
            timed_out = True
            break
        time.sleep(poll_s)
    sweep()
    try:
        os.killpg(p.pid, signal.SIGKILL)       # the suite runner's own kill, first
    except (ProcessLookupError, PermissionError):
        pass
    p.wait()
    time.sleep(grace_s)
    live = sweep()
    after_group_kill = sorted(idn for idn in seen if idn in live)
    for pid, _ in after_group_kill:            # then by identity, for what left the group
        try:
            os.kill(pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
    time.sleep(grace_s)
    live = sweep()
    survivors = sorted(idn for idn in seen if idn in live)
    return {"rc": p.returncode, "timed_out": timed_out, "breached": breached,
            "peak_mib": peak,
            "seconds": time.time() - started, "blind": blind, "token": token,
            "seen": {idn: sorted(r) for idn, r in seen.items()},
            "left_the_group": sorted(left_group),
            "survived_the_group_kill": after_group_kill, "survivors": survivors}


def verdict_line(r: dict) -> str:
    if r["blind"]:
        return ("ORPHANS: UNKNOWN -- the process table could not be read, so 0 "
                "observed is not 0 present")
    return (f"ORPHANS: {len(r['survivors'])} of {len(r['seen'])} recorded "
            f"descendant(s) alive after the reap; {len(r['left_the_group'])} left "
            f"the process group; {len(r['survived_the_group_kill'])} survived the "
            f"group kill alone; peak footprint {r['peak_mib']:.1f} MiB"
            + ("; MEMORY CAP FIRED" if r["breached"] else "")
            + ("; TIME CAP FIRED" if r["timed_out"] else ""))


#: The 7 trees. Each ROOT starts 1 LEAF as described and then sleeps past the
#: cap; the leaf writes its pid to argv[1] and sleeps 20 s, so nothing built
#: here can outlive the self-check by more than that whatever happens to it.
_LEAF = "import os,sys,time; open(sys.argv[1],'w').write(str(os.getpid())); time.sleep(20)"
#: ★ THE 4TH FIELD IS WHAT EACH ROUTE MUST SEE BY CONSTRUCTION, and only that is
#: asserted. A leaf whose parent exits at once is its parent's child for the
#: few milliseconds `Popen` takes, so a sweep landing there shows `ppid` a leaf
#: it cannot be relied on to see. Counting that as coverage would make this
#: check pass or fail on timing -- a guard that fails with no defect present,
#: which is the class this round was convened about.
_TREES = {
    "plain grandchild":                      ("{}", "False", False, ("pgid", "ppid", "token")),
    "new session, parent alive":             ("{}", "True", False, ("ppid", "token")),
    "scrubbed environment, parent alive":    ("{'env': {'PATH': os.environ.get('PATH', '')}}", "False", False, ("pgid", "ppid")),
    "scrubbed + new session, parent alive":  ("{'env': {'PATH': os.environ.get('PATH', '')}}", "True", False, ("ppid",)),
    "daemonised (parent exits at once)":     ("{}", "True", True, ("token",)),
    "re-parented in the group, scrubbed":    ("{'env': {'PATH': os.environ.get('PATH', '')}}", "False", True, ("pgid",)),
    "daemonised AND scrubbed":               ("{'env': {'PATH': os.environ.get('PATH', '')}}", "True", True, ()),
}
_ROOT = ("import os,subprocess,sys,time\n"
         "leaf=[sys.executable,'-c',{leaf!r},sys.argv[1]]\n"
         "kw={kw}\n"
         "if {daemon}:\n"
         "    mid='import os,subprocess,sys;subprocess.Popen(%r,start_new_session={sess},**%r);os._exit(0)'%(leaf,kw)\n"
         "    subprocess.Popen([sys.executable,'-c',mid]).wait()\n"
         "else:\n"
         "    subprocess.Popen(leaf,start_new_session={sess},**kw)\n"
         "time.sleep(30)\n")


def self_check() -> int:
    """Build each tree, cap it, and print which route saw the leaf. Asserts only
    what holds BY CONSTRUCTION: each route sees the leaves `_TREES` says it must,
    every recorded identity is dead after the reap, and each of the 3 routes
    sees at least 1 leaf the other 2 do not."""
    t0 = table()
    if t0 is None or os.getpid() not in t0:
        print("SELF-CHECK REFUSED: the process table is unreadable here, so nothing "
              "below could be attributed. Not a pass.")
        return 3
    tmp, cleanup = pathlib.Path(tempfile.mkdtemp(prefix="capped_")), []

    def one(item):
        i, (label, (kw, sess, daemon, must)) = item
        pidfile = tmp / f"leaf{i}.pid"
        root = _ROOT.format(leaf=_LEAF, kw=kw, sess=sess, daemon=daemon)
        r = run_capped([sys.executable, "-c", root, str(pidfile)], cap_s=1.5,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        leaf = int(pidfile.read_text()) if pidfile.is_file() else -1
        cleanup.append(leaf)
        routes = next((v for (pid, _), v in r["seen"].items() if pid == leaf), [])
        return {"label": label, "routes": routes, "leaf": leaf, "must": must,
                "alive_after": leaf in (table() or {}), "r": r}

    #: THE 7 TREES RUN SIDE BY SIDE, so the check costs 1 cap and not 7. Each
    #: run records only its own group, its own lineage and its own token, so
    #: they cannot claim one another's processes.
    import concurrent.futures
    try:
        with concurrent.futures.ThreadPoolExecutor(len(_TREES)) as ex:
            rows = list(ex.map(one, enumerate(_TREES.items())))
    finally:
        for pid in cleanup:                     # ground truth, the fixture's own
            try:
                os.kill(pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError, OverflowError):
                pass
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"{'tree':40s} {'pgid':5s} {'ppid':5s} {'token':5s}  left group  "
          f"after group kill  after reap")
    for w in rows:
        r = w["r"]
        print(f"{w['label']:40s} " + " ".join(
            f"{'SEEN' if k in w['routes'] else '-':5s}" for k in ROUTES)
            + f"  {'yes' if any(p == w['leaf'] for p, _ in r['left_the_group']) else 'no':10s}"
            f"  {'ALIVE' if any(p == w['leaf'] for p, _ in r['survived_the_group_kill']) else 'dead' if w['routes'] else 'unseen':16s}"
            f"  {'ESCAPED' if w['alive_after'] else 'dead'}")
    cov = {k: sum(k in w["routes"] for w in rows) for k in ROUTES}
    both = sum(bool({"ppid", "token"} & set(w["routes"])) for w in rows)
    n = len(rows)
    print(f"\nleaves seen: pgid {cov['pgid']} of {n}, ppid {cov['ppid']} of {n}, "
          f"token {cov['token']} of {n}, ppid OR token {both} of {n}")
    print(f"leaves still alive after the reap: {sum(w['alive_after'] for w in rows)} "
          f"of {n} (each one is a leaf NO route recorded)")
    problems = []
    for w in rows:
        lost = sorted(set(w["must"]) - set(w["routes"]))
        if lost:
            problems.append(f"route(s) {lost} missed a leaf they see by construction: {w['label']}")
        if w["routes"] and w["alive_after"]:
            problems.append(f"a RECORDED leaf survived the reap: {w['label']}")
        if w["r"]["survivors"]:
            problems.append(f"the runner reported survivors: {w['label']}")
        extra = sorted(set(w["routes"]) - set(w["must"]))
        if extra:
            print(f"   note: {extra} also saw `{w['label']}` this run, by timing; not counted")
    #: EVERY ROUTE MUST EARN ITS PLACE, on what it sees BY CONSTRUCTION. A route
    #: is kept only if dropping it loses a leaf the other 2 do not see --
    #: composition on a measurement rather than on the fact that 3 can coexist.
    allr = sum(bool(w["must"]) for w in rows)
    for k in ROUTES:
        without = sum(bool(set(w["must"]) - {k}) for w in rows)
        print(f"   without `{k}`: {without} of {n} leaves seen, against {allr} with all 3")
        if without >= allr:
            problems.append(f"route `{k}` adds no leaf the other 2 miss: drop it")
    for pr in problems:
        print("FALSIFIED:", pr)
    print("SELF-CHECK", "FAILED" if problems else "PASSED")
    return 1 if problems else 0


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cap", type=float, default=400.0, help="wall-clock seconds")
    ap.add_argument("--cap-mib", type=float, default=None,
                    help="ceiling on the summed footprint of every recorded descendant")
    ap.add_argument("--poll", type=float, default=0.05, help="seconds between sweeps")
    ap.add_argument("--self-check", action="store_true",
                    help="build 7 process trees and print which route sees each")
    ap.add_argument("cmd", nargs=argparse.REMAINDER, help="-- command to run")
    a = ap.parse_args(argv[1:])
    if a.self_check:
        return self_check()
    cmd = a.cmd[1:] if a.cmd[:1] == ["--"] else a.cmd
    if not cmd:
        ap.error("no command given; put it after `--`")
    r = run_capped(cmd, a.cap, a.poll, cap_mib=a.cap_mib)
    print(verdict_line(r), file=sys.stderr)
    if r["blind"]:
        return 3
    if r["survivors"]:
        return 4
    if r["breached"]:
        return 125
    return 124 if r["timed_out"] else (r["rc"] if r["rc"] is not None else 1)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
