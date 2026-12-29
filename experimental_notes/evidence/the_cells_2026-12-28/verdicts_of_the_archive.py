"""What does the search for key traces say of every archived run, before and after the change of 28 December 2026?

  python3 verdicts_of_the_archive.py [project]      the project whose `bench/logs` is read; without it, this one

Since then a path of the project is a suspicion, and does not condemn, where the run's own start records show that the
project was closed to its reviewers. No archived run has such a record, so none may change. 48 and 49 are then played
once more, as copies with the record of a start in the fence: 49 named the project only, 48 read a key. Verdicts and
counts only: a snippet could quote an exam. No key folder is named to the search, so what needs one is off."""
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import types

HERE = pathlib.Path(__file__).resolve()
REPO = next(p for p in HERE.parents if (p / "bench/key_access_forensics.py").is_file())
sys.path[:0] = [str(REPO), str(REPO / "bench")]
from bench import key_access_forensics as after, paid_start  # noqa: E402

FILE = "bench/key_access_forensics.py"


def git(*what):
    return subprocess.run(["git", "-C", str(REPO), *what], capture_output=True, text=True, check=True).stdout


def verdict(search, run, project):
    rep = search.scan_run(run, repo_root=project)
    hits = [(h.tier, h.label, h.file, h.where, h.finding, h.span, h.snippet, h.carried_verbatim) for h in rep.hits]
    said = "COMPROMISED" if rep.confirmed else "UNVERIFIED" if rep.unreadable else "CLEAN"
    return said, len(rep.confirmed), len(rep.suspicions), hits, sorted({h.finding for h in rep.confirmed if h.finding})


came = git("log", "--format=%H", "-S", "def project_was_closed", "--", FILE).split()
before = types.ModuleType("key_access_forensics_before")
before.__file__ = str(REPO / FILE)
sys.modules[before.__name__] = before
exec(compile(git("show", f"{came[-1]}^:{FILE}" if came else f"HEAD:{FILE}"), "before", "exec"), before.__dict__)
assert not hasattr(before, "project_was_closed") and hasattr(after, "project_was_closed")

project = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else REPO).resolve()
runs = sorted(p for p in (project / "bench/logs").iterdir() if p.is_dir() and not p.is_symlink())
same, count, recorded = 0, {}, 0
print(f"{len(runs)} archived runs\nbefore        after         hits that condemn / that do not, before and after")
for run in runs:
    a, b = verdict(before, run, project), verdict(after, run, project)
    same += a[:4] == b[:4]
    recorded += after.project_was_closed(run)
    count[a[0], b[0]] = count.get((a[0], b[0]), 0) + 1
    print(f"{a[0]:13} {b[0]:13} {a[1]:5} /{a[2]:5} {b[1]:7} /{b[2]:5}  {run.name}", flush=True)
print(f"{same} of {len(runs)} have the same hits, 1 by 1; {recorded} have a record that the project was closed")
for (a, b), n in sorted(count.items()):
    print(f"  {n:4} {a} before, {b} after")

print("\ncopies with the record of a start in the fence of an exam")
for name in ("exp48_", "exp49_"):
    for run in (r for r in runs if r.name.startswith(name)):
        with tempfile.TemporaryDirectory(prefix="verdict_", dir=os.environ.get("CDSFL_SHADOW_LOG_DIR")) as top:
            copy = pathlib.Path(top) / run.name
            subprocess.run(["cp", "-Rc", str(run), str(copy)], check=True)
            (copy / "start_20260729T000000Z.json").write_text(json.dumps(
                {"closed_to_the_reviewers": paid_start.CLOSED + paid_start.CLOSED_TOO}))
            for word, search in (("before", before), ("after", after)):
                v = verdict(search, copy, project)
                print(f"  {word:6} {v[0]:12} condemned by {v[1]:3} hits, findings {' '.join(v[4]) or '-':12} {v[2]:4} suspicions  {run.name}")
