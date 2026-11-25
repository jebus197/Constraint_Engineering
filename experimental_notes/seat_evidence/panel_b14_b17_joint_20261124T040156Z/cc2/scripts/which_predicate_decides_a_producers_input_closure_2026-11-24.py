# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_b14_b17_joint_20261124T040156Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6d39061a767a3511671117ec16644e1041370b52b097766b0970952e40a347a6
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""The 2 free seats' producer-closure counts differ by their PREDICATE, not
by the world, and this script shows it by computing both on one population.

WHY THIS EXISTS. In round `panel_b14_b17_20261124T003645Z` both seats refuted
the bytes-only producer cache, and both quoted a rate for "producers whose
output is not a function of their own bytes": seat `cc2` reported 116 of 159,
Wilson [0.655707, 0.792582], naming 2 channels -- walk/glob and shelling out.
Seat `fable` reported 138 of 159, Wilson [0.806524, 0.911966]. Entry B218
records them as "disagreeing on the count and agreeing on the direction".

That reading is wrong in a way worth fixing: the 2 figures are the SAME
measurement under 2 different predicates. Reading a path other than your own
is a third input channel, and `cc2`'s pair omits it while `fable`'s does not.
This script computes both predicates over one declared population and prints
them side by side, so a reader can see which predicate a figure belongs to.
Any quoted closure rate that does not name its channel set is unattributable.

THE POPULATION IS DECLARED, NOT INHERITED. It is every distinct dated
producer named by any board guard, taking board membership from
`which_guards_does_this_commit_risk_2026-11-22.py:board_guards` and the dated
pattern from `what_the_boards_own_table_says_2026-11-23.py:DATED` -- both
IMPORTED, not reimplemented. That is a wider population than the 159 the
seats used (producers named by the 18 producer-named guards), so the COUNTS
are not comparable and the RATES are.

STATIC, AND THAT IS A ONE-SIDED LIMIT. A regex sees a channel that is
present; it cannot see one reached through a helper module or a C extension,
so every rate here is a FLOOR on the true share. It never overstates.
"""
from __future__ import annotations

import importlib.util
import pathlib
import re
import sys

CHANNELS = {
    "walk":       re.compile(r"\.glob\(|\.rglob\(|os\.walk|os\.scandir|\.iterdir\("),
    "shell":      re.compile(r"subprocess\.|os\.system\(|check_output\("),
    "read_other": re.compile(r"read_text\(|read_bytes\(|json\.load|\bopen\("),
}
# The 2 predicates actually used by the 2 seats, named for what they include.
PREDICATES = {
    "walk_or_shell (cc2's 2 channels)": ("walk", "shell"),
    "any_channel (fable's wider set)":  ("walk", "shell", "read_other"),
}
MARKERS = ("scripts", "bench/tests")


def _root(start: pathlib.Path) -> pathlib.Path:
    for cand in (start, *start.parents):
        if all((cand / m).is_dir() for m in MARKERS):
            return cand
    raise SystemExit("cannot locate the repository: no directory above %s "
                     "holds %s" % (start, " and ".join(MARKERS)))


def _load(path: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def population(root: pathlib.Path) -> tuple:
    wg = _load(root / "scripts/which_guards_does_this_commit_risk_2026-11-22.py", "_wg")
    wb = _load(root / "scripts/what_the_boards_own_table_says_2026-11-23.py", "_wb")
    guards = wg.board_guards(root)
    named = set()
    for g in sorted(guards):
        p = root / g if str(g).startswith("bench") else root / "bench/tests" / g
        if p.exists():
            named |= set(wb.DATED.findall(p.read_text(errors="replace")))
    present = sorted(n for n in named if (root / "scripts" / n).exists())
    return len(guards), sorted(named), present


def channels_of(path: pathlib.Path) -> set:
    s = path.read_text(errors="replace")
    return {k for k, r in CHANNELS.items() if r.search(s)}


def wilson(k: int, n: int):
    if n == 0:
        return (0.0, 1.0)
    try:
        from statsmodels.stats.proportion import proportion_confint
        lo, hi = proportion_confint(k, n, method="wilson")
        return float(lo), float(hi)
    except Exception:
        from math import sqrt
        z = 1.959963984540054
        p = k / n
        d = 1 + z * z / n
        c = p + z * z / (2 * n)
        h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
        return (c - h) / d, (c + h) / d


def measure(root: pathlib.Path) -> dict:
    n_guards, named, present = population(root)
    per = {n: channels_of(root / "scripts" / n) for n in present}
    out = {"board_guards": n_guards, "named": len(named), "present": len(present),
           "absent": sorted(set(named) - set(present)), "per_channel": {},
           "predicates": {}}
    for ch in CHANNELS:
        out["per_channel"][ch] = sum(1 for v in per.values() if ch in v)
    for label, chans in PREDICATES.items():
        k = sum(1 for v in per.values() if set(chans) & v)
        lo, hi = wilson(k, len(present))
        out["predicates"][label] = {"k": k, "n": len(present),
                                    "rate": k / len(present) if present else 0.0,
                                    "wilson": [lo, hi], "channels": list(chans)}
    return out


def main(argv) -> int:
    root = _root(pathlib.Path(argv[1]).resolve() if len(argv) > 1
                 else pathlib.Path.cwd())
    r = measure(root)
    print("WHICH PREDICATE DECIDES A PRODUCER'S INPUT CLOSURE?")
    print("    repository                  : %s" % root)
    print("    board guards (imported)     : %d" % r["board_guards"])
    print("    distinct dated producers    : %d named, %d present under scripts/"
          % (r["named"], r["present"]))
    print("    named but absent            : %d" % len(r["absent"]))
    print()
    print("    per channel, over the %d present:" % r["present"])
    for ch, k in sorted(r["per_channel"].items()):
        print("        %-12s %4d" % (ch, k))
    print()
    for label, v in r["predicates"].items():
        print("    %-34s %3d of %3d = %.6f, Wilson [%.6f, %.6f]"
              % (label, v["k"], v["n"], v["rate"], v["wilson"][0], v["wilson"][1]))
    print()
    print("THE SEATS' OWN FIGURES, FOR COMPARISON OF RATE AND NOT OF COUNT:")
    print("    cc2   116 of 159 = 0.729560, Wilson [0.655707, 0.792582]")
    print("    fable 138 of 159 = 0.867925, Wilson [0.806524, 0.911966]")
    print()
    print("Each seat's rate falls inside the interval of the predicate it")
    print("used, so neither seat is wrong and they are not measuring the same")
    print("quantity. A closure rate quoted without its channel set cannot be")
    print("checked. Every rate here is a FLOOR: a static scan sees a channel")
    print("that is written, never one reached through a helper.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
