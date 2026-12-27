"""Repairs that stood in plain text beside the field marks of their finding, and were lost (pf:104fc2f654a0).

A reviewer may put each field of a finding between marks (<<<CDSFL_FIELD field=... id=...>>>). Some put the name, the severity and the description so,
and wrote the rest as plain text behind them, the repair under a line FIX. The finding was then made of its marks alone, without a repair.
1. Every stored answer with such marks is read by the parser of commit 13831b8f and by the present one: which findings had no repair, and which have 1 now.
2. Each repair found so is tried with the test that its finding ended with, where the reviewed file still stands in the project unchanged.
Run from the project folder; 1 process, about 1 minute. Nothing is written into the project."""
import collections
import contextlib
import hashlib
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from registers import ROOT, answers, registers  # noqa: E402

sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
sys.dont_write_bytecode = True
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.gettempdir())
TARGETS = ("bench/dm/_memory.py", "bench/BUILD_BOT_TEST_BENCH_FIX_SPEC.md", "bench/cdsfl_registry/targets/prose_with_computable_listings.md")
REVIEWED = str(pathlib.Path.home() / "CDSFL_review_targets") + "/"


def load(name, text):
    m = types.ModuleType(name)
    m.__file__ = str(ROOT / "bench/runner_core.py")
    sys.modules[name] = m
    exec(compile(text, m.__file__, "exec"), m.__dict__)
    return m


BEFORE = load("before", subprocess.run(["git", "-C", str(ROOT), "show", "13831b8f:bench/runner_core.py"], capture_output=True, text=True, check=True).stdout)
NOW = load("now", (ROOT / "bench/runner_core.py").read_text())


def repairs(parser, seat, reply):
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        return {f.finding_id: f.proposed_fix or "" for f in parser.parse_findings(seat, 0, reply)}


def tried(code, repair, target, run, small):
    """The trial of 1 repair with 1 test, on a small copy of the program folder."""
    import falsifier_verify
    import fix_efficacy
    for old, new in ((f"{REVIEWED}{run}/{pathlib.Path(target).name}", f"{small}/{target}"), (f"{REVIEWED}{run}", str(pathlib.Path(small, target).parent)), (str(ROOT), str(small))):
        code = code.replace(old, new)
    falsifier_verify.set_falsifier_target(f"{small}/{target}", target)
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        return fix_efficacy.probe({"falsifier_code": code, "proposed_fix": repair}, target, repo_root=small, timeout=20).outcome


if __name__ == "__main__":
    read = without = 0
    found, other = [], []
    for path in map(pathlib.Path, answers()):
        d = json.loads(path.read_text(errors="replace"))
        reply, seat = d.get("response") or "", d.get("model_label")
        if "<<<CDSFL_FIELD" not in reply:
            continue
        before, now = repairs(BEFORE, seat, reply), repairs(NOW, seat, reply)
        read += len(now)
        for name, repair in now.items():
            if name in before and not before[name].strip():
                without += 1
                if repair.strip():
                    found.append((path.parent.name, path.name.split("_")[0], name, repair))
            elif name in before and "<<<<" not in before[name] and "<<<<" in repair:
                other.append((path.parent.name, name))
    print(f"{read} findings in answers with field marks; {without} had no repair, {len(found)} of these have 1 now; words before and blocks now: {len(other)}")
    small = pathlib.Path(tempfile.mkdtemp(prefix="beside_marks_")).resolve() / ROOT.name
    shutil.copytree(ROOT / "bench", small / "bench", ignore=lambda d, names: {n for n in names if n == "__pycache__" or (d == str(ROOT / "bench") and n in ("logs", "logs_quarantine", "results", "tests"))})
    sha = {hashlib.sha256((ROOT / t).read_bytes()).hexdigest(): t for t in TARGETS}
    said = collections.Counter()
    for f, d, entries in registers():
        target = next((sha[h] for h in (d.get("target_hashes") or {}).values() if h in sha), None)
        for run, rnd, name, repair in found:
            if run != f.parent.name:
                continue
            for cid, e in entries.items():
                if name in (e.get("source_aliases") or []) and int(rnd[1:]) in {o.get("round") for o in e.get("occasions") or [{"round": e.get("open_since_round")}]}:
                    outcome = tried(e["falsifier_code"], repair, target, run, small) if target and e.get("falsifier_code") else "no test, or the file has changed"
                    said[outcome] += 1
                    print(f"  {run[:44]:44s} {rnd} {name:24s} {cid} {e.get('status'):10s} stored repair {len(e.get('proposed_fix') or ''):5d} characters, found {len(repair):5d}: {outcome}")
    shutil.rmtree(small.parent)
    print(dict(said.most_common()))
