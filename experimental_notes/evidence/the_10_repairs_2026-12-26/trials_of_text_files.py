"""Does the trial of a repair show the test the version under trial? (found while repair 1 was tried on the archive)

A test may open the reviewed text by a short path or by its bare name. The ordinary check lays the text out under both names in the folder where the
test runs, and the trial of a repair did the same with the ORIGINAL text, so such a test never saw the repair. Every proven finding with a repair in
blocks, of the runs whose reviewed file still stands unchanged, is tried with the probe of commit 13831b8f and with the present one, each in 3 views:
the test runs in a folder of its own (as it was); in the trial's own copy of the project; there, with a text under its bare name as well (as it is).
Run from the project folder, `text` or `code` behind it (and `--count` for the number of findings alone); 4 processes. Nothing is written into the project. The copies hold only what such tests need."""
import collections
import contextlib
import functools
import hashlib
import io
import multiprocessing
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from registers import ROOT, registers  # noqa: E402

sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
sys.dont_write_bytecode = True
os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.gettempdir()
TARGETS = ("bench/dm/_memory.py", "bench/BUILD_BOT_TEST_BENCH_FIX_SPEC.md", "bench/cdsfl_registry/targets/prose_with_computable_listings.md")
ALSO_READ = tuple(f"bench/{n}.py" for n in ("report", "run_benchmark", "evaluate", "run_round_robin", "run_experiment"))     # by tests of the 2 texts
REVIEWED = str(pathlib.Path.home() / "CDSFL_review_targets") + "/"
VIEWS = ("own folder", "in the copy", "in the copy, both names")


def load(name, text):
    m = types.ModuleType(name)
    m.__file__ = str(ROOT / "bench/fix_efficacy.py")
    sys.modules[name] = m
    exec(compile(text, m.__file__, "exec"), m.__dict__)
    return m


PROBES = {"probe as it was": load("before", subprocess.run(["git", "-C", str(ROOT), "show", "13831b8f:bench/fix_efficacy.py"], capture_output=True, text=True, check=True).stdout),
          "probe as it is": load("now", (ROOT / "bench/fix_efficacy.py").read_text())}


@functools.cache
def verdict(view, target_rel, content, code, root, timeout):
    from falsifier_verify import reverify_falsifier
    from reference_runner_v3 import _build_discrimination_overlay, _retarget_falsifier
    copy = _build_discrimination_overlay(root, target_rel, content)
    try:
        if view == VIEWS[2] and not target_rel.endswith(".py"):
            (copy / pathlib.Path(target_rel).name).write_text(content)
        code, n = _retarget_falsifier(code, root, copy)
        return reverify_falsifier(code, repo_root=str(copy), timeout=timeout, cwd=None if view == VIEWS[0] else str(copy)), n
    finally:
        shutil.rmtree(copy, ignore_errors=True)


def tried(job):
    import falsifier_verify
    run, cid, code, fix, target, named, small = job
    for old, new in ((f"{REVIEWED}{run}/{pathlib.Path(target).name}", f"{small}/{target}"), (f"{REVIEWED}{run}", str(pathlib.Path(small, target).parent)),
                     (f"{ROOT}/{named}", f"{small}/{target}"), (str(ROOT), small)):
        code = code.replace(old, new)
    falsifier_verify.set_falsifier_target(f"{small}/{target}", target)
    said = {}
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        for view in VIEWS if target.endswith(".md") else VIEWS[::2]:
            for name, module in PROBES.items():
                module._overlay_verdict = functools.partial(verdict, view)
                said[f"{name}, {view}"] = module.probe({"falsifier_code": code, "proposed_fix": fix}, target, repo_root=pathlib.Path(small), timeout=20).outcome
    verdict.cache_clear()
    return run, cid, said


if __name__ == "__main__":
    kind = {"text": ".md", "code": ".py"}[sys.argv[1]]
    sha = {hashlib.sha256((ROOT / t).read_bytes()).hexdigest(): t for t in TARGETS if t.endswith(kind)}
    small = pathlib.Path(tempfile.mkdtemp(prefix="text_trials_")) / ROOT.name
    if kind == ".md":
        for t in (*sha.values(), *ALSO_READ):
            (small / t).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / t, small / t)
    else:
        shutil.copytree(ROOT / "bench", small / "bench", ignore=lambda d, names: {n for n in names if n == "__pycache__" or (d == str(ROOT / "bench") and (n in ("logs", "logs_quarantine", "results", "tests") or not (n.endswith(".py") or (ROOT / "bench" / n).is_dir()) or n.startswith(("run_", "launch_", "analyse_", "exp"))))})
    jobs = []
    for f, d, entries in registers():
        target = next((sha[h] for h in (d.get("target_hashes") or {}).values() if h in sha), None)
        if target:
            jobs += [(f.parent.name, c, e["falsifier_code"], e["proposed_fix"], target, d["target_file"], str(small)) for c, e in entries.items()
                     if e.get("falsifier_code") and "<<<<" in (e.get("proposed_fix") or "") and e.get("falsifier_verdict") == "CONFIRMED"]
    print(f"{len(jobs)} proven findings with a repair in blocks, in {len({j[0] for j in jobs})} runs on {'a text' if kind == '.md' else 'code'}")
    sys.stdout.flush()
    if "--count" in sys.argv:
        sys.exit(shutil.rmtree(small.parent))
    with multiprocessing.Pool(4) as pool:
        rows = pool.map(tried, jobs, chunksize=1)
    shutil.rmtree(small.parent)
    ways = list(rows[0][2])
    for way in ways:
        n = collections.Counter(r[2][way] for r in rows)
        print(f"{way:42s} answers {n['FIX_CURES_ITS_OWN_FALSIFIER'] + n['FIX_DOES_NOT_CURE_ITS_OWN_FALSIFIER']:3d}", dict(n.most_common()))
    print("changed from the first way to the last:", *(f"\n   {n:3d}  {x} -> {y}" for (x, y), n in collections.Counter((r[2][ways[0]], r[2][ways[-1]]) for r in rows if r[2][ways[0]] != r[2][ways[-1]]).most_common()))
