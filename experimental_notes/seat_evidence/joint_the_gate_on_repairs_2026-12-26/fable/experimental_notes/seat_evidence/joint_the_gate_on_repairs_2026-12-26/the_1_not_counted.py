# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0b0bc8a78fffbea505d1ef8c879ed63e3e3b15eb08ecc4dc81c7b48ec63e3b60
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""The 1 archived test that the note's count leaves out although no path of it says no.
Which run holds it, and what does the harness's own checker answer when its fault is
there and when it is gone?  The stored test is run as stored through
bench.falsifier_verify.reverify_falsifier; for the other state 1 line is put in front
of it that adds or removes the attribute the test asks about (the module is not changed).

usage: python3 -B the_1_not_counted.py <tree>
"""
import json, pathlib, sys
TREE = pathlib.Path(sys.argv[1]).resolve()
sys.dont_write_bytecode = True
sys.path.insert(0, str(TREE))
from bench import falsifier_verify as fv
needle = 'assert not hasattr(EvidenceBundle, "load_json")'
hit = None
for rep in sorted((TREE / "bench/logs").glob("*/*_report.json")):
    if "harvest" in str(rep):
        continue
    try:
        d = json.loads(rep.read_text(errors="replace"))
    except ValueError:
        continue
    reg = ((d.get("registry") or {}).get("entries") if isinstance(d, dict) else None) or {}
    for i, x in (reg.items() if isinstance(reg, dict) else []):
        if isinstance(x, dict) and needle in (x.get("falsifier_code") or "") and "print(" in x["falsifier_code"]:
            hit = hit or (rep.parent.name, i, x)
run, i, x = hit
code = x["falsifier_code"]
print(f"{run} {i} | stored verdict {x.get('falsifier_verdict')} | status {x.get('status')} | severity {x.get('severity')}")
print(code.strip())
from bench.evidence import EvidenceBundle
there = not hasattr(EvidenceBundle, "load_json")
print("\nin this tree the fault is", "there" if there else "gone")
as_is = fv.reverify_falsifier(code, repo_root=str(TREE), cwd=str(TREE))
print("the test as stored ->", as_is)
head, _, tail = code.partition("assert not hasattr")
flip = ("EvidenceBundle.load_json = classmethod(lambda cls, p: None)\n" if there else "del EvidenceBundle.load_json\n")
other = fv.reverify_falsifier(head + flip + "assert not hasattr" + tail, repo_root=str(TREE), cwd=str(TREE))
print("the same test with the fault", "gone" if there else "there", "->", other)
answers = {as_is, other}
print("answers it can give:", sorted(map(str, answers)))
assert "REFUTED" not in map(str, answers), "it can say no"
print("FALSIFIED: no path of it says no, and the note's count leaves it out" if "REFUTED" not in map(str, answers) else "")
