#!/usr/bin/env python3
"""Does `claude -p` answer from a given directory, and WAS THE MACHINE QUIET?

★ WHY BOTH HALVES. On 2026-11-24 a probe of `claude -p` from the repository
produced 0 bytes in 24 minutes 9 seconds, and the hypothesis recorded at the
time was the trust dialog: `hasTrustDialogAccepted` is False for
`Constraint_Engineering` and True for its parent. THE CONTROL REFUTED IT --- the
trusted parent timed out identically --- and the condition that was NOT
controlled for was the machine: a 47-guard pytest run was live on 8 cores with
swap 77 per cent used.

So a verdict about the CLI is worthless without the load it was taken under, and
this producer refuses to report one without it. A reader who sees `0 bytes` and
a quiet machine learns something; a reader who sees `0 bytes` under a live test
run learns nothing about the CLI at all.

★ AND WHY IT MATTERS BEYOND A PROBE. `bench/experiment_11_orchestrator.py`
documents `set_panel_cwd(None)` as "the code-experiment default", restoring
inheritance of the runner's cwd, and states that the shell-bearing routes
(`claude_cli`, `codex_exec`) inherit it. The PANEL confines each seat to a
sandbox copy; the EXPERIMENT does not. So the panel's seats answering is not
evidence that the experiment's seats will, because they do not run in the same
directory. A seat that returns 0 bytes is an ENVIRONMENT fault and must never be
recorded as a model failure --- that is the provenance failure this project
already documents.

MODES:
    --quick            report the binary and the machine only; dispatches NOTHING
    --dir PATH         probe one directory (repeatable)
    --timeout SECONDS  bound each probe (default 100)
Exit 0 when every probed directory answered, 3 when one did not, 4 when the
machine was NOT quiet (so the result is INDETERMINATE, not a verdict), 2 on a
usage or environment error.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import time

PAGE = 16384
#: A machine is QUIET when no test runner is live AND the 1-minute load is below
#: this many of the 8 logical cores. Chosen from the project's own budget note:
#: 1 pytest tree peaks at 364.7 MiB and the measured safe heavy budget is 2, so
#: a load above 2 means something heavy is already running.
QUIET_LOAD = 2.0
PROMPT = "Print exactly: Ready!"
EXPECT = "Ready!"
#: ★★★ THE BOUND IS DERIVED FROM THE DISPATCHER, NEVER TYPED, AND THAT IS THE
#: WHOLE LESSON OF 2026-11-24. The first version of this producer defaulted to
#: 100 s and reported `0 bytes` from 2 directories, which was read as the CLI
#: being down and then as the trust dialog blocking it. BOTH readings were
#: wrong. `claude -p` is one-shot: it emits NOTHING until the answer is
#: complete, and a real seat measured 881.4 s and 885.1 s on the panel round of
#: 2026-11-24 18:16 against the dispatcher's own 900 s budget. A 100 s bound on
#: a 900 s operation cannot distinguish a dead CLI from a working one, so the
#: figure was uninformative and was briefly treated as a blocker.
FALLBACK_SEAT_TIMEOUT = 900


def seat_timeout() -> tuple[float, str]:
    """The CLI seat budget, READ FROM THE DISPATCHER'S OWN CONFIG.

    Derived rather than typed so the probe cannot drift from the thing it is
    probing. Falls back only when the module cannot be imported, and SAYS SO.
    """
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    bench = os.path.join(os.path.dirname(here), "bench")
    if bench not in sys.path:
        sys.path.insert(0, bench)
    try:
        import experiment_11_orchestrator as orch
    except Exception as exc:
        return float(FALLBACK_SEAT_TIMEOUT), f"fallback {FALLBACK_SEAT_TIMEOUT}s ({exc})"
    # ★★★ CALL IT, DO NOT READ IT, AND THE FIRST VERSION OF THIS FUNCTION IS THE
    # ARGUMENT FOR THE RULE. The seat configs are a LOCAL variable inside
    # `load_default_config`, so NO module attribute holds them: an introspection
    # over `dir(orch)` found nothing and fell back to a TYPED 900. That fallback
    # happened to equal the truth, which is the worst possible outcome --- a
    # fail-safe indistinguishable from a reading. `execute-do-not-grep` applies
    # to a producer reading its own project exactly as it applies to a test.
    try:
        cfg = orch.load_default_config()
    except Exception as exc:
        return float(FALLBACK_SEAT_TIMEOUT), (
            f"fallback {FALLBACK_SEAT_TIMEOUT}s (load_default_config raised: {exc})")
    best, where, seen = None, "", 0
    for mc in getattr(cfg, "models", None) or []:
        if getattr(mc, "api", None) != "claude_cli":
            continue
        seen += 1
        t = getattr(mc, "timeout", None)
        if isinstance(t, int) and (best is None or t > best):
            best, where = t, f"{getattr(mc, 'label', '?')}.timeout"
    if best is None:
        return float(FALLBACK_SEAT_TIMEOUT), (
            f"fallback {FALLBACK_SEAT_TIMEOUT}s (load_default_config returned "
            f"{seen} claude_cli seat(s), none with an integer timeout)")
    return float(best), (
        f"CALLED load_default_config(): {seen} claude_cli seat(s), max is "
        f"{where} = {best}s")


def machine() -> dict:
    out = {}
    try:
        la = subprocess.run(["uptime"], capture_output=True, text=True, timeout=20).stdout
        m = re.search(r"load averages?:\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)", la)
        if m:
            out["load1"], out["load5"], out["load15"] = (float(m.group(i)) for i in (1, 2, 3))
    except Exception as exc:
        out["load_error"] = str(exc)
    try:
        vs = subprocess.run(["vm_stat"], capture_output=True, text=True, timeout=20).stdout
        d = {}
        for line in vs.splitlines():
            mm = re.match(r"(.+?):\s+(\d+)\.?", line)
            if mm:
                d[mm.group(1).strip()] = int(mm.group(2))
        recl = (d.get("Pages free", 0) + d.get("Pages inactive", 0)
                + d.get("Pages speculative", 0))
        out["reclaimable_mib"] = recl * PAGE / 2 ** 20
        out["free_mib"] = d.get("Pages free", 0) * PAGE / 2 ** 20
        out["compressor_mib"] = d.get("Pages occupied by compressor", 0) * PAGE / 2 ** 20
    except Exception as exc:
        out["vm_error"] = str(exc)
    try:
        sw = subprocess.run(["sysctl", "-n", "vm.swapusage"],
                            capture_output=True, text=True, timeout=20).stdout
        mu = re.search(r"used\s*=\s*([\d.]+)M", sw)
        tt = re.search(r"total\s*=\s*([\d.]+)M", sw)
        if mu and tt:
            out["swap_used_mib"] = float(mu.group(1))
            out["swap_total_mib"] = float(tt.group(1))
    except Exception as exc:
        out["swap_error"] = str(exc)
    try:
        r = subprocess.run(["pgrep", "-f", "pytest"], capture_output=True, text=True, timeout=20)
        pids = [p for p in r.stdout.split() if p.strip()]
        out["pytest_live"] = len(pids)
    except Exception as exc:
        out["pytest_error"] = str(exc)
    return out


def is_quiet(m: dict) -> tuple[bool, str]:
    if m.get("pytest_live", 0) > 0:
        return False, f"{m['pytest_live']} pytest process(es) are live"
    l1 = m.get("load1")
    if l1 is None:
        return False, "the 1-minute load average could not be read"
    if l1 >= QUIET_LOAD:
        return False, f"the 1-minute load is {l1:.2f}, at or above {QUIET_LOAD:.2f}"
    return True, f"no test runner live and the 1-minute load is {l1:.2f}"


def probe(cli: str, cwd: str, timeout: float) -> dict:
    t0 = time.monotonic()
    try:
        r = subprocess.run([cli, "-p", PROMPT], cwd=cwd, capture_output=True,
                           text=True, timeout=timeout)
        dt = time.monotonic() - t0
        return dict(cwd=cwd, timed_out=False, seconds=dt, exit=r.returncode,
                    bytes_out=len(r.stdout), answered=EXPECT in r.stdout,
                    stderr_head=r.stderr.strip()[:160])
    except subprocess.TimeoutExpired as e:
        dt = time.monotonic() - t0
        # ★ A TIMEOUT MUST NOT DISCARD stderr. The first version of this probe
        # returned an empty stderr on timeout, and that is precisely the stream
        # that discriminates an AUTHENTICATION failure ("Failed to authenticate:
        # OAuth session expired") from resource contention. Losing it is how a
        # 0-byte result becomes an unattributable fact.
        def _txt(v):
            if v is None:
                return ""
            return v.decode("utf-8", "replace") if isinstance(v, bytes) else str(v)
        got, err = _txt(e.stdout), _txt(e.stderr)
        return dict(cwd=cwd, timed_out=True, seconds=dt, exit=None,
                    bytes_out=len(got), answered=False,
                    stderr_head=err.strip()[:300],
                    partial_stdout=got.strip()[:200])
    except OSError as exc:
        return dict(cwd=cwd, timed_out=False, seconds=time.monotonic() - t0,
                    exit=None, bytes_out=0, answered=False, stderr_head=str(exc)[:160])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", action="append", default=None,
                    help="a directory to probe; repeatable")
    ap.add_argument("--timeout", type=float, default=None,
                    help="override the bound; the default is DERIVED from the "
                         "dispatcher's own claude_cli seat budget")
    ap.add_argument("--quick", action="store_true",
                    help="report the binary and the machine only; dispatch NOTHING")
    a = ap.parse_args()

    cli = shutil.which("claude")
    print("=" * 74)
    print("  DOES `claude -p` ANSWER FROM HERE, AND WAS THE MACHINE QUIET?")
    print("=" * 74)
    print(f"  binary: {cli}")
    if cli is None:
        print("  the claude CLI is not on PATH; nothing can be concluded")
        return 2
    try:
        v = subprocess.run([cli, "--version"], capture_output=True, text=True, timeout=60)
        print(f"  version: {v.stdout.strip()!r}  exit {v.returncode}")
        print("  ** the binary RUNS, so a 0-byte answer is not a missing binary **")
    except Exception as exc:
        print(f"  --version failed: {exc}")
        return 2

    m = machine()
    quiet, why = is_quiet(m)
    print()
    print("  MACHINE AT THE MOMENT OF MEASUREMENT (the half a verdict is useless without)")
    print(f"    load averages    : {m.get('load1')} {m.get('load5')} {m.get('load15')}")
    print(f"    pytest live      : {m.get('pytest_live')}")
    print(f"    free pages       : {m.get('free_mib', float('nan')):.1f} MiB"
          f"   ** NOT headroom; macOS keeps this low by design **")
    print(f"    RECLAIMABLE      : {m.get('reclaimable_mib', float('nan')):.1f} MiB"
          f"   (free + inactive + speculative)")
    print(f"    compressor       : {m.get('compressor_mib', float('nan')):.1f} MiB")
    if "swap_used_mib" in m:
        print(f"    swap used        : {m['swap_used_mib']:.2f} of "
              f"{m['swap_total_mib']:.2f} MiB = "
              f"{m['swap_used_mib']/m['swap_total_mib']:.6f}")
    print(f"    QUIET            : {quiet}  ({why})")

    if a.quick:
        print()
        print("  --quick: NOTHING was dispatched, so this says nothing about the CLI.")
        return 0

    bound, origin = seat_timeout()
    if a.timeout is not None:
        bound, origin = a.timeout, f"OVERRIDDEN on the command line to {a.timeout:.0f}s"
    dirs = a.dir or ["."]
    print()
    print(f"  seat budget: {bound:.0f}s -- {origin}")
    if bound < FALLBACK_SEAT_TIMEOUT:
        print(f"  ** WARNING: a bound below {FALLBACK_SEAT_TIMEOUT}s cannot "
              f"distinguish a dead CLI from a working one. `claude -p` emits "
              f"NOTHING until it finishes, and seats measured 881.4s and 885.1s "
              f"on 2026-11-24. A short bound reports 0 bytes either way. **")
    print(f"  probing {len(dirs)} directory(ies)")
    results = [probe(cli, d, bound) for d in dirs]
    print()
    for r in results:
        state = ("TIMED OUT" if r["timed_out"]
                 else ("ANSWERED" if r["answered"] else f"exit {r['exit']}, no answer"))
        print(f"    {r['cwd']}")
        print(f"      {state} in {r['seconds']:.1f}s, {r['bytes_out']} byte(s) out")
        if r.get("partial_stdout"):
            print(f"      partial stdout: {r['partial_stdout']!r}")
        if r["stderr_head"]:
            print(f"      stderr: {r['stderr_head']!r}")
            low = r["stderr_head"].lower()
            if "authenticate" in low or "oauth" in low or "login" in low:
                print("      ** AUTHENTICATION, not contention: this names a "
                      "credential and needs HIS interactive login **")

    answered = sum(1 for r in results if r["answered"])
    n = len(results)
    print()
    print(f"  answered: {answered}/{n} = {answered/n:.6f}")
    if not quiet:
        print()
        print("  ** INDETERMINATE, NOT A VERDICT. The machine was not quiet, so a")
        print("     0-byte result is not attributable to the CLI, to the directory,")
        print("     or to the trust state. Re-run when QUIET is True. **")
        return 4
    if answered < n:
        print()
        print("  REFUSED: at least 1 directory did not answer on a QUIET machine.")
        print("  A seat returning 0 bytes is an ENVIRONMENT fault. Do NOT record it")
        print("  as a model failure, and do NOT dispatch a run until this is 0.")
        return 3
    print()
    print("  every probed directory answered on a quiet machine.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
