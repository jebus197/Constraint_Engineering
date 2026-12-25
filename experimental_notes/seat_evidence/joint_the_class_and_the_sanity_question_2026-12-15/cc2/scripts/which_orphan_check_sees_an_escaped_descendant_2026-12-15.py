# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_class_and_the_sanity_question_2026-12-15', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 73d837e4834600ad995036996a208ba4d8b9a252ace555daf210b39c84b8277f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- his instruction 2026-12-14 to run the applied fixes
# past a further panel; falsifier for fix 4 (the "0 orphans" check) in round
# joint_the_class_and_the_sanity_question_2026-12-15.
"""Which orphan check sees a descendant that escaped a capped run's process group?

THE CHECK UNDER TEST. After the 400 s capped runs of 2026-12-14, "0 orphans" was
asserted from a NAME match (`pgrep -f precommit_gate_cost`). A descendant whose
command line does not carry that name -- a board spawned as `python3 -m pytest
<files>`, as item 21 of the fix list OBSERVED running for 22 minutes -- is
invisible to it, and so is one that left the group by `setsid`.

WHAT IT DOES. Builds 4 real process trees of `/bin/sleep`, each under a root
spawned with `start_new_session=True` exactly as `scripts/chunked_suite_2026-11-30.py`
spawns a chunk, then kills the root's group with `os.killpg` as that runner does:
  S1 child and grandchild in the root's group (CONTROL -- killpg reaches both);
  S2 grandchild started with start_new_session=True under a LIVE parent;
  S3 as S2 with the grandchild's environment SCRUBBED (`env={}`);
  S4 FAST DETACH: the parent exits at once, so the grandchild is reparented to
     pid 1 before any poll can see it under its parent.
It then asks 3 checks which survivors are orphans of the run:
  NAME     -- a command line containing the guard stem, which is the 2026-12-14
              check. The stem is DERIVED from `UNJUDGEABLE` in
              `scripts/what_the_unjudgeable_guards_cost_2026-12-15.py`, never typed;
  PGID     -- a live process still in the killed root's group;
  CLOSURE  -- every process seen as a descendant of the root while the run was
              alive, polled every 0.1 s and keyed by (pid, create_time) so a
              recycled pid cannot match, plus any live process in a session or
              group a recorded descendant owned.
The NAME check's stem never occurs in these trees, which is the real situation:
an orphaned board's argv carries test file names, not the guard's stem.

★ AN ENVIRONMENT MARKER IS NOT MEASURED AS A CHECK HERE, AND THE REASON IS A
FINDING. In a sandboxed context `psutil.Process.environ()` returns `{}` WITHOUT
raising, even for a child this script spawned with the marker set; it is printed
below as ENV-CANARY. A marker scan built on it would report "0 orphans" by being
blind. Any marker check must first see a canary it planted, or refuse.

EXIT 1 and FALSIFIED when the check chosen by `--check` (default `name`) misses
an orphan in S2 or S3, the escape form every live `start_new_session=True` site
in this tree uses (a parent that waits). S4 is reported, never counted: it is
the stated residual of any polling check. Every process is SIGKILLed in a
`finally`, whatever happens.

    python3 scripts/which_orphan_check_sees_an_escaped_descendant_2026-12-15.py [--check name|pgid|closure]
"""
from __future__ import annotations

import argparse
import ast
import os
import pathlib
import signal
import subprocess
import sys
import textwrap
import time

import psutil

REPO = pathlib.Path(__file__).resolve().parents[1]
COST = REPO / "scripts" / "what_the_unjudgeable_guards_cost_2026-12-15.py"
POLL_S = 0.1
MARK = "CDSFL_ORPHAN_PROBE"


def guard_stem() -> str:
    """The first UNJUDGEABLE guard's stem, as the 2026-12-14 check used it."""
    for n in ast.parse(COST.read_text(encoding="utf-8")).body:
        if (isinstance(n, ast.Assign) and len(n.targets) == 1
                and getattr(n.targets[0], "id", "") == "UNJUDGEABLE"):
            first = ast.literal_eval(n.value)[0]
            stem = first[len("test_"):] if first.startswith("test_") else first
            return stem.split("_20")[0]          # drop the date suffix
    raise LookupError("UNJUDGEABLE is no longer declared")


#: The root's own program per scenario. It builds the tree and then sleeps, so
#: the parent is LIVE unless the scenario says otherwise.
_ROOT = {
    "S1": """
        import subprocess, time
        c = subprocess.Popen(["/bin/sh", "-c", "/bin/sleep 30 & wait"])
        time.sleep(30)
    """,
    "S2": """
        import subprocess, time
        c = subprocess.Popen([__import__("sys").executable, "-c",
            "import subprocess,time; subprocess.Popen(['/bin/sleep','30'], start_new_session=True); time.sleep(30)"])
        time.sleep(30)
    """,
    "S3": """
        import subprocess, time
        c = subprocess.Popen([__import__("sys").executable, "-c",
            "import subprocess,time; subprocess.Popen(['/bin/sleep','30'], start_new_session=True, env={}); time.sleep(30)"])
        time.sleep(30)
    """,
    "S4": """
        import subprocess, time
        c = subprocess.Popen([__import__("sys").executable, "-c",
            "import subprocess; subprocess.Popen(['/bin/sleep','30'], start_new_session=True)"])
        time.sleep(30)
    """,
}


def _ident(p: psutil.Process):
    try:
        return (p.pid, p.create_time())
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return None


def _alive(ident) -> bool:
    try:
        return psutil.Process(ident[0]).create_time() == ident[1]
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return False


def run_scenario(name: str) -> dict:
    env = dict(os.environ)
    env[MARK] = f"{name}-{os.getpid()}"
    root = subprocess.Popen([sys.executable, "-c", textwrap.dedent(_ROOT[name])],
                            env=env, start_new_session=True)
    pgid = os.getpgid(root.pid)
    seen, groups = {}, {pgid}
    every = set()
    try:
        deadline = time.time() + 1.5
        while time.time() < deadline:           # the run is "alive" for 1.5 s
            try:
                for d in psutil.Process(root.pid).children(recursive=True):
                    i = _ident(d)
                    if i:
                        seen[i] = d
                        try:
                            groups |= {os.getpgid(d.pid), os.getsid(d.pid)}
                        except OSError:
                            pass
            except psutil.NoSuchProcess:
                break
            time.sleep(POLL_S)
        # env-canary: can this context read the marker on the root it set it on?
        try:
            canary = psutil.Process(root.pid).environ().get(MARK) == env[MARK]
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            canary = False
        # the ground truth BEFORE the kill: every live process carrying our root
        # as an ancestor, or born in this scenario under pid 1 with our sleep argv.
        before = {(_ident(p)) for p in psutil.process_iter()
                  if p.pid != os.getpid()}
        os.killpg(pgid, signal.SIGKILL)
        root.wait()
        time.sleep(0.3)
        # ORPHANS, by construction: every /bin/sleep 30 alive now that was not
        # alive before this scenario started its root. Identified by create_time.
        t0 = psutil.Process(os.getpid()).create_time()
        orphans = []
        for p in psutil.process_iter(["pid", "cmdline", "create_time"]):
            if (p.info.get("cmdline") == ["/bin/sleep", "30"]
                    and (p.info.get("create_time") or 0) >= root_create):
                orphans.append((p.pid, p.info["create_time"]))
        every = set(orphans)
        return {"orphans": every, "seen": set(seen), "groups": groups, "canary": canary,
                "pgid": pgid, "mark_prefix": env[MARK]}
    finally:
        if root.poll() is None:            # never leave the root itself behind
            os.killpg(pgid, signal.SIGKILL)
            root.wait()


def detect(check: str, res: dict, stem: str) -> set:
    found = set()
    for pid, ct in res["orphans"]:
        try:
            p = psutil.Process(pid)
            if check == "name":
                if stem in " ".join(p.cmdline()):
                    found.add((pid, ct))
            elif check == "pgid":
                if os.getpgid(pid) == res["pgid"]:
                    found.add((pid, ct))
            elif check == "env":
                if (p.environ().get(MARK) or "").startswith(res["mark_prefix"]):
                    found.add((pid, ct))
            elif check == "closure":
                if (pid, ct) in res["seen"] or os.getpgid(pid) in res["groups"] \
                        or os.getsid(pid) in res["groups"]:
                    found.add((pid, ct))
        except (psutil.NoSuchProcess, OSError):
            pass
    return found


def main(argv: list[str]) -> int:
    global root_create
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", choices=("name", "pgid", "env", "closure"), default="name")
    a = ap.parse_args(argv[1:])
    stem = guard_stem()
    print(f"NAME check stem, derived from UNJUDGEABLE: {stem!r}")
    misses_real, rows, reap = [], [], set()
    try:
        for s in ("S1", "S2", "S3", "S4"):
            root_create = time.time() - 0.05
            res = run_scenario(s)
            reap |= res["orphans"]
            got = {c: detect(c, res, stem) for c in ("name", "pgid", "env", "closure")}
            n = len(res["orphans"])
            rows.append((s, n, {c: len(v) for c, v in got.items()}, res["canary"]))
            if s in ("S2", "S3") and len(got[a.check]) < n:
                misses_real.append(s)
    finally:
        for pid, ct in reap:
            try:
                if psutil.Process(pid).create_time() == ct:
                    os.kill(pid, signal.SIGKILL)
            except (psutil.NoSuchProcess, OSError):
                pass
    print(f"{'scen':4s} {'orphans':>7s}  {'NAME':>4s} {'PGID':>4s} {'ENV':>4s} {'CLOSURE':>7s}  ENV-READABLE-ON-PYTHON-ROOT")
    for s, n, g, canary in rows:
        print(f"{s:4s} {n:7d}  {g['name']:4d} {g['pgid']:4d} {g['env']:4d} {g['closure']:7d}  {canary}")
    for _ in range(20):                       # SIGKILL teardown is not instant
        left = [pid for pid, ct in reap if _alive((pid, ct))]
        if not left:
            break
        time.sleep(0.05)
    print(f"reaped; survivors after reap: {len(left)}")
    if misses_real:
        print(f"FALSIFIED: the {a.check.upper()} check reports fewer orphans than exist in "
              f"{misses_real} -- the escape form this tree's own runners use.")
        return 1
    print(f"the {a.check.upper()} check sees every orphan in S2 and S3.")
    return 0


root_create = 0.0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
