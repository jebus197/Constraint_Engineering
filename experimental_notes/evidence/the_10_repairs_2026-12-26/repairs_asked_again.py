"""Repairs that could not be read: which of them were none on purpose, and what came back when one was asked for again (repair 6).

1. The registers at the end of the archived runs: repair texts that the format check refuses, and how many of those say that there is no repair.
2. The orchestrator run: its first round left 2 such texts, C0011 and C0016; what `take_repairs_sent_again` stores from the replies of the round after it.
Run from the project folder; a few seconds. Nothing is written into the project."""
import collections
import contextlib
import io
import json
import os
import pathlib
import sys
import tempfile
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from registers import ROOT, registers  # noqa: E402

sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
sys.dont_write_bytecode = True
os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.gettempdir()
quiet = io.StringIO()
with contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
    from bench.dm._sk_format import check_sk_format_admissible, says_there_is_no_fix
    from bench.reference_runner_v3 import take_repairs_sent_again

seen, purpose = collections.Counter(), collections.Counter()
for _, _, entries in registers():
    for e in entries.values():
        text = e.get("proposed_fix") or ""
        if text.strip():
            seen["texts"] += 1
            with contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
                readable = check_sk_format_admissible(text)[0]
            if not readable:
                seen["unreadable"] += 1
                if says_there_is_no_fix(text):
                    seen["none on purpose"] += 1
                    purpose[" ".join(text.split())[:28]] += 1
print(dict(seen))
print("the commonest:", purpose.most_common(5))

run = ROOT / "bench/logs/orchestrator_sim_20261225T234012Z"
entries = json.loads((run / "b20_memory_report.json").read_text())["registry"]["entries"]
replies = {}
for f in sorted(run.glob("r1_*.json")):
    d = json.loads(f.read_text(errors="replace"))
    replies[d["model_label"]] = d["response"]
# Their status is set back: at the end of the run both were settled, in round 1 neither was.
register = types.SimpleNamespace(entries={c: {**entries[c], "status": "OPEN"} for c in ("C0011", "C0016")})
for c, e in register.entries.items():
    print(c, "had:", " ".join(e["proposed_fix"].split())[:90])
print("taken over:", take_repairs_sent_again(register, replies, ["C0011", "C0016"], 1))
for c, e in register.entries.items():
    print(c, "has:", e.get("proposed_fix_sent_again"), e["proposed_fix"].count("<<<<"), "block(s),", len(e["proposed_fix"]), "characters")
