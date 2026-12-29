# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8c98d29401e8be31de6d5fbdef84bc572239a65d1e463adeb0eae6e4f8726660
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b91cc5b75ede10cfd7b9fa5429dbfbae90e07d3d2b9ab217d047aa700b7b4bfa
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Findings of the text runs in the archive that the scorer takes for an accusation of a 2nd claim ONLY by a neutral verb
behind its name (gives, states, uses, ...). No key is read. usage: folders of runs."""
import glob, json, os, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from bench import score_exam as s
NEUTRAL = re.compile(r"^\W{0,3}(?:claims|asserts|states|gives|reports|quotes|uses|applies|derives|computes|labels|treats)\b", re.I)
n = more = 0
for folder in sys.argv[1:]:
    for rep in glob.glob(f"{folder}/*_report.json"):
        for cid, e in json.load(open(rep)).get("registry", {}).get("entries", {}).items():
            t = s._normalise(e.get("description") or "")
            m = re.search(r"\b([A-Z]{2})-\d{2}\b(?!-REF)", t)
            if not m: continue
            n += 1; prefix = m.group(1); accused, cited, seen = s.claim_mentions(t, prefix)
            first = m.group(0); others = accused - {first}
            for c in sorted(others):
                hard = soft = False; where = ""
                for x in re.finditer(rf"\b{c}\b(?!-REF)", t):
                    after = t[x.end():x.end() + 40]
                    if s._ACCUSATION_BEFORE.search(t[max(0, x.start() - 60):x.start()]): hard = True
                    elif NEUTRAL.match(after): soft = True; where = t[max(0, x.start() - 100):x.end() + 110].replace("\n", " ")
                    elif s._ACCUSATION_AFTER.match(after): hard = True
                if soft and not hard:
                    more += 1; print(f"{os.path.basename(rep)[:14]} {cid} {e.get('falsifier_verdict')} 1st {first}, also {c}: ...{where}...")
print(f"findings that name a claim: {n}; a 2nd claim accused by a neutral verb alone: {more}")
