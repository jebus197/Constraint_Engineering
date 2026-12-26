# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e3d6c9d06478ef0c2ef55397f1576e33781b7197f548e358f2a682ffd8b8483d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A: every archived answer through 1 reader of findings; the findings of each.

usage: qa_read_the_archive_both_ways.py <code root that holds bench/runner_core.py> <out.json>

The reader is loaded BY FILE PATH under the name `runner_core`, so that which file answered
is not left to sys.path. Each row: seat, phase, [[finding_id, flaw_class, severity,
description, proposed_fix, target_file, falsifier_code], ...], and what the reader said on
stderr about a name it dropped or a JSON list it set aside. Mirrors `read_part` of
experimental_notes/evidence/archive_counts_2026-12-24/archive_counts.py; in 1 process, since
this copy has no .git for its `git archive`.
"""
import contextlib, importlib.util, io, json, os, pathlib, re, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[4]
LOGS = ROOT / "bench" / "logs"
code, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2])
for k in [k for k in os.environ if k.endswith(("_API_KEY", "_TOKEN"))]:
    del os.environ[k]
sys.path[:0] = [str(code), str(code / "bench")]
os.chdir(code)
spec = importlib.util.spec_from_file_location("runner_core", code / "bench" / "runner_core.py")
runner_core = importlib.util.module_from_spec(spec)
sys.modules["runner_core"] = runner_core
spec.loader.exec_module(runner_core)
assert pathlib.Path(runner_core.__file__).resolve() == (code / "bench" / "runner_core.py").resolve()
t0, rows = time.time(), {}
for f in sorted(LOGS.glob("*/r[0-9]*_*.json")):
    try:
        j = json.loads(f.read_text(encoding="utf-8"))
    except ValueError:
        continue
    if not isinstance(j, dict) or not isinstance(j.get("response"), str):
        continue
    seat = str(j.get("model_label", ""))
    phase = int(re.sub(r"\D", "", str(j.get("phase", "0"))) or 0)
    said = io.StringIO()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(said):
        got = runner_core.parse_findings(seat, phase, j["response"])
    rows[str(f.relative_to(LOGS))] = [seat, phase, [
        [g.finding_id, g.flaw_class, g.severity, g.description, g.proposed_fix,
         g.target_file, g.falsifier_code] for g in got],
        [l for l in said.getvalue().splitlines() if "DROPPED" in l or "set aside" in l]]
out.write_text(json.dumps(rows), encoding="utf-8")
print(f"{len(rows)} answers read with {runner_core.__file__} in {time.time() - t0:.1f} s; "
      f"{sum(len(r[2]) for r in rows.values())} findings")
