# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4b449d0f7f036c302e8b5a112d2aaefbe7d8fc4fbdc2d52a11e77d3ff3453464
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D, step 1: CC1's point-13 figures recomputed apart from his script.

Differences from `scorer_on_the_archive.py`: a finding's claim is read from the finding's OWN text in
`round_NN.json` (its description, then its proposed fix), not from the registry entry it was merged into.
No answer key and no exam text is read. Only counts, ids and scores are printed, never a finding's text.

Run from the project: python3 -B <this file>
"""
import collections, json, pathlib, re, sys
from statsmodels.stats.proportion import proportion_confint

REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
LOGS = REPO / "bench" / "logs"
TWIN = re.compile(r"(?:dup of|uplicate of) (\S+) \(sim=([0-9.]+)\)")


def claims(text, letters):
    """Every claim id the text names (role ignored) and the 1st one named."""
    ids = re.findall(rf"\b({letters}-\d{{2}})\b", text or "")
    return set(ids), (ids[0] if ids else None)


def load(run):
    rounds = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(run.glob("round_[0-9]*.json"))]
    logs = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(run.glob("specialist_verdicts_r*.json"))]
    return rounds, logs


def main():
    grand = collections.Counter()
    for name, letters in (("exp48_chemistry_exam_live", "CH"), ("exp49_engineering_exam_live", "EN")):
        run = next(p for p in sorted(LOGS.glob(f"{name}_*")) if p.is_dir())
        rounds, logs = load(run)
        own = {}                                        # finding id -> (round, its own claims, its 1st claim)
        for r in rounds:
            for f in r["findings"]:
                named, first = claims(f.get("description"), letters)
                if not named:
                    named, first = claims(f.get("proposed_fix"), letters)
                own[f["finding_id"]] = (r["round_idx"], named, first)
        final = [(d["round"], f, v) for d in logs for f, v in d["final_verdicts"].items()]
        dup = [x for x in final if x[2] == "DUPLICATE"]
        print(f"{name}: {len(final)} decisions, {len(dup)} DUPLICATE; findings in round files: {len(own)}")
        print("  decisions by kind:", dict(collections.Counter(v for _, _, v in final)))
        per = collections.Counter()
        tools = collections.Counter()
        for d in logs:
            for row in d["verdicts"]:
                if row["verdict"] != "DUPLICATE":
                    continue
                tools[row["tool_used"]] += 1
                m = TWIN.search(row["evidence"])
                if not m:
                    per["no twin named in the evidence"] += 1
                    continue
                here = own.get(row["finding_id"])
                there = own.get(m[1])
                if here is None or there is None:
                    per["finding text not in the round files"] += 1
                elif not here[1] or not there[1]:
                    per["not known (1 side names no claim)"] += 1
                elif here[1] & there[1]:
                    per["share a claim"] += 1
                    per["  of these: the 1st claim named is the same"] += here[2] == there[2]
                else:
                    per["another claim (no claim in common)"] += 1
        for k, v in per.items():
            print(f"  {k}: {v}")
        print("  DUPLICATE rows by the tool that said it:", dict(tools))
        grand.update(per)
    known = grand["share a claim"] + grand["another claim (no claim in common)"]
    other = grand["another claim (no claim in common)"]
    lo, hi = proportion_confint(other, known, method="wilson")
    print(f"both exams, by each finding's OWN text: {known} repeats where both name a claim; {other} name no claim in common "
          f"= {other / known:.4f}, Wilson 95% [{lo:.4f}, {hi:.4f}]; not known: {grand['not known (1 side names no claim)']}")
    first_same = grand["  of these: the 1st claim named is the same"]
    print(f"  stricter reading, the 1st claim named differs: {known - first_same} of {known}")

    run = LOGS / "orchestrator_sim_20261225T234012Z"
    rounds, logs = load(run)
    final = [v for d in logs for v in d["final_verdicts"].values()]
    print(f"{run.name}: {final.count('DUPLICATE')} of {len(final)} decisions are DUPLICATE")
    text = {f["finding_id"]: f.get("description") or "" for r in rounds for f in r["findings"]}
    same = differ = unknown = 0
    sims = []
    for d in logs:
        for row in d["verdicts"]:
            m = TWIN.search(row["evidence"]) if row["verdict"] == "DUPLICATE" else None
            if not m:
                continue
            a, b = text.get(row["finding_id"]), text.get(m[1])
            sims.append(float(m[2]))
            if a is None or b is None:
                unknown += 1
            elif a.strip() == b.strip():
                same += 1
            else:
                differ += 1
    print(f"  its DUPLICATE rows that name a twin: {same + differ + unknown}; the 2 descriptions are the same text, "
          f"character for character: {same}; they differ: {differ}; a text is missing: {unknown}")
    if sims:
        print(f"  recorded sim of those rows: lowest {min(sims):.3f}, highest {max(sims):.3f}, "
              f"rows with sim >= 0.999: {sum(s >= 0.999 for s in sims)}")
    distinct = len({t.strip() for t in text.values()})
    print(f"  findings in its round files: {len(text)}, distinct descriptions among them: {distinct}")


main()
