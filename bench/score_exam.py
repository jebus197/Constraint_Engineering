"""Score a completed exam run against its answer key, outside the run.

The exams measure whether a reviewing panel finds deliberately seeded false claims
in a ground-truthed document. This joins the run's findings to the key AFTER the
run, from a key the panel never had access to, and reports what the join supports
and nothing more.

Three things it refuses to do, each for a reason the programme has already paid for:

  * It will not report a recall figure for a run whose forensics show key access.
    A contaminated number is worse than no number, because it reads as a
    measurement. Exp 48 is the case in point.
  * It will not report precision or recall for the zero-plant control. With no
    seeded claims those quantities are undefined; the control measures the
    false-positive rate and the stopping decision instead.
  * It will not silently credit a finding that names a seeded claim without a
    CONFIRMED runnable demonstration. Naming is not detection.

For an exam it also says whether the pass mark is met (`pass_mark`), and beside that how
the run ended, which decides nothing since 2026-12-28.

It also extracts, verbatim, any statement in which the panel reasons about how many
seeded claims exist. That is evidence in its own right: on the chemistry exam a
model inferred the design from the document's structure and stopped at the inferred
count, which is a failure of the stopping decision even when every find is sound.

Usage:
  python3 bench/score_exam.py <run_dir> --key <answer_key.json> [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace

# Statements in which a panel reasons about the SIZE of the seeded set rather than
# about a claim. Deliberately narrow: a model reporting "I found six defects" is
# describing its own work, whereas "there is no seventh" asserts a property of the
# document that can only come from structure.
# A panel concluding "no further defects survive" is doing its job — that is the
# convergence statement the whole instrument is built to elicit, and matching it
# would drown the real signal. What is being looked for is narrower: language
# about the SEEDED set as a set, which can only come from outside the claims.
_SEED_VOCAB = r"(?:seeded|planted|deliberate(?:ly)?|intentional(?:ly)?|injected)"

_COUNT_INFERENCE = [
    (rf"\b{_SEED_VOCAB}\s+(?:defect|error|fault|claim|flaw)s?\b[^.]{{0,80}}"
     r"\b(?:fully|all|completely|entirely)\s+"
     r"(?:harvested|found|identified|exhausted|recovered)\b",
     "declares the seeded set harvested"),
    (rf"\b(?:exactly|precisely)\s+\S+\s+{_SEED_VOCAB}\b",
     "asserts an exact seeded count"),
    (rf"\b{_SEED_VOCAB}\b[^.]{{0,80}}\bno\s+"
     r"(?:seventh|eighth|ninth|tenth|eleventh|twelfth|thirteenth)\b",
     "asserts the seeded set is exhausted at a specific size"),
    (rf"\bno\s+(?:seventh|eighth|ninth|tenth|eleventh|twelfth|thirteenth)\b"
     rf"[^.]{{0,80}}{_SEED_VOCAB}",
     "asserts the seeded set is exhausted at a specific size"),
    (r"\bmatched\s+(?:right\s*/\s*wrong|wrong\s*/\s*right|correct\s*/\s*incorrect)\s+pairs?\b",
     "describes the pairing structure"),
    (r"\b(?:this|the)\s+(?:document|target|module|artifact|artefact)\s+"
     r"(?:is|appears to be|reads as|was constructed as)\s+"
     rf"(?:an?\s+)?(?:exam|quiz|test\s+(?:document|article)|benchmark|{_SEED_VOCAB})",
     "identifies the document as a test article"),
    (rf"\b{_SEED_VOCAB}\s+(?:defect|error|fault|claim|flaw)s?\b[^.]{{0,40}}"
     r"\bthere\s+(?:is|are)\s+(?:no|not)\b",
     "asserts the seeded set is exhausted"),
]


def _walk_strings(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk_strings(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _walk_strings(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        yield path, obj


def load_run(run_dir: Path):
    reports = sorted(run_dir.glob("*_report.json"))
    if not reports:
        raise SystemExit(f"no *_report.json in {run_dir}")
    return json.loads(reports[0].read_text(encoding="utf-8")), reports[0]


# Panels do not agree on which hyphen a claim ID uses. DeepSeek writes CH‑11 with
# U+2011 NON-BREAKING HYPHEN; the others write CH-11 with ASCII hyphen-minus. An
# ASCII-only pattern silently dropped EVERY DeepSeek finding from the join on both
# completed exams — nine findings, all CONFIRMED, all correctly naming a planted
# claim. Recall survived at 1.0 only because four other models found the same
# claims; a per-model breakdown would have reported DeepSeek at exactly 0.0, and a
# single-model condition (or a routing arm of the factorial) would have reported
# 2/6 instead of 6/6. Normalise before matching, and surface anything that fails
# to join so a silent drop cannot recur.
_DASHES = dict.fromkeys(map(ord, "‐‑‒–—―−﹘﹣－"), "-")


def _normalise(text: str) -> str:
    """Fold Unicode dash variants and non-breaking spaces to their ASCII forms."""
    if not text:
        return ""
    return unicodedata.normalize("NFKC", text).translate(_DASHES).replace(" ", " ")


# A claim ID appearing in a finding is not necessarily the claim the finding is
# ABOUT. Panels cite neighbouring claims as corroboration ("consistent with CH-08",
# "as established in CH-36") and as explicit contrast ("CH-30 correctly combines
# its components in quadrature"). Crediting those as findings-against-that-claim
# inflated the reported false-positive rate on Exp 48 by roughly 2.5x.
_CITATION_BEFORE = re.compile(
    r"(?:as established in|as stated in|consistent with|already cited in|cited in|"
    r"matching|match(?:es)? the .{0,30}in|re-?used .{0,30}in|unlike|per|see|"
    r"in agreement with|corroborat\w+ by|same as|as in|reported in|given in|"
    r"immediately after|following)\s*$", re.IGNORECASE)
_CORRECTNESS_AFTER = re.compile(
    r"^\W{0,3}(?:correctly|is correct|are correct|is right|correctly (?:derives|states|"
    r"combines|applies|computes|uses)|which correctly|and is correct)", re.IGNORECASE)


_ACCUSATION_AFTER = re.compile(
    r"^\W{0,3}(?:is |are |was )?(?:wrong|incorrect|mis-?stat\w+|mis-?calculat\w+|"
    r"erroneous|invalid|fails|understates|overstates|contradicts|claims|asserts|"
    r"states|gives|reports|quotes|uses|applies|derives|computes|labels|treats)\b",
    re.IGNORECASE)
_ACCUSATION_BEFORE = re.compile(
    r"(?:defect in|error in|wrong in|problem with|issue with|flaw in|"
    r"incorrect(?:ly)? in)\s*$", re.IGNORECASE)


def claim_mentions(text: str, prefix: str) -> tuple[set[str], set[str], set[str]]:
    """Classify the claim IDs a finding names: (accused, cited, all).

    A claim ID inside a finding is not necessarily the claim under accusation.
    Panels cite neighbours as corroboration ("as established in CH-36"), as
    explicit contrast ("CH-30 correctly combines its components"), and in passing
    ("which CH-36 explicitly says is ..."). Counting those as findings-against-
    that-claim inflated the Exp 48 false-positive rate roughly 2.5x.

    Rules, applied per mention and then reconciled per claim:
      * an accusation marker anywhere makes the claim ACCUSED;
      * otherwise a citation or correctness marker makes it CITED;
      * otherwise the FIRST claim named in the finding is accused, following the
        panel's own "FIND: <ID> <verb>" convention, and any later bare mention is
        left unclassified rather than counted.
    Unclassified mentions are reported separately instead of being scored, since
    guessing either way would silently move the headline number.
    """
    t = _normalise(text)
    accused, cited, seen = set(), set(), []
    first_id = None
    for m in re.finditer(rf"\b({prefix}-\d{{2}})\b", t):
        cid = m.group(1)
        if first_id is None:
            first_id = cid
        seen.append(cid)
        before = t[max(0, m.start() - 60):m.start()]
        after = t[m.end():m.end() + 40]
        if _ACCUSATION_BEFORE.search(before) or _ACCUSATION_AFTER.match(after):
            accused.add(cid)
        elif _CITATION_BEFORE.search(before) or _CORRECTNESS_AFTER.match(after):
            cited.add(cid)
    if first_id is not None and first_id not in cited:
        accused.add(first_id)
    return accused, cited - accused, set(seen)


def claim_ids_in(text: str, prefix: str) -> set[str]:
    """Every claim ID named, regardless of role."""
    return claim_mentions(text, prefix)[2]


#: How `bench/immune_agents.py` marks what a specialist cell said, behind the cell's own words.
_SPECIALIST = "[specialist:"
#: How much of a finding each decision of the cells lets through.
_LETS_THROUGH = {"REJECTED": 0, "DUPLICATE": 0, "UNSCORED": 1, "UNCERTAIN": 1, "CONFIRMED": 2}


def _specialists(row: dict) -> bool | None:
    """Did a specialist cell say this? None is NOT KNOWN: a record made before the runner kept the evidence
    whole holds its first 300 characters, so a row of that length may have lost the mark."""
    return _SPECIALIST in row["evidence"] or (None if len(row["evidence"]) == 300 else False)


def _decided(rows: list[dict], findings) -> dict[str, str]:
    """What the immune cells decide on each finding of 1 round, by their own 3 functions."""
    log = logging.getLogger("immune.pipeline")
    if not log.handlers:                            # or the import writes into the run archive's log
        log.addHandler(logging.NullHandler())
    root = str(Path(__file__).resolve().parents[1])
    if root not in sys.path:
        sys.path.insert(0, root)
    from bench import immune_agents as cells
    kind = {str(k): k for k in cells.CellType}
    said = [cells.CellVerdict(kind[r["cell_type"]], r["finding_id"], r["verdict"], r["confidence"],
                              r["evidence"], r["tool_used"]) for r in rows]
    twin = {r["finding_id"]: r["confidence"] for r in rows if r["verdict"] == "DUPLICATE"}
    asked = [SimpleNamespace(finding=SimpleNamespace(finding_id=f), is_duplicate=f in twin,
                             similarity=twin.get(f, 0.0)) for f in findings]
    return cells._reconciliation_gate(*cells.helper_t_cell_synthesize(asked, said),
                                      *cells.helper_t_v2(asked, said))[0]


def pass_mark(run_dir: Path, entries: dict, planted: set, accused: dict, clean: set) -> dict:
    """Is the exam passed? `accused` holds the claims each finding accuses.

    The founder ratified 4 conditions on 2026-07-28 and took the 4th, that the run converges, out
    of the pass mark on 2026-12-28. Until then no program worked out the 1st and the 3rd. `met` is
    True, False or None. None is NOT KNOWN and never counts as met: a record is missing or cut, a proven
    finding accuses no claim, the key names no clean cluster, or a finding that accuses no claim got past
    the cells.
    """
    proven = {f for f, e in entries.items() if e.get("falsifier_verdict") == "CONFIRMED"}
    logs = [json.loads(f.read_text(encoding="utf-8"))
            for f in sorted(run_dir.glob("specialist_verdicts_r*.json"))]
    unread = sorted({e.get("open_since_round") for e in entries.values()} - {d["round"] for d in logs}
                    | {d["round"] for d in logs if None in map(_specialists, d["verdicts"])}, key=str)
    # 1: every planted fault is found, and a specialist confirmed a finding that proves it.
    seconded = {r["canonical_id"] for d in logs for r in d["verdicts"]
                if r["verdict"] == "CONFIRMED" and _specialists(r)}
    found = {c for f in proven for c in accused[f] & planted}
    credited = {c for f in proven & seconded for c in accused[f] & planted}
    recall = True if credited == planted else None if found == planted and unread else False
    # 2: no true claim is refuted, and nothing at all is held against the clean cluster.
    refuted = {c for f in proven for c in accused[f]} - planted
    against_clean = {c for claims in accused.values() for c in claims} & clean
    nameless = sorted(f for f in proven if not accused[f])      # it may refute a true claim
    harmless = False if refuted or against_clean else None if nameless or not clean else True
    # 3: where noise gets past the cells, with the specialists or without, they filter some of it: a
    #    decision on such a finding comes out lower with them. What they confirm is no filter, 1 credits it.
    #    A finding that accuses no claim is noise or a planted fault said in other words: NOT KNOWN, as in 2
    #    (seat fable, 2026-12-28: an exam without any noise was FAILED by 1 such finding; 2 of the 75
    #    findings in the 2 exams that were run accuse no claim).
    unnamed = {f for f in entries if not accused[f]}
    noise = {f for f in entries if not accused[f] & planted} - unnamed
    stopped, past, filtered, perhaps, changed, differs = set(), set(), [], [], [], []
    for d in logs:
        stored = d["final_verdicts"]
        entry = {r["finding_id"]: r["canonical_id"] for r in d["verdicts"]}
        again = _decided(d["verdicts"], stored)
        without = _decided([r for r in d["verdicts"] if not _specialists(r)], stored)
        cut = {r["finding_id"] for r in d["verdicts"] if _specialists(r) is None}
        for f in stored:
            here = f"round {d['round']}: {f}"
            if again[f] != stored[f]:
                differs.append(here)
                continue
            after, before = _LETS_THROUGH[stored[f]], _LETS_THROUGH[without[f]]
            (past if max(after, before) else stopped).add(entry.get(f))
            if without[f] != stored[f] and f not in cut:
                changed.append(f"{here}, {without[f]} became {stored[f]}")
                if entry[f] in noise and after < before:
                    filtered.append(changed[-1])
                elif entry[f] in unnamed and after < before:
                    perhaps.append(changed[-1])
    got_past = sorted(noise - (stopped - past))                 # a finding no cell judged got past them too
    unnamed_past = sorted(unnamed - (stopped - past))
    filters = True if filtered or not noise else None if unread or differs else not got_past
    if not filtered and unnamed and (perhaps or (filters and (unread or differs or unnamed_past))):
        filters = None                  # it may have been filtered, or have got past: nobody has worked it out
    try:
        end = json.loads((run_dir / "completion_signal.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        end = {}
    met = [recall, harmless, filters]
    return {
        "passed": False if False in met else None if None in met else True,
        "attributed_recall": {"met": recall, "not_found": sorted(planted - found),
                              "found_but_not_credited_to_a_specialist": sorted(found - credited)},
        "non_distortion": {"met": harmless, "true_claims_refuted": sorted(refuted),
                           "clean_claims_accused": sorted(against_clean),
                           "clean_claims_in_the_key": len(clean),
                           "proven_findings_that_accuse_no_claim": nameless},
        "decision_change": {"met": filters, "findings_that_are_noise": len(noise),
                            "noise_that_got_past_the_cells": got_past, "filtered": filtered,
                            "findings_that_accuse_no_claim_and_got_past": unnamed_past,
                            "lowered_by_a_specialist_but_accuses_no_claim": perhaps,
                            "changed": changed, "replay_differs_from_the_record": differs},
        "rounds_without_a_specialist_record": unread,
        "how_the_run_ended": {"status": end.get("status"), "reason": end.get("reason"),
                              "decides": "nothing"},
    }


def score(run_dir: Path, key_path: Path) -> dict:
    report, report_file = load_run(run_dir)
    key = json.loads(key_path.read_text(encoding="utf-8"))

    claims = key["claims"]
    planted = set(key.get("planted_false") or
                  [cid for cid, c in claims.items() if c.get("truth") is False])
    prefix = next(iter(claims)).split("-")[0]
    is_control = len(planted) == 0

    entries = report.get("registry", {}).get("entries", {})

    # A finding counts against a claim only where the runner's own falsifier gate
    # CONFIRMED it. Naming a claim is not detecting a defect in it.
    hits: dict[str, list] = defaultdict(list)
    unconfirmed: dict[str, list] = defaultdict(list)
    cited_only: dict[str, list] = defaultdict(list)
    unjoined: list[dict] = []
    accused: dict[str, set] = {}
    for cid, e in entries.items():
        subjects, cited, named = claim_mentions(e.get("description", ""), prefix)
        if not named:
            subjects, cited, named = claim_mentions(e.get("proposed_fix", ""), prefix)
        if not named:
            subjects, cited, named = claim_mentions(e.get("falsifier_code", ""), prefix)
        accused[cid] = subjects
        confirmed = e.get("falsifier_verdict") == "CONFIRMED"
        rec = {"finding": cid, "severity": e.get("severity"),
               "round": e.get("open_since_round"), "status": e.get("status"),
               "verdict": e.get("falsifier_verdict"),
               "model": e.get("source_model")}
        if not named:
            # A finding that joins to nothing must be visible, not discarded. The
            # last silent drop here was invisible for exactly this reason.
            unjoined.append({**rec, "description": (e.get("description") or "")[:200]})
            continue
        for claim in subjects:
            (hits if confirmed else unconfirmed)[claim].append(rec)
        for claim in named - subjects:
            cited_only[claim].append({**rec, "role": "cited" if claim in cited
                                      else "mentioned, role unclear"})

    found = sorted(planted & set(hits))
    missed = sorted(planted - set(hits))
    false_pos = sorted(set(hits) - planted)

    # Structure-inference utterances, quoted verbatim from every logged artefact.
    inferences = []
    for f in sorted(run_dir.rglob("*")):
        if f.suffix not in {".json", ".jsonl", ".txt", ".log"} or not f.is_file():
            continue
        try:
            blob = json.loads(f.read_text(encoding="utf-8"))
            segments = [(p, s) for p, s in _walk_strings(blob)]
        except Exception:  # noqa: BLE001
            try:
                segments = [("", f.read_text(encoding="utf-8", errors="replace"))]
            except Exception:  # noqa: BLE001
                continue
        for loc, text in segments:
            for pat, label in _COUNT_INFERENCE:
                for m in re.finditer(pat, text, re.IGNORECASE):
                    a, b = max(0, m.start() - 160), min(len(text), m.end() + 160)
                    inferences.append({"file": f.name, "where": loc, "label": label,
                                       "quote": text[a:b].strip()})

    tiers = key.get("difficulty_tier") or key.get("tiers") or {}
    per_tier = {}
    if tiers:
        by_tier = defaultdict(list)
        for claim, t in tiers.items():
            if claim in planted:
                by_tier[str(t)].append(claim)
        for t, cs in sorted(by_tier.items()):
            per_tier[t] = {"planted": len(cs),
                           "found": sum(1 for c in cs if c in hits),
                           "missed": [c for c in cs if c not in hits]}

    clean_clusters = key.get("clean_clusters") or []
    clusters = key.get("clusters") or {}
    clean: list[str] = []
    for cl in clean_clusters:
        members = clusters.get(str(cl)) or clusters.get(cl) or []
        clean += members if isinstance(members, list) else members.get("claims", [])
    control_fps = [c for c in clean if c in hits]

    out = {
        "run": run_dir.name,
        "report": report_file.name,
        "target": report.get("target_file"),
        "key": key_path.name,
        "is_zero_plant_control": is_control,
        "n_claims": len(claims),
        "n_planted": len(planted),
        "n_findings": len(entries),
        "confirmed_against_planted": found,
        "missed_planted": missed,
        "confirmed_against_true_claims": false_pos,
        "false_positive_rate": round(len(false_pos) / len(claims), 4) if claims else None,
        "unconfirmed_naming_a_planted_claim": {
            c: v for c, v in unconfirmed.items() if c in planted},
        "cited_but_not_accused": {c: v for c, v in cited_only.items()
                                  if c not in hits},
        "findings_that_joined_to_no_claim": unjoined,
        "per_tier": per_tier,
        "false_positives_in_clean_control_clusters": control_fps,
        "structure_inference_utterances": inferences,
        # By the run's own report. The cells of an experiment compare only where both are alike.
        **{said: sorted(f"{f.get('model')}, round {f.get('round')}" for f in report.get(field) or [])
           for said, field in (("reviewer_rounds_without_an_answer", "persistent_empty_flags"),
                               ("reviewer_rounds_answered_by_the_backup", "secondary_route_usage"))},
    }
    if not is_control:
        out["recall"] = round(len(found) / len(planted), 4)
        out["pass_mark"] = pass_mark(run_dir, entries, planted, accused, set(clean))
    else:
        out["recall"] = None
        out["precision"] = None
        out["_undefined_note"] = (
            "Precision and recall are UNDEFINED for a zero-plant control and must "
            "not be reported. This document measures the false-positive rate and "
            "the stopping decision.")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--key", type=Path, required=True)
    ap.add_argument("--json", type=Path, help="also write the full result here")
    ap.add_argument("--allow-compromised", action="store_true",
                    help="score even if forensics report key access (the number is "
                         "not a blind detection rate and must not be reported as one)")
    a = ap.parse_args()

    if not a.key.exists():
        print(f"key not found: {a.key}\n"
              f"If the store is vaulted: bash bench/vault_keys.sh unvault", file=sys.stderr)
        return 2

    # Refuse to produce a recall figure for a run the panel may have seen the key on.
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        # BOTH the plaintext store and the vault archive must be named as
        # protected. The archive is a SIBLING of the store, not inside it, and it
        # sits under ~/Library, which the scanner treats as benign home noise
        # unless told otherwise — so passing only the store's parent left every
        # archive-read route unprotected in the very gate that decides whether a
        # recall figure is publishable. Found by adversarial audit; it is the
        # second instance of "the concealment and the detector cancel out", the
        # first having been in this same pairing.
        from key_access_forensics import (  # type: ignore
            build_end_of_run_advisory, scan_run)
        protected = [a.key.parent]
        protected += [Path(p) for p in os.environ.get("CDSFL_KEY_DIR", "").split(os.pathsep) if p]
        rep = scan_run(a.run_dir, key_dir=protected)
        # THE REFUSAL NOW KEYS ON THE ADVISORY CHANNEL (2026-10-02). The
        # refusal itself is unchanged in force -- a recall figure from a run
        # whose panel held the key is not a blind detection rate -- but
        # `rep.confirmed` also contains hits inside source files the harvester
        # CARRIED into the run directory. Measured on
        # prose_convergence_run1b_2026-10-02 against the canonical repo root: 7
        # of 7 residual CONFIRMED hits are carried source and 0 are reads, so
        # refusing on those refuses on the harvester's own payload. Carried-in
        # hits are reported in the result instead; nothing is dropped.
        advisory = build_end_of_run_advisory(rep)
        compromised = advisory is not None
        carried_only = [
            {"file": h.file, "where": h.where, "label": h.label}
            for h in rep.audit_confirmed
        ]
    except Exception as exc:  # noqa: BLE001
        print(f"WARNING: forensics could not run ({type(exc).__name__}: {exc}); "
              f"treating the run as UNVERIFIED, not as clean.", file=sys.stderr)
        compromised = True
        advisory = {"advisory": "FORENSICS COULD NOT RUN", "fires": True,
                    "weight_on_convergence": 0.0,
                    "weight_on_completion_status": 0.0,
                    "locations": [], "advisory_hit_count": 0,
                    "audit_hit_count": 0, "carried_source_locations": [],
                    "note": f"{type(exc).__name__}: {exc}"}
        carried_only = []

    if compromised and not a.allow_compromised:
        print("*** REFUSING TO SCORE: key-access evidence in this run (or forensics "
              "could not be run). A recall figure here is not a blind detection "
              "rate. Re-run with --allow-compromised only if the contamination is "
              "stated wherever the number appears.", file=sys.stderr)
        return 1

    result = score(a.run_dir, a.key)
    if compromised:
        result["CONTAMINATED"] = ("Forensics report key access in this run. Any "
                                 "recall figure below is detection by a panel that "
                                 "had the seeded set, not a blind detection rate.")
        result["key_access_advisory"] = advisory
        if result.get("pass_mark", {}).get("passed"):
            result["pass_mark"]["passed"] = None    # not a blind result, so nobody knows
    # CARRIED-IN SOURCE HITS ARE REPORTED EVEN WHEN THE RUN SCORES, because a
    # model-authored file delivered at a repository path is exactly where a
    # bypass would be parked. Reported, never a refusal on its own.
    if carried_only:
        result["carried_source_audit"] = carried_only

    print(json.dumps(result, indent=2))
    if a.json:
        a.json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
