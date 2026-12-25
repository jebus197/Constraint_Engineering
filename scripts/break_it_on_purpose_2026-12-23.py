#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED
"""Undo 1 repair at a time and see whether the tests that guard it notice.

The repairs of 2026-12-23 were each checked by breaking them on purpose. This is the
producer of the counts quoted for them: every break is a row of
`experimental_notes/data/deliberate_breaks_2026-12-23.json`, naming the file, the text to
undo, what it becomes, and 1 test that must then fail.

It never edits the project. It works in a throwaway copy without the key file and without
the history, and deletes that copy at the end.

  --check          are all the texts still there, exactly once each? (1 second, no tests)
  --group NAME     run 1 group; repeat for more. With neither option it lists the groups.

A group takes 10 seconds to a few minutes, so run them 1 or 2 at a time.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
DATA = REPO / "experimental_notes" / "data" / "deliberate_breaks_2026-12-23.json"
NOT_COPIED = {".git", ".env", ".cdsfl_tmp", ".pytest_cache"}
LIVE_HOOKS = 'pathlib.Path.home() / ".claude" / "hooks"'
COPIED_HOOKS = 'pathlib.Path(__file__).resolve().parents[2] / "hooks"'


def lost_anchors(groups: dict, root: pathlib.Path = REPO) -> list[str]:
    """The breaks whose text is no longer found exactly once, which would prove nothing."""
    out = []
    for name, g in groups.items():
        for file, label, old, _new, _expect in g["cases"]:
            p = root / file
            n = p.read_text(encoding="utf-8").count(old) if p.is_file() else 0
            if n != 1:
                out.append(f"{name}: {label}: found {n} times in {file}")
    return out


def _tests(root: pathlib.Path, args: list[str]) -> tuple[int, list[str], str]:
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider",
                        "--tb=line", *args], cwd=root, capture_output=True, text=True)
    lines = [x for x in r.stdout.splitlines() if x.strip()]
    red = [x.split(" ", 1)[1].split(" - ")[0].split("::")[-1]      # a name may hold spaces
           for x in lines if x.startswith(("FAILED ", "ERROR "))]
    return r.returncode, red, lines[-1] if lines else r.stderr[-200:]


def run_group(g: dict, root: pathlib.Path) -> tuple[int, int]:
    """(caught, breaks). Raises when the tests are not green before anything is broken."""
    rc, red, last = _tests(root, g["tests"])
    if rc:
        raise RuntimeError(f"the tests are not green before anything is broken: {red} {last}")
    caught = 0
    for file, label, old, new, expect in g["cases"]:
        p = root / file
        good = p.read_text(encoding="utf-8")
        p.write_text(good.replace(old, new, 1), encoding="utf-8")
        try:
            rc, red, last = _tests(root, g["tests"])
        finally:
            p.write_text(good, encoding="utf-8")
        hit = rc != 0 and any(expect in x for x in red)
        caught += hit
        print(f"  [{'caught' if hit else 'MISSED'}] {label}: {last}", flush=True)
    return caught, len(g["cases"])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--group", action="append", default=[])
    a = ap.parse_args()
    groups = json.loads(DATA.read_text(encoding="utf-8"))
    lost = lost_anchors({k: v for k, v in groups.items() if not a.group or k in a.group})
    for line in lost:
        print("LOST ", line)
    if a.check or not a.group:
        for name, g in groups.items():
            print(f"{len(g['cases']):3d} breaks  {name}")
        print(f"{sum(len(g['cases']) for g in groups.values())} breaks in all, {len(lost)} lost")
        return 1 if lost else 0
    if lost or set(a.group) - set(groups):
        print("nothing was run: a text is missing, or no group has that name", file=sys.stderr)
        return 2
    base = pathlib.Path(tempfile.mkdtemp(prefix="cdsfl_break_"))
    try:
        root = base / REPO.name
        root.mkdir()
        for entry in REPO.iterdir():
            if entry.name not in NOT_COPIED:
                subprocess.run(["cp", "-Rc", str(entry), str(root / entry.name)], check=True)
        # Some tests drive the installed copy of a hook. Here they must drive this copy's.
        for t in (root / "bench" / "tests").glob("test_*.py"):
            text = t.read_text(encoding="utf-8")
            if LIVE_HOOKS in text:
                t.write_text(text.replace(LIVE_HOOKS, COPIED_HOOKS), encoding="utf-8")
        bad = 0
        for name in a.group:
            print(name)
            if groups[name].get("git") == "history":  # the real one, in a repository of its own
                shutil.rmtree(root / ".git", ignore_errors=True)
                subprocess.run(["git", "clone", "-q", "--shared", "--bare", str(REPO),
                                str(root / ".git")], check=True)
                subprocess.run(["git", "config", "core.bare", "false"], cwd=root, check=True)
            elif groups[name].get("git"):        # a repository of its own, with nothing staged
                for args in (["init", "-q"], ["-c", "user.name=x", "-c", "user.email=x@localhost",
                                              "commit", "-q", "--allow-empty", "-m", "x"]):
                    subprocess.run(["git", *args], cwd=root, check=True)
            caught, n = run_group(groups[name], root)
            print(f"  {caught} of {n} caught")
            bad += n - caught
        return 1 if bad else 0
    finally:
        shutil.rmtree(base, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
