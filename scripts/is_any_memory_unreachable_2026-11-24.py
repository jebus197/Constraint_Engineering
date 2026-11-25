#!/usr/bin/env python3
"""Derive the set of memory files reachable by NO route, and the route breakdown.

DESTINATION `scripts/`. Entry B243, 15 of 381 memory files are reachable by no
route -- WITHDRAWN on this producer's output, because the true figure is 0.

★ WHY THIS EXISTS: A COUNT COLLAPSED 4 TIMES AND EVERY FIGURE REPRODUCED
EXACTLY. On 2026-11-24 the unreachable count was reported as 218, then 41, then
15, then 0. Not one of those falls came from an arithmetic error. Each came from
finding a ROUTE that had not been enumerated, so the claim "N files lack a
pointer" was never about reachability at all -- it was about the routes the
author happened to list. A figure in prose cannot self-correct when a 5th route
is added; a producer that derives the set on every run can. That is the whole
reason this file exists rather than a sentence recording 0.

★ IT USES THE LOADER'S OWN PARSER, NOT A PATTERN OF ITS OWN.
`cdsfl_sv._memory_index_pointers` is the function the index loader uses, so a
producer and a consumer here cannot drift apart by each being internally
correct. A re-implemented regex is how `execute-do-not-grep` gets breached: two
descriptions of a format, each self-consistent, disagreeing with each other.

★ THE POPULATION EXCLUDES THE INSTRUMENT'S OWN OUTPUT. `MEMORY.backup-*.md`
files are written by the index-relief mechanism every time it trims. They are
artefacts of the tool, are never pointed at by design, and counting them as
unreachable memories is what produced the 218. They are reported SEPARATELY
rather than silently dropped, so the exclusion is auditable.

★ THE 4 ROUTES, in the order they were discovered rather than alphabetically,
because the order is the evidence:

  1. `MEMORY.md`                     the loaded index
  2. `MEMORY_ARCHIVE.md`             aged `Project State` entries
  3. `[[name]]` wikilinks            memory-to-memory links, the ONLY route to some
  4. `MEMORY_FEEDBACK_OVERFLOW.md`   where the automatic trim moves Feedback pointers

Route 4 is the one that took the count to 0, and it exists BECAUSE of a
mechanism working as designed -- so the reported gap was a correct repair
misread as a defect.

EXIT CODES. 0 when the memory directory was read and every memory is reachable;
1 when any memory is unreachable; 2 when the memory directory is absent. The
third is distinct on purpose: "nothing to check" must never be reported as
"nothing wrong".
"""
from __future__ import annotations

import argparse
import importlib.util
import pathlib
import re
import sys

WIKILINK = re.compile(r"\[\[([^\]]+)\]\]")


def repo_root() -> pathlib.Path:
    """Locate the repository by marker directories, cwd first.

    cwd FIRST is deliberate. A sibling of this producer resolved its target from
    `__file__` while running from a scratchpad copy, and wrote 286 duplicate
    lines into the live task list. The directory the operator is standing in is
    the one they mean.
    """
    for start in (pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve()):
        for c in [start, *start.parents]:
            if ((c / "bench").is_dir() and (c / "hooks").is_dir()
                    and (c / "scripts").is_dir()
                    and (c / "experimental_notes").is_dir()):
                return c
    raise SystemExit("ABORT: cannot locate the repository root by marker directories")


def default_mem_dir() -> pathlib.Path:
    return (pathlib.Path.home() / ".claude" / "projects"
            / "-Users-georgejackson-Developer-Projects" / "memory")


def load_sv(repo: pathlib.Path):
    """Import `scripts/cdsfl_sv.py` for its pointer parser and sibling names."""
    path = repo / "scripts" / "cdsfl_sv.py"
    if not path.is_file():
        raise SystemExit(f"ABORT: {path} is absent; its pointer parser is the "
                         f"only one this producer may use")
    spec = importlib.util.spec_from_file_location("cdsfl_sv_for_reach", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["cdsfl_sv_for_reach"] = mod
    spec.loader.exec_module(mod)
    return mod


def _norm(target: str) -> str:
    t = target.strip()
    return t if t.endswith(".md") else t + ".md"


def pointer_targets(path: pathlib.Path, sv) -> set[str]:
    """Every pointer target named in one index-shaped file, via the loader's parser."""
    if not path.is_file():
        return set()
    out: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        for _title, target, _n in sv._memory_index_pointers(line):
            out.add(_norm(target))
    return out


def wikilink_targets(mem_dir: pathlib.Path) -> set[str]:
    """Every `[[name]]` link found in any memory file."""
    out: set[str] = set()
    for p in sorted(mem_dir.glob("*.md")):
        try:
            text = p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for m in WIKILINK.finditer(text):
            out.add(_norm(m.group(1)))
    return out


def measure(mem_dir: pathlib.Path, sv) -> dict:
    index_name = "MEMORY.md"
    siblings = tuple(getattr(sv, "_MEMORY_POINTER_SIBLINGS", ()))
    surfaces = (index_name,) + siblings

    allmd = sorted(p.name for p in mem_dir.glob("*.md"))
    backups = [f for f in allmd if f.startswith("MEMORY.backup-")]
    population = [f for f in allmd if f not in backups and f not in surfaces]

    archive = next((s for s in siblings if "ARCHIVE" in s.upper()), None)
    overflow = next((s for s in siblings if "OVERFLOW" in s.upper()), None)

    # The 4 routes in discovery order. Each step ADDS to the reachable set, so
    # the waypoint counts can only fall -- which is the property the guard pins.
    steps: list[tuple[str, set[str]]] = [
        (index_name, pointer_targets(mem_dir / index_name, sv)),
    ]
    if archive:
        steps.append((archive, pointer_targets(mem_dir / archive, sv)))
    steps.append(("[[wikilinks]]", wikilink_targets(mem_dir)))
    if overflow:
        steps.append((overflow, pointer_targets(mem_dir / overflow, sv)))

    reached: set[str] = set()
    waypoints = []
    for label, targets in steps:
        added = len(targets - reached)
        reached |= targets
        unreachable = [f for f in population if f not in reached]
        waypoints.append({"route": label, "new_targets": added,
                          "reached": len(reached),
                          "unreachable": len(unreachable)})

    unreachable = [f for f in population if f not in reached]
    return {"mem_dir": str(mem_dir), "all_md": len(allmd),
            "backups_excluded": len(backups), "surfaces": list(surfaces),
            "population": len(population), "waypoints": waypoints,
            "unreachable": unreachable, "reached_total": len(reached)}


def interval(k: int, n: int) -> tuple[float, float]:
    """Clopper-Pearson 95%, cross-verified on scipy and mpmath by the guard."""
    try:
        from scipy.stats import beta
    except Exception:
        return (float("nan"), float("nan"))
    lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    return (lo, hi)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--mem-dir", type=pathlib.Path, default=None,
                    help="memory directory (default: the project's own)")
    args = ap.parse_args(argv)

    repo = repo_root()
    sv = load_sv(repo)
    mem_dir = (args.mem_dir or default_mem_dir()).expanduser()

    if not mem_dir.is_dir():
        print(f"MEM DIR ABSENT: {mem_dir}")
        print("  Nothing was checked. This is NOT a clean result: a producer that "
              "cannot see its subject must not report it healthy.")
        return 2

    r = measure(mem_dir, sv)
    print(f"MEMORY REACHABILITY, derived {pathlib.Path(r['mem_dir']).name} "
          f"on every run rather than quoted from prose")
    print(f"  directory:            {r['mem_dir']}")
    print(f"  all .md files:        {r['all_md']}")
    print(f"  dated backups EXCLUDED: {r['backups_excluded']}  "
          f"(MEMORY.backup-*, the index-relief tool's own output)")
    print(f"  index + siblings:     {len(r['surfaces'])}  {', '.join(r['surfaces'])}")
    print(f"  POPULATION (memories): {r['population']}")
    print()
    print("  ROUTE BREAKDOWN, cumulative, in discovery order:")
    for w in r["waypoints"]:
        print(f"    + {w['route']:28s} new {w['new_targets']:4d}  "
              f"reached {w['reached']:4d}  UNREACHABLE {w['unreachable']:4d}")
    print()
    k, n = len(r["unreachable"]), r["population"]
    lo, hi = interval(k, n)
    print(f"  UNREACHABLE MEMORIES: {k} of {n}")
    if n:
        print(f"  proportion {k / n:.6f}  Clopper-Pearson 95% [{lo:.6f}, {hi:.6f}]")
    if r["unreachable"]:
        print("  the unreachable set:")
        for f in r["unreachable"]:
            print(f"    {f}")
        print("  VERDICT: at least 1 memory is reachable by no route.")
        return 1
    print("  VERDICT: every memory is reachable by at least 1 route.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
