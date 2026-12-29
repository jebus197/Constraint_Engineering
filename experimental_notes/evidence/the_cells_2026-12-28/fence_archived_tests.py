"""Do archived tests of findings get another verdict behind the fence?  python3 fence_archived_tests.py [registers] [tests]

Every distinct test of the archived registers that names a way to start a program is run, and others drawn by lot, up to
[tests] (300). Each runs 4 times in this copy of the project: through `bench/falsifier_verify.py` as it was before the
fence, out of the history, and as it is; with the 5 folders closed that a paid run closes, and with nothing closed, as in
a simulated run. A verdict that differs is run 2 more times and printed with what was refused. Records that a test needs
may be gone, so the 2 forms are compared with each other and not with the record.

Run it in a copy, never in the project itself: a test is strangers' code. [registers] is the folder with the runs,
bench/logs, for a copy whose own are empty.

LEFT OUT, by the words in them: exams, tests that read ~/CDSFL_review_targets, the network, the test runner, the claude
program."""
import collections
import contextlib
import importlib.util
import io
import json
import os
import pathlib
import random
import re
import subprocess
import sys
import time

ROOT = next(p for p in pathlib.Path(__file__).resolve().parents if (p / "bench/falsifier_verify.py").is_file())
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from bench import falsifier_verify as new, paid_start  # noqa: E402

REGISTERS = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "bench/logs")
WANTED = int(sys.argv[2]) if len(sys.argv) > 2 else 300
PROJECT = str(REGISTERS.resolve().parents[1])          # the tests name the project by this path: they get the copy's
NOT_RUN = re.compile(r"[Ee]xam\b|exp5[0-2]|CDSFL_review_targets|Desktop|sealed_|answer_key|planted_false|\.env\b|launcher_core"
                     r"|arc_sequencer|stage_targets|detached_launch|launch_exp|pytest|claude['\" ]"
                     r"|\brequests\b|urllib\.request|\bsocket\b|http\.client|openai|openrouter")
STARTS = re.compile(r"subprocess|Popen|os\.(?:system|popen|exec|spawn|posix_spawn)|pty\.")
CLOSED = os.pathsep.join(str(ROOT / p) for p in paid_start.CLOSED)


def before_the_fence():
    """The module as it stood last without the fence."""
    def git(*a):
        return subprocess.run(["git", "-C", str(ROOT), *a], check=True, capture_output=True, text=True).stdout
    for commit in git("log", "--format=%H", "--", "bench/falsifier_verify.py").split():
        text = git("show", f"{commit}:bench/falsifier_verify.py")
        if "ClosedFolders" not in text:
            break
    spec = importlib.util.spec_from_loader("falsifier_verify_before", loader=None)
    module = importlib.util.module_from_spec(spec)
    module.__file__ = str(ROOT / "bench/falsifier_verify.py")
    sys.modules[spec.name] = module
    exec(compile(text, "falsifier_verify_before.py", "exec"), module.__dict__)
    return module


def tests():
    """Every test of the registers: (its text, the run, the finding)."""
    for f in sorted({p.resolve() for p in REGISTERS.glob("*/*_report.json") if not re.search(r"exam|exp5[0-2]", str(p))}):
        try:
            entries = (json.loads(f.read_text(encoding="utf-8")).get("registry") or {}).get("entries") or {}
        except (ValueError, AttributeError):
            continue
        for key, e in (entries.items() if isinstance(entries, dict) else enumerate(entries)):
            code = (e.get("falsifier_code") or "") if isinstance(e, dict) else ""
            if code.strip():
                yield code.replace(PROJECT, str(ROOT)), f.parent.name, e.get("canonical_id") or key


def verdict(module, code, closed=CLOSED):
    """The verdict, and what was refused."""
    os.environ["CDSFL_SEAT_UNSEEN"] = closed
    n = len(module.INTEGRITY_REJECTIONS)
    with contextlib.redirect_stderr(io.StringIO()):
        v = module.reverify_falsifier(code, repo_root=str(ROOT))
    return v, [x["matched"] for r in module.INTEGRITY_REJECTIONS[n:] for x in r["violations"]]


def show(title, table):
    print(f"\n{title}: before the fence -> now")
    for (a, b), n in sorted(table.items(), key=lambda x: -x[1]):
        print(f"  {n:4}  {a} -> {b}{'' if a == b else '   <- DIFFERS'}")


old, held = before_the_fence(), collections.Counter()
enter = new._panel_sandbox.ClosedFolders.__enter__


def counted(fence):
    enter(fence)
    held[fence.mechanism] += 1
    return fence


new._panel_sandbox.ClosedFolders.__enter__ = counted

found = list(tests())
every = list({t[0]: t for t in reversed(found)}.values())
usable = [t for t in every if not NOT_RUN.search(t[0])]
starts = [t for t in usable if STARTS.search(t[0])]
rest = [t for t in usable if not STARTS.search(t[0])]
random.Random(20261228).shuffle(rest)
chosen = starts + rest[:max(0, WANTED - len(starts))]
print(f"{len(found)} tests in {len({t[1] for t in found})} archived runs, {len(every)} distinct; {len(every) - len(usable)} left out "
      f"by their words; {len(chosen)} run, {len(starts)} of them name a way to start a program")

took, tables, differ = collections.Counter(), collections.defaultdict(collections.Counter), []
for n, (code, run, finding) in enumerate(chosen):
    got = {}
    for closed in (CLOSED, ""):
        for name, module in (("old", old), ("new", new)) if n % 2 else (("new", new), ("old", old)):
            t = time.monotonic()
            got[name, closed] = verdict(module, code, closed)
            took[name, closed] += time.monotonic() - t
        a, b = got["old", closed][0], got["new", closed][0]
        tables[closed, "all"][a, b] += 1
        if code in {t[0] for t in starts}:
            tables[closed, "starts"][a, b] += 1
        if a != b:
            differ.append((code, run, finding, closed, got))

show("THE 5 FOLDERS CLOSED, all tests", tables[CLOSED, "all"])
show("THE 5 FOLDERS CLOSED, the tests that name a way to start a program", tables[CLOSED, "starts"])
show("NOTHING CLOSED, all tests", tables["", "all"])
print("\nwhat held at the starts of the new form:")
for mechanism, n in held.items():
    print(f"  {n:4}  {mechanism}")
print(f"\n{len(differ)} of {2 * len(chosen)} pairs differ; {sum(n for (a, b), n in tables[CLOSED, 'all'].items() if a != 'ERROR')} of "
      f"{len(chosen)} tests came to something other than ERROR with the folders closed.\nTime per test, folders closed: "
      f"{took['old', CLOSED] / len(chosen):.3f} s before, {took['new', CLOSED] / len(chosen):.3f} s now; nothing closed: "
      f"{took['old', ''] / len(chosen):.3f} s before, {took['new', ''] / len(chosen):.3f} s now")
for code, run, finding, closed, got in differ:
    again = [(verdict(old, code, closed)[0], verdict(new, code, closed)[0]) for _ in range(2)]
    print(f"\n--- {run} {finding}, {'folders closed' if closed else 'nothing closed'}: {got['old', closed][0]} -> "
          f"{got['new', closed][0]}; again: {again}\n    refused before: {sorted(set(got['old', closed][1]))[:4]}"
          f"\n    refused now: {sorted(set(got['new', closed][1]))[:4]}")
