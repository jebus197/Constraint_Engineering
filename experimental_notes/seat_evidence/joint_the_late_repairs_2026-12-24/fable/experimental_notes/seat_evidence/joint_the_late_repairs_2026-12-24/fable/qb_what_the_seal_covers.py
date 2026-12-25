# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 68419183aed04bb7e0001da6a32ae36ff313d39a4d9c0a523a37b6b9dada64a5
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question B(b) and (c): is what is sealed what is written, and would the check notice?

usage: python3 -B qb_what_the_seal_covers.py <REPO> <folder with the played runs> [run ...]

For every finished run: the report on disk against the record the chain sealed as
`experiment_report`; the chain against itself (`verify_chain`, the only check the test
`test_a_run_that_ends_is_sealed` makes); the root the report names against the root the chain
holds; the number of parts. Then 3 deliberate changes, each on a copy:
  1. a number in the report on disk is changed            -> does the test's check notice?
  2. the same, and the check a reader COULD make (hash the report again, less what was
     added after the seal, and hold it against the chain's payload_hash)
  3. a number inside the chain's own sealed copy is changed -> verify_chain must notice
"""
import copy
import hashlib
import json
import pathlib
import shutil
import sys
import tempfile

REPO, RUNS = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import reference_runner_v3 as R                                    # noqa: E402
from bench.verification_chain import VerificationChain, canonical_json  # noqa: E402

names = sys.argv[3:] or sorted(p.name for p in RUNS.iterdir()
                               if (p / "played_report.json").is_file())


def test_check(run: pathlib.Path):
    """Exactly what test_a_run_that_ends_is_sealed asks of a run folder."""
    report = json.loads((run / "played_report.json").read_text())
    root = report["merkle_chain"].get("merkle_root")
    chain = VerificationChain.load_json(str(run / "experiment_chain.json"))
    return bool(root) and chain.verify_chain()[0]


def reader_check(run: pathlib.Path, added_after):
    """The report on disk, less what was added after the seal, against the sealed hash."""
    report = json.loads((run / "played_report.json").read_text())
    chain = json.loads((run / "experiment_chain.json").read_text())
    body = chain["records"][-1]["sealed_body"]
    kept = {k: v for k, v in report.items() if k not in added_after}
    mine = "sha256:" + hashlib.sha256(
        canonical_json(R._floats_to_strings(kept)).encode("utf-8")).hexdigest()
    return mine == body["payload_hash"], mine[:23], body["payload_hash"][:23]


summary = {}
for name in names:
    run = RUNS / name
    report = json.loads((run / "played_report.json").read_text())
    chain_json = json.loads((run / "experiment_chain.json").read_text())
    chain = VerificationChain.load_json(str(run / "experiment_chain.json"))
    kinds = [r["sealed_body"]["artifact_type"] for r in chain_json["records"]]
    last = chain_json["records"][-1]["sealed_body"]
    sealed = last.get("payload") or {}
    on_disk = R._floats_to_strings(report)
    after = sorted(k for k in on_disk if k not in sealed)
    gone = sorted(k for k in sealed if k not in on_disk)
    changed = sorted(k for k in on_disk if k in sealed and on_disk[k] != sealed[k])
    ok, said = chain.verify_chain()
    tie, mine, theirs = reader_check(run, set(after))
    summary[name] = {
        "parts": len(kinds), "rounds": kinds.count("experiment_round"),
        "answers": kinds.count("model_response"), "reports": kinds.count("experiment_report"),
        "epochs": len(chain_json["epochs"]),
        "verify_chain": [ok, said],
        "root_in_report_equals_root_in_chain":
            report["merkle_chain"].get("merkle_root") == chain_json["epochs"][-1]["merkle_root"],
        "parts_in_report_equals_parts_in_chain":
            report["merkle_chain"].get("records") == len(kinds),
        "keys_in_the_report_the_seal_never_saw": after,
        "keys_sealed_and_not_in_the_report": gone,
        "keys_in_both_that_differ": changed,
        "the_report_on_disk_can_be_held_against_the_seal": tie,
    }
    print(f"== {name}: {len(kinds)} parts ({kinds.count('experiment_round')} rounds, "
          f"{kinds.count('model_response')} answers, {kinds.count('experiment_report')} report), "
          f"{len(chain_json['epochs'])} epoch(s); verify_chain: {ok}, {said}")
    print(f"   root in the report == root in the chain: "
          f"{summary[name]['root_in_report_equals_root_in_chain']}; "
          f"count in the report == parts: {summary[name]['parts_in_report_equals_parts_in_chain']}")
    print(f"   in the report on disk, never seen by the seal ({len(after)}): {after}")
    print(f"   sealed and not in the report on disk: {gone}")
    print(f"   in both, and not the same: {changed}")
    print(f"   report on disk (less those {len(after)}) hashes to the sealed hash: {tie} "
          f"({mine} against {theirs})")

# the 3 deliberate changes, on the first run named
name = names[0]
after = set(summary[name]["keys_in_the_report_the_seal_never_saw"])
print(f"\n== 3 deliberate changes, each on a copy of {name}")
with tempfile.TemporaryDirectory() as tmp:
    a = pathlib.Path(tmp) / "a"
    shutil.copytree(RUNS / name, a)
    print("   untouched copy: the test's check:", test_check(a),
          "| the reader's check:", reader_check(a, after)[0])
    report = json.loads((a / "played_report.json").read_text())
    was = report["total_findings"]
    report["total_findings"] = was + 100
    report["converged"] = not report.get("converged")
    (a / "played_report.json").write_text(json.dumps(report, indent=2))
    noticed_1, noticed_2 = not test_check(a), not reader_check(a, after)[0]
    print(f"   1. report on disk: total_findings {was} -> {was + 100}, converged flipped.")
    print(f"      the test's check (root named + verify_chain) notices: {noticed_1}")
    print(f"   2. the reader's check (hash the report again) notices:    {noticed_2}")
    b = pathlib.Path(tmp) / "b"
    shutil.copytree(RUNS / name, b)
    report = json.loads((b / "played_report.json").read_text())
    report["hil_paused_at"] = {"rounds": [{"round": 1}], "reading": "PAUSED 1 time(s) for review"}
    (b / "played_report.json").write_text(json.dumps(report, indent=2))
    print(f"   2b. only `hil_paused_at` (added after the seal) rewritten to say PAUSED: "
          f"the test's check notices: {not test_check(b)}; the reader's check notices: "
          f"{not reader_check(b, after)[0]}")
    c = pathlib.Path(tmp) / "c"
    shutil.copytree(RUNS / name, c)
    chain = json.loads((c / "experiment_chain.json").read_text())
    chain["records"][-1]["sealed_body"]["payload"]["total_findings"] = 999
    (c / "experiment_chain.json").write_text(json.dumps(chain, indent=2))
    print(f"   3. the chain's own sealed copy changed: the test's check notices: {not test_check(c)}")
    verdict = ("FALSIFIED: a report changed on disk passes the only check the test makes"
               if not noticed_1 else "NOT FALSIFIED: the test's check notices a changed report")
    print("  ", verdict)
pathlib.Path(__file__).with_name("qb_what_the_seal_covers.json").write_text(
    json.dumps(summary, indent=1))
