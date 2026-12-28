# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c866b2eca0046af27c17e84f40101adb0134636da93320d771b03eb93d562eba
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Fork Q1, seat `fable`. Does the text of an EXTEND that names a NEW place reach the count by place, the
finer (hierarchical) count, or the count by entry? Executed with the real registry and the real series.
Prints FALSIFIED if any of the 3 series moves, or if the place it named counts as already named afterwards."""
import ast
import os
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
import bench.reference_runner_v3 as R                                       # noqa: E402
from bench.convergence_location import hierarchical_novelty_series          # noqa: E402

R._log = lambda *a, **k: None
CFG = R.RunnerConfig.from_json(str(ROOT / "bench/exp52_configs/52_factorial_cell_A.json"))
SYMS = [f"PH-{n:02d}" for n in range(1, 25)]


def file_one(reg, n, claim, rnd):
    f = R.Finding(finding_id=f"F{n:03d}", model_id="CC2", round_idx=rnd, flaw_class=1, severity=0.9,
                  abstraction_index=0.5, description=f"PH-{claim:02d} is false: the sign is reversed.",
                  proposed_fix="", target_file="", verified=True, origin_type="model")
    cid = reg.register(f, "CC2")
    reg.entries[cid]["falsifier_verdict"] = "CONFIRMED"
    reg.resolve(cid, "CONFIRMED", rnd)
    return cid


def series(reg, r):
    return (R._location_keyed_critical_series(reg, r, frozenset(SYMS)),
            hierarchical_novelty_series(reg.entries, r, SYMS),
            R._settled_novelty_series(reg, r)[1])


reg = R.FindingRegistry()
for n in range(3):
    file_one(reg, n, n + 1, 0)
before = series(reg, 2)
text_before = reg.entries["C0001"]["description"]
reg.add_verdict("C0001", "Codex", "EXTEND", 1, evidence="PH-20 carries the same reversed sign, and PH-21 is derived from it")
R._update_finding_statuses(reg, 1, cfg=CFG)
after = series(reg, 2)
e = reg.entries["C0001"]
print("by place, finer, by entry before the EXTEND:", before)
print("by place, finer, by entry after  the EXTEND:", after)
print("the entry's description is unchanged:", e["description"] == text_before, "| extensions recorded:", e.get("extensions"))
cid = file_one(reg, 3, 20, 2)                                               # now a NEW entry at the place the EXTEND named
later = series(reg, 2)
print(f"then {cid} is filed at PH-20 in round 2: by place {later[0]}, finer {later[1]}, by entry {later[2]}")
moved = before != after
counted_as_new = later[0][2] == 1 and later[1][2] == 1
tree = ast.parse((ROOT / "bench/reference_runner_v3.py").read_text(encoding="utf-8"))
writes = [n.lineno for n in ast.walk(tree) if isinstance(n, (ast.Assign, ast.AugAssign))
          for t in (n.targets if isinstance(n, ast.Assign) else [n.target])
          if isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant) and t.slice.value == "description"]
print(f'writes to [...]["description"] on the runner\'s syntax tree: {len(writes)} {writes}')
if moved or not counted_as_new:
    print("FALSIFIED: the text of an EXTEND reaches a count")
else:
    print("NOT FALSIFIED: the text of an EXTEND reaches no count: all 3 series are unchanged by it, and the place it "
          "named still counts as new when an entry is filed there")
