# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_class_and_the_sanity_question_2026-12-15', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 39da34769afa7c638bf82a094affba7c5a9ced4694c8931a4c4351c39a9021de
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- his sanity question of 2026-12-14, criterion 2
# (test size distribution), panel round joint_the_class_and_the_sanity_question_2026-12-15.
"""How many guard files are SMALL tests by the conventional RESOURCE definition?

THE CONVENTIONAL DEFINITION IS ABOUT RESOURCES, NOT A MEAN DURATION. Test size as
Google defines it (Software Engineering at Google, ch. 11; the 2010 Testing Blog
post "Test Sizes"), and as Bazel enforces it with default timeouts of 60 s small,
300 s medium, 900 s large: a SMALL test runs in 1 process, with no subprocess, no
filesystem sweep and no network. A per-file MEAN cannot decide "about 80 per cent
small": a mean of 16.884 s is compatible with 95 per cent of files under 1 s.

WHAT THIS MEASURES, BY AST, WITH 0 TEST RUNS. Per `bench/tests/test_*.py`:
  SPAWNS   -- calls a process-creating function (subprocess.*, os.system,
              os.popen, os.exec*/spawn*, asyncio.create_subprocess_*, pty.spawn);
  SWEEPS   -- calls a directory-enumerating function (glob, rglob, iterdir,
              walk, scandir, listdir), the predicate the development standard's
              P2 debt producer already uses for "derives its subjects at runtime";
  NETWORK  -- imports socket, urllib.request, http.client, requests or httpx.
A file with none of the 3 is SMALL-CANDIDATE.

★ THE DIRECTION OF THE ERROR IS KNOWN, AND IT IS WHAT MAKES THIS DECISIVE. The
scan reads each test file alone, so a spawn or sweep reached through an imported
helper or `conftest.py` is INVISIBLE to it. SMALL-CANDIDATE is therefore an UPPER
BOUND on the true small share. If that upper bound is below 0.80, criterion 2 is
DECIDED "outside" with no run at all. If it is not, the question stays open and
the remedy is a capped, timed sample stratified by these classes.

    python3 scripts/how_many_guards_are_small_by_resource_2026-12-15.py [--json]
"""
from __future__ import annotations

import argparse
import ast
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
SPAWN_ATTRS = {"run", "Popen", "call", "check_call", "check_output", "getoutput",
               "getstatusoutput"}
OS_SPAWN = {"system", "popen", "execv", "execve", "execvp", "execvpe", "execl", "execle",
            "execlp", "execlpe", "spawnv", "spawnve", "spawnvp", "spawnl", "posix_spawn",
            "posix_spawnp", "fork", "forkpty"}
SWEEP = {"glob", "rglob", "iglob", "iterdir", "walk", "scandir", "listdir"}
NET_MODULES = {"socket", "urllib.request", "http.client", "requests", "httpx"}


def classify(src: str) -> set[str]:
    tree = ast.parse(src)
    tags = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Attribute):
                base = f.value.id if isinstance(f.value, ast.Name) else ""
                if base == "subprocess" and f.attr in SPAWN_ATTRS:
                    tags.add("SPAWNS")
                elif base == "os" and f.attr in OS_SPAWN:
                    tags.add("SPAWNS")
                elif f.attr in ("create_subprocess_exec", "create_subprocess_shell", "spawn") \
                        and base in ("asyncio", "pty"):
                    tags.add("SPAWNS")
                if f.attr in SWEEP:
                    tags.add("SWEEPS")
            elif isinstance(f, ast.Name):
                if f.id in ("Popen", "check_output", "check_call"):
                    tags.add("SPAWNS")
                if f.id in SWEEP:
                    tags.add("SWEEPS")
        elif isinstance(n, ast.Import):
            if any(a.name in NET_MODULES for a in n.names):
                tags.add("NETWORK")
        elif isinstance(n, ast.ImportFrom):
            if (n.module or "") in NET_MODULES:
                tags.add("NETWORK")
    return tags


def wilson_two_routes(x: int, n: int) -> dict:
    from statsmodels.stats.proportion import proportion_confint
    import mpmath as mp
    mp.mp.dps = 40
    lo, hi = proportion_confint(x, n, 0.05, "wilson")
    z = mp.mpf("1.959963984540054"); ph = mp.mpf(x) / n; den = 1 + z ** 2 / n
    c = (ph + z ** 2 / (2 * n)) / den
    h = z * mp.sqrt(ph * (1 - ph) / n + z ** 2 / (4 * n ** 2)) / den
    return {"x": x, "n": n, "p": x / n, "wilson": (lo, hi),
            "agree": max(abs(float(c - h) - lo), abs(float(c + h) - hi))}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv[1:])
    files = sorted((REPO / "bench" / "tests").glob("test_*.py"))
    counts = {"SPAWNS": 0, "SWEEPS": 0, "NETWORK": 0}
    small, unparsed, both = 0, 0, 0
    for p in files:
        try:
            tags = classify(p.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            unparsed += 1
            continue
        for t in tags:
            counts[t] += 1
        small += not tags
        both += {"SPAWNS", "SWEEPS"} <= tags
    n = len(files) - unparsed
    iv = wilson_two_routes(small, n)
    out = {"guard_files": len(files), "unparsed": unparsed, "classified": n,
           "small_candidate_UPPER_BOUND": small, **{k.lower(): v for k, v in counts.items()},
           "spawns_and_sweeps": both, "share": iv["p"], "wilson": iv["wilson"],
           "routes_agree": iv["agree"],
           "decided_outside_80": iv["wilson"][1] < 0.80}
    if a.json:
        print(json.dumps(out, indent=2)); return 0
    print(f"guard files {len(files)}, classified {n}, unparsed {unparsed}")
    print(f"  SPAWNS a process        : {counts['SPAWNS']}")
    print(f"  SWEEPS a directory      : {counts['SWEEPS']}")
    print(f"  NETWORK import          : {counts['NETWORK']}")
    print(f"  both SPAWNS and SWEEPS  : {both}")
    print(f"  SMALL-CANDIDATE (UPPER BOUND on the true small share): {small} of {n} = "
          f"{iv['p']:.6f}  Wilson [{iv['wilson'][0]:.6f}, {iv['wilson'][1]:.6f}]  "
          f"(2 routes agree {iv['agree']:.2e})")
    print(f"  criterion 2 (about 0.80 small) DECIDED OUTSIDE with no run: "
          f"{iv['wilson'][1] < 0.80}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
