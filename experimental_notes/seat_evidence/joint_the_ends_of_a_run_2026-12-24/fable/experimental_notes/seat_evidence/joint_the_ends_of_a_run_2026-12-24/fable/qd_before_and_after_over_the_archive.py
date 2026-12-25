# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d7ec5f235377f645d54f13bea456c97aa9993c4f94f4e7cc65213ce4921a0bdd
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# MATERIAL-IMPACT: DIRECTED
"""Question D, the check on the repair: every archived answer, of real and of stand-in seats,
read by the reader as dispatched and by the repaired one.

usage: python3 -B qd_before_and_after_over_the_archive.py <reader before> [<reader after>]
       from the project folder; the reader after is bench/runner_core.py unless given.

The repair lies wholly inside `_apply_field_envelopes`, behind its first line, which returns the
findings untouched when the answer holds no field envelope. So an answer without the marker
cannot be read differently, and only the answers that hold it are read twice. Both figures are
printed. The names that are gone must be exactly the declarations of convergence, and none new.
"""
import contextlib, importlib.machinery, importlib.util, io, json, os, pathlib, re, sys

REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())
LOGS = REPO / "bench" / "logs"
for k in [k for k in os.environ if k.endswith(("_API_KEY", "_TOKEN"))]:
    del os.environ[k]
sys.path[:0] = [str(REPO), str(REPO / "bench")]


def reader(path, name):
    loader = importlib.machinery.SourceFileLoader(name, str(pathlib.Path(path).resolve()))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    sys.modules[loader.name] = module
    loader.exec_module(module)                 # the REAL reader, nothing retyped
    return module


BEFORE = reader(sys.argv[1], "runner_core_before")
AFTER = reader(sys.argv[2] if len(sys.argv) > 2 else REPO / "bench/runner_core.py", "runner_core_after")


def read(module, seat, phase, answer):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        got = module.parse_findings(seat, phase, answer)
    return {g.finding_id: (g.flaw_class, g.severity, g.description, g.proposed_fix, g.target_file,
                           g.falsifier_code, g.verified) for g in got}, len(got)


n = dict.fromkeys(("answers", "with an envelope", "findings before", "findings after"), 0)
gone, new, other = [], [], []
for f in sorted(LOGS.glob("*/r[0-9]*_*.json")):
    try:
        j = json.loads(f.read_text(encoding="utf-8"))
    except ValueError:
        continue
    if not isinstance(j, dict) or not isinstance(j.get("response"), str):
        continue
    n["answers"] += 1
    # the marker as the reader itself normalises and tests it
    if AFTER.FIELD_BEGIN_PREFIX not in AFTER._normalise_field_labels(j["response"]) \
            and BEFORE.FIELD_BEGIN_PREFIX not in BEFORE._normalise_field_labels(j["response"]):
        continue
    n["with an envelope"] += 1
    seat = str(j.get("model_label", ""))
    phase = int(re.sub(r"\D", "", str(j.get("phase", "0"))) or 0)
    a, ka = read(BEFORE, seat, phase, j["response"])
    b, kb = read(AFTER, seat, phase, j["response"])
    n["findings before"] += ka
    n["findings after"] += kb
    where = str(f.relative_to(LOGS))
    gone += [(where, k, a[k][1], a[k][2][:60]) for k in a if k not in b]
    new += [(where, k, b[k][1], b[k][2][:60]) for k in b if k not in a]
    other += [(where, k) for k in a if k in b and a[k] != b[k]]
for k, v in n.items():
    print(f"{v:6d}  {k}")
print(f"{len(gone):6d}  names that are gone")
for row in gone:
    print("        ", row)
print(f"{len(new):6d}  names that are new")
for row in new:
    print("        ", row)
print(f"{len(other):6d}  same name, now with other content")
for row in other:
    print("        ", row)
