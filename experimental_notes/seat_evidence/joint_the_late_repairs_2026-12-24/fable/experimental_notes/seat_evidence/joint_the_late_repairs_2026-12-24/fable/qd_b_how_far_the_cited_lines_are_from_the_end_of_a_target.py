# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 671317d36f11bdad81d026f6d3cd1e36e71ee2c4c25b1fdf8ead6394e80552a0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION D(b), seat `fable` fork C: how many lines may a repair take out of a B20 target before
`test_line_citations_resolve_2026-09-01.py::test_no_live_citation_points_past_the_end_of_its_file`
goes red? Uses the test module's OWN pattern, placeholder list and liveness rule; only the file
list is a walk of the tree here, because this copy has no git (the test asks `git ls-files`).

usage: python3 -B <this file>        from the project folder
"""
import importlib.util
import pathlib
import sys

REPO = pathlib.Path.cwd()
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "bench" / "tests")]
spec = importlib.util.spec_from_file_location(
    "lc", REPO / "bench/tests/test_line_citations_resolve_2026-09-01.py")
lc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lc)

TARGETS = {"bench/dm/_memory.py": [], "bench/runner_core.py": []}
files = [p for ext in ("*.md", "*.py", "*.sh") for p in REPO.rglob(ext)
         if "bench/logs" not in str(p) and "/.cdsfl_tmp/" not in str(p)]
n = 0
for p in files:
    rel = str(p.relative_to(REPO))
    if lc.is_archived_run_output(rel) or not lc._is_live(rel):
        continue
    try:
        txt = p.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        continue
    for m in lc.CITATION.finditer(txt):
        target, line = m.group(1), int(m.group(2))
        if lc.PLACEHOLDER.search(target):
            continue
        n += 1
        for t in TARGETS:
            if t.endswith(target) and (target == t or "/" not in target or t.endswith("/" + target)
                                       or target.endswith(pathlib.Path(t).name)):
                if pathlib.Path(target).name == pathlib.Path(t).name:
                    TARGETS[t].append((line, rel))
print(f"{n} live citations read from {len(files)} files (a walk, not `git ls-files`)")
for t, cites in TARGETS.items():
    length = sum(1 for _ in (REPO / t).open(encoding="utf-8", errors="ignore"))
    cites.sort(reverse=True)
    top = cites[:5]
    print(f"{t}: {length} lines, {len(cites)} live citation(s); the 5 highest: "
          f"{[(l, f) for l, f in top]}")
    if cites:
        room = length - cites[0][0]
        print(f"    a repair that leaves the file SHORTER by more than {room} line(s) turns the test red; "
              f"past the end today: {sum(l > length for l, _ in cites)}")
