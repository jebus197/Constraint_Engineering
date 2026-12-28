# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f5067765b15a83086306f4327cf1d6182c9382ed0490ba49402b80de4077274e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable: append 2 breaks to the last group of the breaks record, by text, so nothing else moves."""
import json, pathlib
REPO = pathlib.Path(__file__).resolve().parents[3]
d = REPO / "experimental_notes" / "data" / "deliberate_breaks_2026-12-23.json"
t = d.read_text(encoding="utf-8")
end = "\n    ]\n  }\n}\n"
assert t.endswith(end), repr(t[-60:])
NL = "\n"
rows = [
    ["bench/falsifier_verify.py", "the closed list does not reach the reviewers' own code",
     '        "unseen": _realpaths(os.environ.get("CDSFL_SEAT_UNSEEN", "").split(os.pathsep)),' + NL,
     '        "unseen": [],' + NL,
     "test_a_paid_start_has_what_the_simulated_runs_taught"],
    ["bench/arc_sequencer.sh", "the chain goes on after a leg that did not converge",
     "[ $RC -eq 0 ] || halt", "[ $RC -ge 0 ] || halt",
     "test_a_leg_that_ends_with_another_code_stops_the_chain"],
]
if "the closed list does not reach the reviewers' own code" not in t:
    text = "".join(",\n      [\n" + ",\n".join("        " + json.dumps(c, ensure_ascii=False) for c in r) + "\n      ]"
                   for r in rows)
    d.write_text(t[:-len(end)] + text + end, encoding="utf-8")
g = json.loads(d.read_text(encoding="utf-8"))["the start of a paid run has what the simulated runs taught"]
print(len(g["cases"]), "cases in the group; last 2:", [c[1] for c in g["cases"][-2:]])
