"""Findings filed as repeats of an earlier one because their wording is alike: what do their own tests say (repair 1)?

For every link of the runs since 29 September 2026 (from then on a link takes its later finding out of the count of new faults) whose reviewed file
still stands in the project as it was: where both findings are proven by a test, the harness's own `fix_efficacy.probe_pair` puts the repair of each
under the test of the other. DIFFERENT means that each repair silences its own test and leaves the other's saying that the fault is there.
Then the count of new faults per round, by the harness's own function, before and after it has read these verdicts.
Repairs are taken whole, as repair 6 of this batch stores them. Run from the project folder; 4 processes. Nothing is written into the project."""
import collections
import contextlib
import copy
import hashlib
import io
import json
import multiprocessing
import pathlib
import re
import shutil
import sys
import tempfile
import time
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from repair_blocks import REVIEWED, ROOT, TARGETS, read  # noqa: E402


def tried(job):
    """The 2 findings of 1 link, each one's repair under the other's test."""
    import fix_efficacy
    run, target, named, small, a, b = job
    pair = []
    for e in (a, b):
        code = e["falsifier_code"]
        for old, new in ((f"{REVIEWED}{run}/{pathlib.Path(target).name}", f"{small}/{target}"), (f"{REVIEWED}{run}", str(pathlib.Path(small, target).parent)),
                         (f"{ROOT}/{named}", f"{small}/{target}"), (str(ROOT), small)):
            code = code.replace(old, new)
        pair.append({"falsifier_code": code, "proposed_fix": e["proposed_fix"]})
    began = time.monotonic()
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        r = fix_efficacy.probe_pair(*pair, target, repo_root=pathlib.Path(small), timeout=20)
    return r.outcome, r.detail, time.monotonic() - began


if __name__ == "__main__":
    import reference_runner_v3 as harness
    sha = {hashlib.sha256((ROOT / t).read_bytes()).hexdigest(): t for t in TARGETS}
    small = pathlib.Path(tempfile.mkdtemp(prefix="links_")) / ROOT.name
    shutil.copytree(ROOT / "bench", small / "bench", ignore=lambda d, names: {n for n in names if n == "__pycache__" or (d == str(ROOT / "bench") and n in ("logs", "logs_quarantine", "results", "tests"))})
    runs, jobs = {}, []
    for f in sorted({f.resolve() for f in (ROOT / "bench/logs").glob("*/*_report.json")}):
        try:
            d = json.loads(f.read_text(errors="replace"))
            entries = d["registry"]["entries"]
        except (ValueError, KeyError, TypeError):
            continue
        links = [(o["round"], o["from_canonical"], c, o) for c, e in entries.items() for o in e.get("occasions") or []
                 if o.get("via") == "codiscovery" and o.get("from_canonical") in entries and o["from_canonical"] != c]
        if not links:
            continue
        run = f.parent.name
        target = next((sha[h] for h in (d.get("target_hashes") or {}).values() if h in sha), None)
        runs[run] = (d, entries, links, target)
        if target:
            whole = {(r[1][:5000]): r[2] for p in sorted(f.parent.glob("r*_*.json")) for r in read(str(p))}
            for e in entries.values():
                e["proposed_fix"] = whole.get(e.get("proposed_fix") or "", e.get("proposed_fix") or "")
            for link in links:
                pair = [entries[link[1]], entries[link[2]]]
                if all(e.get("falsifier_verdict") == "CONFIRMED" and e.get("falsifier_code") for e in pair):
                    jobs.append((run, link, (run, target, d["target_file"], str(small), *({k: e[k] for k in ("falsifier_code", "proposed_fix")} for e in pair))))
    print(f"{len(runs)} runs with such links, {sum(len(r[2]) for r in runs.values())} links; the reviewed file still stands for {sum(bool(r[3]) for r in runs.values())} runs with "
          f"{sum(len(r[2]) for r in runs.values() if r[3])} links, both findings proven by a test: {len(jobs)}")
    sys.stdout.flush()
    with multiprocessing.Pool(4) as pool:
        verdicts = pool.map(tried, [j[2] for j in jobs], chunksize=1)
    shutil.rmtree(small.parent)
    per_run = collections.defaultdict(collections.Counter)
    for (run, link, _), (outcome, detail, took) in zip(jobs, verdicts):
        per_run[run][outcome] += 1
        link[3]["tried"] = {"outcome": outcome, "detail": detail}
        if outcome == "DIFFERENT":
            print(f"   {run[:40]} round {link[0]}: {link[1]} was filed as a repeat of {link[2]} (likeness {link[3]['similarity']:.2f}); their tests say 2 faults")
    why = collections.Counter(re.sub(r"\s+", " ", detail) for outcome, detail, _ in verdicts if outcome not in ("SAME", "DIFFERENT"))
    print("why the others give no answer (the repair of each under its own test and under the other's):", *(f"\n   {n:3d}  {w[:170]}" for w, n in why.most_common(12)))
    print("verdicts:", dict(sum(per_run.values(), collections.Counter())), f"| {sum(v[2] for v in verdicts) / max(1, len(verdicts)):.1f} s per link")
    for run, (d, entries, links, target) in runs.items():
        if not per_run[run]:
            continue
        last = max(e.get("open_since_round") or 0 for e in entries.values())
        untried = copy.deepcopy(entries)
        for e in untried.values():
            for o in e.get("occasions") or []:
                o.pop("tried", None)
        a, b = (harness._corroborated_novelty_series(types.SimpleNamespace(entries=x), last)[0] for x in (untried, entries))
        print(f"{run[:46]}: {len(links)} links, {dict(per_run[run])}\n     new faults per round before {a}, after {b}; the run itself counted {d.get('rho_novelty_counts')}")
