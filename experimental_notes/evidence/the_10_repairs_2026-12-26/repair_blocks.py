"""What was lost with the later blocks of a repair, and what keeping them changes (repair 6).

1. Every stored answer is read by the parser of commit 13831b8f and by the present one: how many findings wrote their repair in several blocks.
2. In the reports of the runs since September 2026: how the trials went (does the repair silence its finding's own test?) where only the 1st block of
   several was stored, and where the stored repair was all there was.
3. Where the reviewed file still stands in the project unchanged, the trial is run again with the 1st block and with the whole repair.
   Those trials run on a small copy of the program folder, because the trial copies its root 3 times.
Run from the project folder; 4 processes. Nothing is written into the project."""
import collections
import contextlib
import hashlib
import io
import json
import multiprocessing
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import types

import mpmath as mp
from scipy.stats import binomtest, fisher_exact

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from registers import ROOT, answers, registers  # noqa: E402

sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
sys.dont_write_bytecode = True
os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.gettempdir()
TARGETS = ("bench/dm/_memory.py", "bench/BUILD_BOT_TEST_BENCH_FIX_SPEC.md", "bench/cdsfl_registry/targets/prose_with_computable_listings.md")
REVIEWED = str(pathlib.Path.home() / "CDSFL_review_targets") + "/"
LATER = re.compile(r"_2026(?:09|1[012])|2026(?:09|1[012])\d\dT")


def load(name, text):
    m = types.ModuleType(name)
    m.__file__ = str(ROOT / "bench/runner_core.py")
    sys.modules[name] = m
    exec(compile(text, m.__file__, "exec"), m.__dict__)
    return m


BEFORE = load("before", subprocess.run(["git", "-C", str(ROOT), "show", "13831b8f:bench/runner_core.py"], capture_output=True, text=True, check=True).stdout)
NOW = load("now", (ROOT / "bench/runner_core.py").read_text())


def read(path):
    """The findings of 1 answer with a repair in blocks: (run, repair as it was stored, whole repair, blocks written)."""
    try:
        d = json.loads(pathlib.Path(path).read_text(errors="replace"))
        reply, seat = d["response"], d["model_label"]
    except (ValueError, KeyError, TypeError):
        return []
    if not reply or "<<<<" not in reply:
        return []
    said = io.StringIO()
    with contextlib.redirect_stderr(said), contextlib.redirect_stdout(said):
        b = {f.finding_id: f.proposed_fix for f in NOW.parse_findings(seat, 0, reply)}
        a = b if reply.count("<<<<") == 1 else {f.finding_id: f.proposed_fix for f in BEFORE.parse_findings(seat, 0, reply)}
    out = {i: re.search(rf"repair of {re.escape(i.removeprefix(seat + '_'))} \[.*?\]: (\d+) blocks", said.getvalue()) for i in b}
    return [(pathlib.Path(path).parent.name, a.get(i, ""), b[i], b[i].count("<<<<"), int(m.group(1)) if (m := out[i]) else b[i].count("<<<<")) for i in b if "<<<<" in b[i]]


def share(k, n):
    """k of n with its Wilson interval at 95 per cent; SciPy, and by hand with mpmath."""
    a = binomtest(k, n).proportion_ci(method="wilson")
    z, p = mp.sqrt(2) * mp.erfinv(mp.mpf("0.95")), mp.mpf(k) / n
    m, h = (p + z**2 / (2 * n)) / (1 + z**2 / n), z / (1 + z**2 / n) * mp.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))
    assert abs(a.low - float(m - h)) < 1e-9 and abs(a.high - float(m + h)) < 1e-9
    return f"{k} of {n} = {k / n:.3f}, Wilson [{a.low:.3f}, {a.high:.3f}]"


def tried(job):
    """The trial of 1 finding with 2 versions of its repair."""
    import fix_efficacy
    run, cid, code, target, texts, small = job
    for old, new in ((f"{REVIEWED}{run}/{pathlib.Path(target).name}", f"{small}/{target}"), (f"{REVIEWED}{run}", str(pathlib.Path(small, target).parent)), (str(ROOT), small)):
        code = code.replace(old, new)
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        return run, cid, [fix_efficacy.probe({"falsifier_code": code, "proposed_fix": t}, target, repo_root=pathlib.Path(small), timeout=20).outcome for t in texts]


if __name__ == "__main__":
    files = answers()
    with multiprocessing.Pool(4) as pool:
        found = [f for part in pool.imap_unordered(read, files, chunksize=16) for f in part]
    print(f"{len(files)} stored answers, {len(found)} findings with a repair in blocks; several written: {sum(f[4] > 1 for f in found)}, more than the 1st kept now: {sum(f[3] > 1 for f in found)}")
    sys.stdout.flush()
    whole = {(run, a[:5000]): b for run, a, b, n, _ in found if n > 1 and a != b and LATER.search(run)}
    sha = {hashlib.sha256((ROOT / t).read_bytes()).hexdigest(): t for t in TARGETS}
    trials, jobs, seen = collections.Counter(), [], set()
    for f, d, entries in registers():
        run = f.parent.name
        if not LATER.search(run):
            continue
        target = next((sha[h] for h in (d.get("target_hashes") or {}).values() if h in sha), None)
        for cid, e in entries.items():
            fix = e.get("proposed_fix") or ""
            if "<<<<" not in fix:
                continue
            more = whole.get((run, fix))
            trials["1st of several" if more else "all there was", (e.get("fix_efficacy") or {}).get("outcome")] += 1
            code = e.get("falsifier_code") or ""
            if more and target and code and (fix, code) not in seen:
                seen.add((fix, code))
                jobs.append((run, cid, code, target, (fix, more)))
    small = pathlib.Path(tempfile.mkdtemp(prefix="repair_blocks_")) / ROOT.name
    shutil.copytree(ROOT / "bench", small / "bench", ignore=lambda d, names: {n for n in names if n == "__pycache__" or (d == str(ROOT / "bench") and n in ("logs", "logs_quarantine", "results", "tests"))})
    table = []
    for kind in ("1st of several", "all there was"):
        cured, not_cured = (trials[kind, o] for o in ("FIX_CURES_ITS_OWN_FALSIFIER", "FIX_DOES_NOT_CURE_ITS_OWN_FALSIFIER"))
        table.append([not_cured, cured])
        print(f"since September, stored repair = {kind}: {sum(v for k, v in trials.items() if k[0] == kind)} entries; does not cure {share(not_cured, cured + not_cured)}")
    print(f"the difference between the 2, by Fisher's exact test: p = {fisher_exact(table)[1]:.2e}")
    sys.stdout.flush()
    with multiprocessing.Pool(4) as pool:
        again = pool.map(tried, [(*j, str(small)) for j in jobs], chunksize=1)
    shutil.rmtree(small.parent)
    print(f"tried again on the unchanged file: {len(again)} findings (1st block -> whole repair)")
    for k, v in collections.Counter(tuple(o) for _, _, o in again).most_common():
        print(f"  {v:3d}  {k[0]} -> {k[1]}")
    for run, cid, o in again:
        if o[0] != o[1]:
            print(f"     {run[:46]} {cid}: {o[0]} -> {o[1]}")
