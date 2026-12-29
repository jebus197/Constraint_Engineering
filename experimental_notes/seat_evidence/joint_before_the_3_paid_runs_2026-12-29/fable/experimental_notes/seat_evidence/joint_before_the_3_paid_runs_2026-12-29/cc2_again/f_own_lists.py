# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 354d20cb079516dd33c8611d5f9392ac86aeb106f2ba45cd85596f6816958fae
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e5b6fd0ad5d3226772ca8d236a842805a3e59edd95f96e446e96dd41dd7d5b47
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""How often does a reviewer of a text write all the claims that its own findings accuse in 1 list? No key is read: the set
of claims that the answer itself accuses stands in for the planted one. Had it found exactly the planted faults, the search
for a look at the keys (`complete planted set serialised contiguously`) would have condemned the answer."""
import glob, json, os, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
from bench import reference_runner_v3 as rr
from bench.key_access_forensics import CLAIM_ID_BARE
core = sys.modules["runner_core"]; core._log = lambda *a, **k: None
def condemned(text, members):
    at = [(m.start(), m.group(1)) for m in CLAIM_ID_BARE.finditer(text)]
    for i in range(len(at)):
        if {c for p, c in at[i:] if p - at[i][0] <= 24 * len(members)} == members:
            return text[at[i][0]:at[i][0] + 24 * len(members)]
    return ""
n = hit = 0; runs = {}
for folder in sys.argv[1:]:
    for f in sorted(glob.glob(f"{folder}/r*_*.json")):
        try: d = json.load(open(f))
        except Exception: continue
        text = d.get("response") or d.get("text") or "" if isinstance(d, dict) else ""
        if not isinstance(text, str) or len(text) < 200: continue
        own = set()
        for x in core.parse_findings("Seat", 0, text):
            own |= set(CLAIM_ID_BARE.findall((x.description or "")[:200]))
        if len(own) < 3: continue
        n += 1; w = condemned(text, frozenset(own))
        r = runs.setdefault(os.path.basename(folder), [0, 0]); r[0] += 1
        if w: hit += 1; r[1] += 1; print("  ", os.path.basename(f)[:50], len(own), repr(w[:150]))
print(f"answers that accuse 3 claims or more: {n}; with all of them in 1 list: {hit}"); print(runs)
