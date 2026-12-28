# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9acf60413d90c56cf59a45f6a7977d1f461ffcf77fa72adf1a5dbba169e2f5cd
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D, step 2 to 4: the real `nk_cell_v2` and the real `_finding_similarity` of TODAY, played on
the archived findings of the 2 exams and of the December orchestrator run, with the present check and with
the repair of `repeat_names_the_same_claim.py`; and once more with the formula of July 2026 that
`bench/dm/_similarity.py:184` records as replaced on 2026-08-19.

`prior_findings` is what `bench/insect_brain.py::run_immune_pipeline` hands over: every finding of every
earlier round. tau_sim is the pipeline's 0.50. No answer key and no exam text is read, and no finding's
text is printed.

Run from the project: python3 -B <this file>
"""
import ast, collections, dataclasses, itertools, json, os, pathlib, re, sys, tempfile

os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path[:0] = [str(HERE), str(REPO), str(REPO / "bench")]

import logging
logging.getLogger("immune.pipeline").addHandler(logging.NullHandler())
import numpy as np
from scipy.stats import mannwhitneyu
from statsmodels.stats.proportion import proportion_confint

from bench import immune_agents as cells                      # the file under review
from bench.dm import _similarity as backend
from bench.dm._types import Finding
import repeat_names_the_same_claim as repair

LOGS = REPO / "bench" / "logs"
FIELDS = {f.name for f in dataclasses.fields(Finding)}
TWIN = re.compile(r"(?:dup of|uplicate of) (\S+) \(sim=([0-9.]+)\)")
PRESENT = cells._finding_similarity


def of_july(f1, f2):
    """The embedding similarity as it stood before 2026-08-19: cos01 = (cos + 1) / 2, the rest unchanged."""
    a, b = backend._get_embedding(f1.description), backend._get_embedding(f2.description)
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    cos = 0.0 if na < 1e-10 or nb < 1e-10 else float(np.dot(a, b) / (na * nb))
    bonus = backend.CLASS_BONUS if f1.flaw_class == f2.flaw_class else 0.0
    return (1 - backend.BETA) * (cos + 1.0) / 2.0 + backend.BETA * bonus


def wilson(k, n):
    if not n:
        return "no cases"
    lo, hi = proportion_confint(k, n, method="wilson")
    return f"{k} of {n} = {k / n:.4f}, Wilson 95% [{lo:.4f}, {hi:.4f}]"


def rounds_of(run):
    out = []
    for f in sorted(run.glob("round_[0-9]*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        out.append((d["round_idx"], [Finding(**{k: v for k, v in x.items() if k in FIELDS}) for x in d["findings"]]))
    return out


def kind(a, b, named=repair.claims_named):
    x, y = named(a), named(b)
    return "not known" if not x or not y else "share" if x & y else "another"


def play(rounds, similarity):
    """nk_cell_v2 itself, round by round. Returns the number asked and [(finding, its twin, sim)] for every
    DUPLICATE. A finding id can occur in 2 rounds, so the twin is the finding of that id, among those the
    cell could compare with, that is most alike."""
    cells._finding_similarity = similarity
    try:
        seen, out, asked = [], [], 0
        for _, findings in rounds:
            triaged = [cells.TriagedFinding(finding=f, claim_type=cells.ClaimType.UNCATEGORISED) for f in findings]
            cells.nk_cell_v2(triaged, list(seen), 0.50)
            asked += len(findings)
            for i, tf in enumerate(triaged):
                if tf.is_duplicate:
                    could = [c for c in seen + findings[:i] if c.finding_id == tf.duplicate_of]
                    out.append((tf.finding, max(could, key=lambda c: similarity(tf.finding, c)), tf.similarity))
            seen.extend(findings)
        return asked, out
    finally:
        cells._finding_similarity = PRESENT


def first_sightings(rounds):
    """Findings that are the 1st of the run to name their claim 1st (the exams' form is 'FIND: <id> ...')."""
    met, first = set(), []
    for _, findings in rounds:
        for f in findings:
            m = repair.CLAIM_ID.search(f.description or "")
            if m and m[0] not in met:
                met.add(m[0])
                first.append(id(f))
    return set(first)


def main():
    print("similarity backend in this process:", "embedding all-MiniLM-L6-v2" if backend._get_embedding_model() is not None else "lexical Jaccard")
    total = collections.Counter()
    for name in ("exp48_chemistry_exam_live", "exp49_engineering_exam_live"):
        run = next(p for p in sorted(LOGS.glob(f"{name}_*")) if p.is_dir())
        rounds = rounds_of(run)
        everything = [f for _, fs in rounds for f in fs]
        firsts = first_sightings(rounds)
        print(f"\n{name}: {len(everything)} findings in {len(rounds)} round files, {len({f.finding_id for f in everything})} distinct "
              f"finding ids, {sum(bool(repair.claims_named(f)) for f in everything)} name a claim, {len(firsts)} are the 1st to name their claim 1st")

        # (a) every pair of findings of the exam, complete list, today's function
        pairs = collections.defaultdict(list)
        for a, b in itertools.combinations(everything, 2):
            pairs[kind(a, b)].append(PRESENT(a, b))
        for k in ("share", "another", "not known"):
            v = sorted(pairs[k])
            q = lambda p: v[min(len(v) - 1, int(p * len(v)))]
            print(f"  all pairs, {k}: {len(v)}; today's sim lowest {v[0]:.3f}, quarter {q(.25):.3f}, middle {q(.5):.3f}, "
                  f"3 quarters {q(.75):.3f}, highest {v[-1]:.3f}; at or above 0.50: {sum(x >= 0.5 for x in v)} of {len(v)} (complete list)")
        u = mannwhitneyu(pairs["share"], pairs["another"], alternative="greater")
        print(f"  chance that a pair sharing a claim scores above a pair accusing another claim: "
              f"{u.statistic / (len(pairs['share']) * len(pairs['another'])):.3f} (1.000 would separate them)")
        july = collections.defaultdict(list)
        for a, b in itertools.combinations(everything, 2):
            july[kind(a, b)].append(of_july(a, b))
        print(f"  the same pairs by July's formula, at or above 0.50: share {sum(x >= 0.5 for x in july['share'])} of {len(july['share'])}, "
              f"another {sum(x >= 0.5 for x in july['another'])} of {len(july['another'])}, lowest of all {min(min(v) for v in july.values()):.3f}")

        # (b) what the run recorded
        logs = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(run.glob("specialist_verdicts_r*.json"))]
        final = [v for d in logs for v in d["final_verdicts"].values()]
        print(f"  RECORDED in July: {final.count('DUPLICATE')} of {len(final)} decisions DUPLICATE")

        # (c) nk_cell_v2 itself: July's formula, today's check, the repaired check
        kept = {}
        for label, sim in (("July's formula", of_july), ("present check", PRESENT), ("repaired check", repair.similarity_by_claim(PRESENT))):
            asked, dup = play(rounds, sim)
            by = collections.Counter(kind(a, b) for a, b, _ in dup)
            new_stopped = sum(id(a) in firsts for a, _, _ in dup)
            print(f"  nk_cell_v2 with {label}: {len(dup)} of {asked} findings DUPLICATE; twin shares a claim {by['share']}, "
                  f"twin accuses another claim {by['another']}, not known {by['not known']}; "
                  f"1st findings on a claim called a repeat: {new_stopped} of {len(firsts)}")
            kept[label] = dup
            for k in ("share", "another", "not known"):
                total[label, k] += by[k]
            total[label, "asked"] += asked
            total[label, "dup"] += len(dup)
            total[label, "firsts stopped"] += new_stopped
            total[label, "firsts"] += len(firsts)
        true_before = {id(a) for a, b, _ in kept["present check"] if kind(a, b) == "share"}
        after = {id(a) for a, _, _ in kept["repaired check"]}
        before = {id(a) for a, _, _ in kept["present check"]}
        total["cost", "lost"] += len(true_before - after)
        total["cost", "of"] += len(true_before)
        total["cost", "only after"] += len(after - before)

    print("\nboth exams together:")
    for label in ("July's formula", "present check", "repaired check"):
        known = total[label, "share"] + total[label, "another"]
        print(f"  {label}: DUPLICATE {wilson(total[label, 'dup'], total[label, 'asked'])}")
        print(f"    repeats where both name a claim and the twin accuses another claim: {wilson(total[label, 'another'], known)}; not known {total[label, 'not known']}")
        print(f"    1st findings on a claim called a repeat: {wilson(total[label, 'firsts stopped'], total[label, 'firsts'])}")
    print(f"  cost of the repair: findings the present check rightly calls a repeat (twin shares a claim) that the repaired "
          f"check lets go: {wilson(total['cost', 'lost'], total['cost', 'of'])}; called a repeat by the repaired check only: {total['cost', 'only after']}")

    # (d) December 2026, code under review: no claim ids, so the names of the module's functions stand in
    run = LOGS / "orchestrator_sim_20261225T234012Z"
    rounds = rounds_of(run)
    everything = [f for _, fs in rounds for f in fs]
    tree = ast.parse((REPO / "bench" / "dm" / "_memory.py").read_text(encoding="utf-8"))
    names = {n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    def functions(f):
        return frozenset(n for n in names if re.search(rf"(?<![A-Za-z0-9_]){re.escape(n)}(?![A-Za-z0-9_])", f.description or ""))
    logs = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(run.glob("specialist_verdicts_r*.json"))]
    final = [v for d in logs for v in d["final_verdicts"].values()]
    print(f"\n{run.name}: RECORDED {final.count('DUPLICATE')} of {len(final)} decisions DUPLICATE; {len(everything)} findings in the round "
          f"files, {sum(bool(repair.claims_named(f)) for f in everything)} name a claim id of the exams' form, "
          f"{sum(bool(functions(f)) for f in everything)} name a function of bench/dm/_memory.py ({len(names)} names)")
    for label, sim in (("present check", PRESENT), ("repaired check", repair.similarity_by_claim(PRESENT))):
        asked, dup = play(rounds, sim)
        by = collections.Counter(kind(a, b, functions) for a, b, _ in dup)
        print(f"  nk_cell_v2 with {label}: {len(dup)} of {asked} findings DUPLICATE; twin names a function in common {by['share']}, "
              f"none in common {by['another']}, not known {by['not known']}")
        if label == "present check":
            print(f"    repeats where both name a function and none is in common: {wilson(by['another'], by['share'] + by['another'])}")


main()
