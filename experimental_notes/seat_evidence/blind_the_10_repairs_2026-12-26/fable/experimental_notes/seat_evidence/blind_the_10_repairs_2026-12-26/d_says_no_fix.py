# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 894573e34d7e861e945013e1e2229a3d63d15173f490c6d5874de76fa965f017
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""D(c): the archived repair texts that `says_there_is_no_fix` takes for "there is none", and
among them those that go on to describe a change all the same. Every distinct unreadable repair
text of every archived register (complete list). Run: python3 <this file>"""
import json, os, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from bench.dm._sk_format import check_sk_format_admissible, says_there_is_no_fix
texts = {}
for f in sorted((ROOT / "bench/logs").glob("*/*_report.json")):
    try:
        entries = json.loads(f.read_text(errors="replace"))["registry"]["entries"]
    except Exception:
        continue
    for cid, e in entries.items():
        fix = isinstance(e, dict) and e.get("proposed_fix")
        if fix and isinstance(fix, str) and fix.strip() and not check_sk_format_admissible(fix)[0]:
            texts.setdefault(fix, (f.parent.name[-30:], cid))
none = {t: w for t, w in texts.items() if says_there_is_no_fix(t)}
DOES = re.compile(r"\b(replace|change\s+`|add\s+(?:a|an|the)\b|insert|rename|remove\s+the|delete\s+the|"
                  r"should\s+(?:be|read|return)|instead)\b|`[^`\n]{3,}`", re.I)
goes_on = {t: w for t, w in none.items() if len(t) > 60 and DOES.search(t)}
print(f"distinct unreadable repair texts: {len(texts)}; read as 'there is none': {len(none)}")
print(f"of those, longer than 60 characters and describing a change: {len(goes_on)}")
for t, w in list(goes_on.items())[:9]:
    print("   ", w, "|", " ".join(t.split())[:230])
