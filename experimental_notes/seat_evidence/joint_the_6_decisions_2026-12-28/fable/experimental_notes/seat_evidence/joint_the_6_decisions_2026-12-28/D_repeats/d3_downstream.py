# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 06d4a5a72cc9bbd6700b1f0440b2a3751c498d460d59fa11ce4cb5c98a770d15
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D, step 3: what a decision DUPLICATE does further on.

(a) Which formula wrote the archived `sim=` figures: July's `(cos + 1) / 2` or today's `max(0, cos)`.
(b) How many archived DUPLICATE decisions stand on a finding that a specialist cell also spoke on.
(c) The real scorer on 4 made-up runs (the toy key of `bench/tests/test_score_exam.py`, no real key):
    the same findings and the same words of the specialists, once with the noise called a repeat by
    `nk_cell_v2` and once without.

Run from the project: python3 -B <this file>
"""
import collections, importlib.util, json, os, pathlib, sys, tempfile

os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path[:0] = [str(HERE), str(REPO), str(REPO / "bench")]
import logging
logging.getLogger("immune.pipeline").addHandler(logging.NullHandler())

import score_exam                                               # the file under review
import d2_replay_on_the_archive as d2                           # prints its own table first

LOGS = REPO / "bench" / "logs"
print("\n" + "=" * 100 + "\n(a) which formula wrote the archived sim figures")
for name in ("exp48_chemistry_exam_live", "exp49_engineering_exam_live"):
    run = next(p for p in sorted(LOGS.glob(f"{name}_*")) if p.is_dir())
    rounds = dict(d2.rounds_of(run))
    rows = fits_july = fits_today = hidden = 0
    said = collections.Counter()
    for log in sorted(run.glob("specialist_verdicts_r*.json")):
        d = json.loads(log.read_text(encoding="utf-8"))
        r = d["round"]
        for row in d["verdicts"]:
            m = d2.TWIN.search(row["evidence"]) if row["verdict"] == "DUPLICATE" else None
            if not m:
                continue
            x = next((f for f in rounds.get(r, []) if f.finding_id == row["finding_id"]), None)
            could = [f for q, fs in rounds.items() if q <= r for f in fs if f.finding_id == m[1] and f is not x]
            if x is None or not could:
                continue
            rows += 1
            recorded = float(m[2])
            fits_july += min(abs(d2.of_july(x, c) - recorded) for c in could) <= 0.0015
            fits_today += min(abs(d2.PRESENT(x, c) - recorded) for c in could) <= 0.0015
    # (b)
    special = collections.defaultdict(set)
    for row in d2.itertools.chain.from_iterable(json.loads(f.read_text(encoding="utf-8"))["verdicts"]
                                                for f in sorted(run.glob("specialist_verdicts_r*.json"))):
        if score_exam._specialists(row):
            special[row["round"], row["finding_id"]].add(row["verdict"])
    dups = [(json.loads(f.read_text(encoding="utf-8"))["round"], k)
            for f in sorted(run.glob("specialist_verdicts_r*.json"))
            for k, v in json.loads(f.read_text(encoding="utf-8"))["final_verdicts"].items() if v == "DUPLICATE"]
    for key in dups:
        if special.get(key):
            hidden += 1
            said.update(special[key])
    print(f"  {name}: {rows} recorded repeats with both texts at hand; the recorded sim is July's formula to 0.0015 in {fits_july}, "
          f"today's formula in {fits_today}")
    print(f"    (b) of its {len(dups)} DUPLICATE decisions, a specialist cell also spoke on {hidden}; what it said: {dict(said)}")

print("\n" + "=" * 100 + "\n(c) the real scorer on made-up runs")
spec = importlib.util.spec_from_file_location("t", REPO / "bench/tests/test_score_exam.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)


def row(c, cell, tool, verdict, confidence, evidence):
    return {"round": 1, "finding_id": f"F-{c}", "canonical_id": c, "cell_type": cell, "claim_type": "ClaimType.PHYSICAL",
            "tool_used": tool, "verdict": verdict, "confidence": confidence, "evidence": evidence}


def marked(entries, rows):
    tmp = pathlib.Path(tempfile.mkdtemp())
    run = T._make_run(tmp, entries)
    key = T._make_key(tmp, planted=["ZZ-01", "ZZ-02"])
    key.write_text(json.dumps({**json.loads(key.read_text()), "clean_clusters": [3], "clusters": {"3": ["ZZ-08", "ZZ-09"]}}))
    ids = [f"F-{c}" for c in entries]
    final = score_exam._decided(rows, ids)                      # what the cells' own 3 functions decide
    (run / "specialist_verdicts_r01.json").write_text(json.dumps({"round": 1, "final_verdicts": final, "verdicts": rows}))
    mark = score_exam.score(run, key)["pass_mark"]
    return final, mark


planted = [row(c, "CellType.B_CELL", "pint", "CONFIRMED", 0.85, "units compared [specialist:pint]") for c in ("C1", "C2")]
twin = row("C3", "CellType.NK_CELL", "v2_intra_round_dedup", "DUPLICATE", 0.52, "[NK_v2] Intra-round dup of F-C1 (sim=0.520)")
base = {"C1": T._entry("ZZ-01 is wrong"), "C2": T._entry("ZZ-02 is wrong")}

print("  play 1: 1 noise finding on the true claim ZZ-05, unproven; a specialist CONFIRMS it (lets it through and raises it)")
noise = {**base, "C3": T._entry("ZZ-05 is wrong", verdict="UNTOOLABLE")}
lets = row("C3", "CellType.B_CELL", "pint", "CONFIRMED", 0.85, "units compared [specialist:pint]")
out = {}
for label, rows in (("not called a repeat", planted + [lets]), ("called a repeat of F-C1, which accuses ZZ-01", planted + [lets, twin])):
    final, mark = marked(noise, rows)
    out[label] = mark["passed"]
    print(f"    {label}: decision on the noise {final['F-C3']}; condition 3 met: {mark['decision_change']['met']}; "
          f"noise that got past: {mark['decision_change']['noise_that_got_past_the_cells']}; passed: {mark['passed']}")
if out["not called a repeat"] is False and out["called a repeat of F-C1, which accuses ZZ-01"] is True:
    print("    FALSIFIED: the label of a repeat alone turns a failed exam into a passed one")

print("  play 2: 2 noise findings; a specialist REJECTS the one on ZZ-05; no cell speaks on the one on ZZ-06")
noise = {**base, "C3": T._entry("ZZ-05 is wrong", verdict="UNTOOLABLE"), "C4": T._entry("ZZ-06 is wrong", verdict="UNTOOLABLE")}
stops = row("C3", "CellType.B_CELL", "pint", "REJECTED", 0.95, "units agree, the finding is wrong [specialist:pint]")
out = {}
for label, rows in (("not called a repeat", planted + [stops]), ("called a repeat of F-C1, which accuses ZZ-01", planted + [stops, twin])):
    final, mark = marked(noise, rows)
    out[label] = mark["passed"]
    print(f"    {label}: decision on ZZ-05's finding {final['F-C3']}; filtered: {len(mark['decision_change']['filtered'])}; "
          f"condition 3 met: {mark['decision_change']['met']}; passed: {mark['passed']}")
if out["not called a repeat"] is True and out["called a repeat of F-C1, which accuses ZZ-01"] is False:
    print("    FALSIFIED: the label of a repeat alone hides the specialists' filter and turns a passed exam into a failed one")
