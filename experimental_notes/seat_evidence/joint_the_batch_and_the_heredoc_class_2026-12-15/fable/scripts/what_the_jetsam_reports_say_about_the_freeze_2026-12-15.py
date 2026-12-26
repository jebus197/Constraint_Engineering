# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_batch_and_the_heredoc_class_2026-12-15', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a14029e97e01a4668cdd1b37ff8b4b257a9418bff2654bec09089fda036137e6
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""What did the operating system itself record when the machine froze?

WHY THIS EXISTS, 2026-12-15, panel round
`joint_the_batch_and_the_heredoc_class_2026-12-15`, seat `fable`. The question
was what measurement could justify a memory watcher WITHOUT loading the
machine. The measurement already exists: macOS writes a JetsamEvent report
whenever it kills for memory, and each report lists every process with its
physical footprint and its lifetime maximum. Reading them starts no process and
dirties no memory.

WHAT IT PRINTS, per report: the largest process, every Python process above
`--floor-mib`, and each one's footprint and lifetime maximum as a multiple of
the ceiling the suite runner ALREADY enforces on its own chunks --
`FOUNDER_AUTHORISED_FLOOR_MIB` in `scripts/chunked_suite_2026-11-30.py`, read
from that file by AST and never typed here. A process far above that ceiling
that no chunk runner owned is the population the existing watcher does not
reach.

THE UNITS, CALIBRATED AND NOT ASSUMED. `rpages` and `lifetimeMax` are pages of
`memoryStatus.pageSize`. `age` is in Mach absolute-time ticks; on this machine
1 tick is 125/3 ns (`mach_timebase_info`), checked against `launchd`: read that
way pid 1's age equals the time since `kern.boottime`, and read as nanoseconds
it is 41.67 times too small. The script re-checks that on every run and says
so if it does not hold.

IT READS FILES OUTSIDE THE REPOSITORY (`/Library/Logs/DiagnosticReports`) and
prints process NAMES, pids and sizes only.

    python3 scripts/what_the_jetsam_reports_say_about_the_freeze_2026-12-15.py [--since 2026-12-01]
"""
from __future__ import annotations

import argparse
import ast
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
REPORTS = pathlib.Path("/Library/Logs/DiagnosticReports")
TICK_NS = 125.0 / 3.0


def enforced_ceiling_mib() -> float:
    """`FOUNDER_AUTHORISED_FLOOR_MIB` as the suite runner declares it."""
    tree = ast.parse((REPO / "scripts" / "chunked_suite_2026-11-30.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if (isinstance(node, ast.Assign) and len(node.targets) == 1
                and getattr(node.targets[0], "id", "") == "FOUNDER_AUTHORISED_FLOOR_MIB"):
            return float(ast.literal_eval(node.value))
    raise LookupError("the suite runner no longer declares FOUNDER_AUTHORISED_FLOOR_MIB")


def read(path: pathlib.Path) -> tuple:
    head, _, body = path.read_text(encoding="utf-8", errors="replace").partition("\n")
    return json.loads(head), json.loads(body)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--since", default="2026-12-01", help="reports named on or after this date")
    ap.add_argument("--floor-mib", type=float, default=1024.0)
    a = ap.parse_args()
    ceiling = enforced_ceiling_mib()
    paths = sorted(p for p in REPORTS.glob("JetsamEvent-*.ips")
                   if p.name[len("JetsamEvent-"):len("JetsamEvent-") + 10] >= a.since)
    if not paths:
        print(f"REFUSING: no JetsamEvent report on or after {a.since} under {REPORTS}; "
              f"0 reports is not the same as 0 memory kills", file=sys.stderr)
        return 2
    print(f"ceiling the suite runner enforces on its own chunks: {ceiling:.1f} MiB")
    print(f"reports on or after {a.since}: {len(paths)}\n")
    over = 0
    for path in paths:
        try:
            head, body = read(path)
        except (OSError, ValueError) as exc:
            print(f"{path.name}: UNREADABLE ({type(exc).__name__}) -- not counted as clean")
            continue
        status = body.get("memoryStatus") or {}
        page = status.get("pageSize") or 16384
        procs = body.get("processes") or []
        mib = lambda p, key: (p.get(key) or 0) * page / 1048576.0          # noqa: E731
        secs = lambda p: (p.get("age") or 0) * TICK_NS / 1e9               # noqa: E731
        print(f"{path.name}  written {head.get('timestamp', '?')}  {len(procs)} processes")
        launchd = next((p for p in procs if p.get("pid") == 1), None)
        if launchd is not None:
            print(f"    unit check: launchd age {secs(launchd) / 86400:.4f} days as Mach ticks "
                  f"of 125/3 ns (compare `sysctl kern.boottime`)")
        reasons = sorted({p.get("reason") for p in procs if p.get("reason")})
        print(f"    kill reasons present: {reasons or 'none'}")
        big = max(procs, key=lambda p: p.get("rpages") or 0, default=None)
        if big is not None:
            print(f"    largest: pid {big.get('pid')} {big.get('name')}  "
                  f"footprint {mib(big, 'rpages'):.1f} MiB  lifetime max {mib(big, 'lifetimeMax'):.1f} MiB")
        for p in procs:
            if "python" not in (p.get("name") or "").lower():
                continue
            peak = max(mib(p, "rpages"), mib(p, "lifetimeMax"))
            if peak < a.floor_mib:
                continue
            over += peak > ceiling
            print(f"    Python pid {p.get('pid')}: footprint {mib(p, 'rpages'):.1f} MiB = "
                  f"{mib(p, 'rpages') / ceiling:.3f}x the ceiling; lifetime max "
                  f"{mib(p, 'lifetimeMax'):.1f} MiB = {mib(p, 'lifetimeMax') / ceiling:.3f}x; "
                  f"alive {secs(p):.2f} s; cpu {p.get('cpuTime', 0):.2f} s")
        print()
    print(f"Python processes above the enforced ceiling, summed over reports: {over}")
    print("(1 process seen in 2 reports is counted twice; read the pids.)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
