# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a5c8d319884aa7a45a0fe44ee67ecd7432c90c6cdbd94a0ac52bc1a29ab499e9
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D, step 3, route 1: 1 wrong repeat and the count of new faults that the state gate reads.

The real `_corroborated_novelty_series` and `try_the_links` of `bench/reference_runner_v3.py`, on a made-up
registry of 2 findings of 1 round that accuse 2 DIFFERENT claims of a document. No run is started.

Run from the project: python3 -B <this file>
"""
import os, pathlib, sys, tempfile, types

os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import reference_runner_v3 as RR                                # the file under review


def registry(linked):
    def entry(cid, text):
        return {"canonical_id": cid, "open_since_round": 1, "status": "OPEN", "severity": 0.8, "description": text,
                "falsifier_verdict": "CONFIRMED", "occasions": [],
                "proposed_fix": "Replace the sentence of the claim by the corrected one."}
    entries = {"C0001": entry("C0001", "ZZ-01 is wrong: the units do not agree"),
               "C0002": entry("C0002", "ZZ-05 is wrong: the units do not agree")}
    if linked:      # what `registry.record_codiscovery` writes when nk_cell_v2 calls C0002's finding a repeat of C0001's
        entries["C0001"]["occasions"].append({"via": "codiscovery", "from_canonical": "C0002", "similarity": 0.52, "round": 1})
    return types.SimpleNamespace(entries=entries)


apart, joined = registry(False), registry(True)
print("a repair written as prose can be put under the other's test:",
      RR.check_sk_format_admissible(joined.entries["C0001"]["proposed_fix"])[0])
tried = RR.try_the_links(joined, "AA-01-REF-01.md")
print("try_the_links on the wrong repeat:", tried or "no link tried", "| occasion:", joined.entries["C0001"]["occasions"][0])
new_apart = RR._corroborated_novelty_series(apart, 1)[0]
new_joined = RR._corroborated_novelty_series(joined, 1)[0]
print("new faults per round, the 2 findings not called a repeat:", new_apart)
print("new faults per round, 1 of them called a repeat of the other:", new_joined)
if new_apart[1] == 2 and new_joined[1] == 1 and not tried:
    print("FALSIFIED: 2 findings that accuse 2 different claims count as 1 new fault, and no test is asked")
