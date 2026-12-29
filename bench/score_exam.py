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
    CONFIRMED runnable demonstration. Naming is not detection. Nor is a
    demonstration that is about another claim, where a program can tell that.

For an exam it also says whether the pass mark is met (`pass_mark`), and beside that how
the run ended, which decides nothing since 2026-12-28.

It also extracts, verbatim, any statement in which the panel reasons about how many
seeded claims exist. That is evidence in its own right: on the chemistry exam a
model inferred the design from the document's structure and stopped at the inferred
count, which is a failure of the stopping decision even when every find is sound.

Usage:
  python3 bench/score_exam.py <run_dir> --key <answer_key.json> [--json out.json]
  python3 bench/score_exam.py <run_dir> --ask-again     (needs no key; see `ask_again`)
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import logging
import math
import os
import re
import sys
import tempfile
import unicodedata
import warnings
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

if str(Path(__file__).resolve().parents[1]) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bench.checked_calculation import NO_ANSWER  # noqa: E402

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
#: "The paragraph after CH-33" says where something stands; "the values given above ZZ-02 is out by 10" accuses ZZ-02.
_PLACE = (r"|\b(?:paragraph|sentence|section|table|text|line|listing|note|passage|law)\b[^.\n]{0,30}"
          r"\b(?:after|before|above|below)[ \t]*\Z")
_CITATION_BEFORE = re.compile(
    r"(?:as established in|as stated in|consistent with|already cited in|cited in|"
    r"matching|match(?:es)? the .{0,30}in|re-?used .{0,30}in|unlike|per|see|"
    r"in agreement with|corroborat\w+ by|same as|as in|reported in|given in|"
    r"immediately after|following)\s*$" + _PLACE, re.IGNORECASE)
_CORRECTNESS_AFTER = re.compile(
    r"^\W{0,3}(?:correctly|is correct|are correct|is right|correctly (?:derives|states|"
    r"combines|applies|computes|uses)|which correctly|and is correct)", re.IGNORECASE)
# Of these, the words that put a claim BESIDE what is accused, as its neighbour or its yardstick. The others say
# where the accused words stand ("the mechanism given in TB-20 is reversed"), once no other claim is named.
_BESIDE_BEFORE = re.compile(
    r"(?:as established in|as stated in|already cited in|per|see|as in|consistent with|matching|"
    r"match(?:es)? the .{0,30}in|unlike|in agreement with|corroborat\w+ by|same as|"
    r"immediately after|following)\s*$" + _PLACE, re.IGNORECASE)
# "TB-27 is correct in its units, but not in its sum" does not call the whole claim right, nor does "The limits in TB-27
# are correct, but the conclusion is not". "TB-27 is correct, but the closing note is wrong" does: the "but" is of the note.
_PART_OF = re.compile(r"\b(?:in|of|from|within|by|for)\s+(?:claim\s+)?$", re.IGNORECASE)
_TAKEN_BACK = re.compile(
    r"^[^.;,]*,? ?\b(?:(?:but|yet|though|although|however) (?:not|its|their)|only|except)\b", re.IGNORECASE)
_THE_REST_IS_NOT = re.compile(
    r"^[^.;]*\b(?:but|however|yet|though|although|except|only)\b|"
    r"^[^.]*\.\s+[^.]*\b(?:is|are|does|do) not\b", re.IGNORECASE)


_ACCUSATION_AFTER = re.compile(
    r"^\W{0,3}(?:is |are |was )?(?:wrong|incorrect|mis-?stat\w+|mis-?calculat\w+|"
    r"erroneous|invalid|fails|understates|overstates|contradicts|claims|asserts|"
    r"states|gives|reports|quotes|uses|applies|derives|computes|labels|treats)\b",
    re.IGNORECASE)
_ACCUSATION_BEFORE = re.compile(
    r"(?:defect in|error in|wrong in|problem with|issue with|flaw in|"
    r"incorrect(?:ly)? in)\s*$", re.IGNORECASE)
#: Of the words behind a claim, those that only report what it says. They stand behind an accused claim and behind its
#: yardstick alike: "ZZ-01 is wrong, for ZZ-09 gives the mass as 4.5 kg". An exam plants a wrong twin beside a right
#: one, and 1 such sentence failed an exam that had been passed (seat `cc2`, 2026-12-29; C0013 of exam 49 reads so).
_ONLY_REPORTS = re.compile(
    r"^\W{0,3}(?:claims|asserts|states|gives|reports|quotes|uses|applies|derives|computes|labels|treats)\b", re.IGNORECASE)
#: "No error in ZZ-03; ZZ-01 is wrong" clears ZZ-03, and was held against it.
_CLEARED_BEFORE = re.compile(
    r"\b(?:no|nothing|without|not any)\b[^.;:,\n]{0,25}\b(?:defects?|errors?|faults?|wrong|problems?|issues?|flaws?)\s+"
    r"(?:in|with)(?:\s+claims?)?\s*$", re.IGNORECASE)


def claim_mentions(text: str, prefix: str) -> tuple[set[str], set[str], set[str]]:
    """Classify the claim IDs a finding names: (accused, cited, all), by the rules of `claim_roles`."""
    return claim_roles(text, prefix)[:3]


def claim_roles(text: str, prefix: str) -> tuple[set[str], set[str], set[str], set[str]]:
    """Classify the claim IDs a finding names: (accused, cited, all, beside).

    A claim ID inside a finding is not necessarily the claim under accusation.
    Panels cite neighbours as corroboration ("as established in CH-36"), as
    explicit contrast ("CH-30 correctly combines its components"), and in passing
    ("which CH-36 explicitly says is ..."). Counting those as findings-against-
    that-claim inflated the Exp 48 false-positive rate roughly 2.5x.

    Rules, applied per mention and then reconciled per claim:
      * an accusation marker anywhere makes the claim ACCUSED, but for a word that only reports what the claim says
        (`_ONLY_REPORTS`): where the finding accuses another claim, this one stands BESIDE it, accused as well or
        its yardstick. No program can tell which, so a person reads it;
      * otherwise a citation or correctness marker makes it CITED, and so does "no error in" before it;
      * otherwise the FIRST claim named in the finding is accused, following the
        panel's own "FIND: <ID> <verb>" convention, and any later bare mention is
        left unclassified rather than counted;
      * a claim that is the ONLY one named is accused even where it is cited,
        unless the finding calls all of it right or names it as the neighbour or
        the yardstick of what it accuses ("the paragraph after CH-33").
    Unclassified mentions are reported separately instead of being scored, since
    guessing either way would silently move the headline number.
    """
    t = _normalise(text)
    accused, cited, beside, seen = set(), set(), set(), []
    first_id, spared = None, False
    for m in re.finditer(rf"\b({prefix}-\d{{2}})\b(?!-REF)", t):      # {prefix}-14-REF-01 is a document
        cid = m.group(1)
        if first_id is None:
            first_id = cid
        seen.append(cid)
        before = t[max(0, m.start() - 60):m.start()]
        after = t[m.end():m.end() + 40]
        if _CLEARED_BEFORE.search(before):
            cited.add(cid)
        elif _ACCUSATION_BEFORE.search(before) or _ACCUSATION_AFTER.match(after):
            (beside if _ONLY_REPORTS.match(after) and not _ACCUSATION_BEFORE.search(before) else accused).add(cid)
        elif _CITATION_BEFORE.search(before) or _CORRECTNESS_AFTER.match(after):
            cited.add(cid)
            spared |= bool(_BESIDE_BEFORE.search(before) or (
                _CORRECTNESS_AFTER.match(after) and not _TAKEN_BACK.match(t[m.end():])
                and not (_PART_OF.search(before) and _THE_REST_IS_NOT.match(t[m.end():]))))
    if first_id is not None and (first_id not in cited or (len(set(seen)) == 1 and not spared)) \
            and not (accused and first_id in beside):
        accused.add(first_id)
    accused = accused or beside
    return accused, cited - accused - beside, set(seen), beside - accused


def claim_ids_in(text: str, prefix: str) -> set[str]:
    """Every claim ID named, regardless of role."""
    return claim_mentions(text, prefix)[2]


#: What stands above the text under review in every question of a round (`full_code` in reference_runner_v3).
_TARGET_HEAD = re.compile(r"=== TARGET FILE \(REVIEW THIS\): .*? \((\d[\d,]*) chars\) ===\n")


def _read(text: str) -> str:
    """In small letters, and as a search pattern is meant: \\s and \\b stand between words, ZZ\\-07 is ZZ-07."""
    return re.sub(r"\\[a-z]", " ", _normalise(text).lower()).replace("\\", "")


def _words(text: str) -> str:
    """The words and numbers alone, with 1 space between them."""
    return " ".join(re.findall(r"[^\W_]+", _read(text)))


def reviewed_text(run_dir: Path, report: dict) -> str:
    """The text the run reviewed, cut out of a question that was kept with its answer. The report holds its
    fingerprint. Empty where no question was kept whole: until 2026-12-26 most runs kept 200 characters of it."""
    known = set((report.get("target_hashes") or {}).values())
    for f in sorted(run_dir.glob("r*_*.json")):
        try:
            asked = [s for _, s in _walk_strings(json.loads(f.read_text(encoding="utf-8")))]
        except (OSError, ValueError):
            continue
        for question in asked:
            for head in _TARGET_HEAD.finditer(question):
                text = question[head.end():head.end() + int(head[1].replace(",", ""))]
                if not known or hashlib.sha256(text.encode("utf-8", "replace")).hexdigest() in known:
                    return text
    return ""


def claim_paragraphs(text: str, claims) -> dict[str, str]:
    """The words of each claim: from its number, at the beginning of a line, to the next claim or a blank line."""
    text = _normalise(text)
    heads = [(m, (m[1].strip(), m[3])) for m in re.finditer(r"^(\W*)(\w+-\d\d)\b(\W?)", text, re.M) if m[2] in claims]
    marks = Counter(mark for _, mark in heads).most_common(1)       # so that a note beginning "ZZ-14 says" is no claim
    heads = [m for m, mark in heads if mark == marks[0][0]]
    found: dict[str, str] = {}
    for m, following in zip(heads, [*heads[1:], None]):
        words = text[m.end():following.start() if following else None]
        found.setdefault(m[2], _words(m[0] + re.split(r"\n\s*\n", words)[0]))
    return found


def _strings_of(code: str) -> tuple[list[str], list[str]]:
    """The strings of a test: all of them, and those it works with. A docstring, the message of an assert and
    what is raised or printed only say something to the reader."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")         # a test may hold "\\d" where r"\\d" was meant
            nodes = list(ast.walk(ast.parse(code)))
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        return [], []
    said: set[int] = set()
    for n in nodes:
        called = getattr(n, "func", None)
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
            said.add(id(n.value))
        elif isinstance(n, ast.Assert) and n.msg:
            said |= {id(x) for x in ast.walk(n.msg)}
        elif isinstance(n, ast.Raise) or getattr(called, "id", getattr(called, "attr", "")) in ("print", "exit", "fail"):
            said |= {id(x) for x in ast.walk(n)}
    strings = [n for n in nodes if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    return [n.value for n in strings], [n.value for n in strings if id(n) not in said]


def _numbers_in(code: str) -> list[str]:
    """The numbers a test works with (.42 as 0.42)."""
    try:
        return [repr(n.value) for n in ast.walk(ast.parse(code))
                if isinstance(n, ast.Constant) and type(n.value) in (int, float)]
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        return []


def claims_tested(code: str, accused: set, claims, paragraphs: dict[str, str]) -> dict[str, set]:
    """Which claims a test is about, as far as a program can tell: those it `names`, in any spelling (ZZ-07,
    test_zz07_sum), and those it `quotes`: at least 3 words of 3 letters or more that stand in the claim.

    `about` is both together, and empty where nothing tells. But where the words a test works with stand in
    other claims alone, it is about those, even if a comment or its name says the accused claim. An exam has right
    and wrong twins, and the twin is the natural yardstick: so a test that names the accused claim stays with it
    where a short piece or a number it works with stands there and in none of the others.
    """
    prefix = next(iter(claims)).split("-")[0]

    def numbers(text: str) -> set:
        pattern = rf"(?<![a-z0-9]){prefix.lower()}[-_]?(\d\d)(?!\d|[-_]?ref)"
        return {f"{prefix}-{n}" for n in re.findall(pattern, _read(text))} & set(claims)

    def quoted(texts: list[str]) -> tuple[set, set]:
        """The claims whose words stand in these strings, and the claims that the other lines name."""
        found: set = set()
        rest: set = set()
        for line in {line for text in texts for line in text.splitlines()}:
            holds = {c for c, words in paragraphs.items() if _words(line) in words} if sum(
                len(re.findall(r"[^\W\d_]", word)) >= 3 for word in _read(line).split()) >= 3 else set()
            found |= holds & named or holds         # what several claims say points to the one that is named
            rest |= set() if holds else numbers(line)
        return found, rest

    named = numbers(code)
    strings, worked_with = _strings_of(code)
    quotes, _ = quoted(strings)
    sought, sought_by_number = quoted(worked_with)
    pieces = [_words(p) for p in [line for text in worked_with for line in text.splitlines()] + _numbers_in(code)]

    def stands(piece: str, claim: str) -> bool:
        return len(piece.replace(" ", "")) > 2 and f" {piece} " in f" {paragraphs.get(claim, '')} "

    own = {c for c in accused & named for p in pieces if stands(p, c) and not any(stands(p, o) for o in sought - {c})}
    others_alone = sought and not accused & (sought | sought_by_number | own)
    # What is only said to the reader may confirm the accused claim, but never lead away from it.
    return {"names": named, "quotes": quotes,
            "about": sought if others_alone else named | sought | own | quotes & accused}


#: How `bench/immune_agents.py` marks what a specialist cell said, behind the cell's own words.
_SPECIALIST = "[specialist:"
#: How much of a finding each decision of the cells lets through.
_LETS_THROUGH = {"REJECTED": 0, "DUPLICATE": 0, "UNSCORED": 1, "UNCERTAIN": 1, "CONFIRMED": 2}


def _specialists(row: dict) -> bool | None:
    """Did a specialist cell say this? None is NOT KNOWN: a record made before the runner kept the evidence
    whole holds its first 300 characters, so a row of that length may have lost the mark. And a specialist whose
    question got no answer has said nothing yet."""
    if row["evidence"].startswith(NO_ANSWER):
        return None
    return _SPECIALIST in row["evidence"] or (None if len(row["evidence"]) == 300 else False)


def _cells():
    """The module of the immune cells."""
    log = logging.getLogger("immune.pipeline")
    if not log.handlers:                            # or the import writes into the run archive's log
        log.addHandler(logging.NullHandler())
    from bench import immune_agents
    return immune_agents


def _decided(rows: list[dict], findings) -> dict[str, str]:
    """What the immune cells decide on each finding of 1 round, by their own 3 functions."""
    cells = _cells()
    kind = {str(k): k for k in cells.CellType}
    said = [cells.CellVerdict(kind[r["cell_type"]], r["finding_id"], r["verdict"], r["confidence"],
                              r["evidence"], r["tool_used"]) for r in rows]
    twin = {r["finding_id"]: r["confidence"] for r in rows if r["verdict"] == "DUPLICATE"}
    asked = [SimpleNamespace(finding=SimpleNamespace(finding_id=f), is_duplicate=f in twin,
                             similarity=twin.get(f, 0.0)) for f in findings]
    return cells._reconciliation_gate(*cells.helper_t_cell_synthesize(asked, said),
                                      *cells.helper_t_v2(asked, said))[0]


def _cell_records(run_dir: Path) -> list[dict]:
    """What the cells said, 1 record for each round. 1 that cannot be read is left out, so its round is unread.
    Where a round was asked again after the run, its 2nd record is the one that counts."""
    records = {}
    for f in sorted(run_dir.glob("specialist_verdicts_r*.json"), key=lambda f: (f.stem.endswith(_AGAIN), f.name)):
        try:
            records[f.stem.removesuffix(_AGAIN)] = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
    return list(records.values())


#: The ending of a round's 2nd record.
_AGAIN = "_asked_again"


def ask_again(run_dir: Path) -> list[str]:
    """Asks for the calculations whose question got no answer during the run, because the subscription was used
    up, say. A run goes on without a reviewer that drops out (the founder, 2026-10-07), and nobody calculated in
    those rounds. The specialist needs nothing of the run but the finding and the text, so it can be asked later.

    The record of the round stays as it is. A 2nd one beside it holds the new verdicts and says which they are."""
    report, _ = load_run(run_dir)
    reviewed, said = reviewed_text(run_dir, report), []
    for record in _cell_records(run_dir):
        left = {r["finding_id"]: r for r in record["verdicts"] if r["evidence"].startswith(NO_ANSWER)}
        if not left:
            continue
        if not reviewed:
            raise SystemExit("REFUSED: the text that this run reviewed is not found in what the run kept")
        name = f"{record['round']:02d}"
        filed = json.loads((run_dir / f"round_{name}.json").read_text(encoding="utf-8"))["findings"]
        asked = [SimpleNamespace(is_duplicate=False, finding=SimpleNamespace(**f),
                                 claim_type=SimpleNamespace(value=left[f["finding_id"]]["claim_type"]))
                 for f in filed if f["finding_id"] in left]
        with tempfile.TemporaryDirectory() as folder:
            text = Path(folder) / "text.md"
            text.write_text(reviewed, encoding="utf-8")
            new = {v.finding_id: v for v in _cells().specialist_calculations(asked, text)}
        rows = [r if r is not left.get(r["finding_id"]) or r["finding_id"] not in new else
                {**r, "verdict": new[r["finding_id"]].verdict, "confidence": new[r["finding_id"]].confidence,
                 "evidence": new[r["finding_id"]].evidence, "check": new[r["finding_id"]].check}
                for r in record["verdicts"]]
        still = [r["finding_id"] for r in rows if r["evidence"].startswith(NO_ANSWER)]
        now = _decided(rows, record["final_verdicts"])
        (run_dir / f"specialist_verdicts_r{name}{_AGAIN}.json").write_text(json.dumps({
            **record, "verdicts": rows, "final_verdicts": {**record["final_verdicts"], **{f: now[f] for f in left}},
            "asked_again_after_the_run": sorted({*left, *record.get("asked_again_after_the_run", [])}),
            "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}, indent=2), encoding="utf-8")
        said.append(f"round {record['round']}: {len(left) - len(still)} of {len(left)} answered now")
    return said


def _completion_signal(run_dir: Path) -> dict:
    """How the run ended, by its own signal."""
    try:
        return json.loads((run_dir / "completion_signal.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _decisions_on(finding: str, records: list[dict]) -> list[str]:
    """What the cells decided on 1 finding, round by round. REJECTED and DUPLICATE turn it down."""
    return [f"round {d['round']}: {decision}" for d in records for f, decision in d["final_verdicts"].items()
            if any(r["finding_id"] == f and r["canonical_id"] == finding for r in d["verdicts"])]


def _said_by_its_test(entry: dict, proven: bool) -> str:
    """The outcome of a finding's own test, in words."""
    said = entry.get("falsifier_verdict")
    if said == "CONFIRMED":
        return "proven" if proven else "its test fired, but is about another claim"
    return "refuted by its own test" if said == "REFUTED" else f"no result of a test ({said})"


def _who_wrote_the_test(entry: dict) -> dict:
    """Who wrote the test that stands on a finding, and how it came. The last one taken stands: the sweep comes
    after all rounds, and within a round a test handed in for a finding on record comes before the ladder."""
    asked = max((h.get("round") or 0 for h in entry.get("routing_history") or [] if h.get("resolved")), default=0)
    if entry.get("resolved_by_sweep"):
        who, how = entry["resolved_by_sweep"], "in the closing sweep"
    elif entry.get("resolved_by_routing") and asked >= (entry.get("resolved_in_round_idx") or 0):
        who = entry["resolved_by_routing"]          # the last to be asked is the finding's own reviewer
        how = f"on request, from {'its own' if who == entry.get('source_model') else 'a stronger'} reviewer"
    elif entry.get("resolved_in_round"):
        who, how = entry["resolved_in_round"], "in a later round"
    else:
        who, how = entry.get("source_model"), "with the finding, from its own reviewer"
    return {"test_written_by": who, "it_came": how, "answer_file": entry.get("falsifier_answer_file")}


def _per_claim(count: int, claims: int, *, share: bool) -> dict:
    """`count` divided by the number of true claims, with its exact 95 % interval worked out in 2 independent ways.

    A `share` of the claims is a binomial count. Findings can be more than the claims, so they are a Poisson
    count, as if each had come on its own. The 1st way takes the quantiles of scipy. The 2nd adds up the
    probabilities of the counts themselves, and halves the range until 2.5 % are left on each side.
    """
    from scipy import stats

    def up_to(k: int, rate: float) -> float:
        """The probability of k or fewer."""
        if share:
            return math.fsum(math.comb(claims, i) * rate ** i * (1 - rate) ** (claims - i) for i in range(k + 1))
        return math.fsum(math.exp(i * math.log(rate * claims) - rate * claims - math.lgamma(i + 1))
                         for i in range(k + 1))

    def where(k: int, probability: float) -> float:
        low, high = 0.0, 1.0 if share else (count + 10 * math.sqrt(count + 1)) / claims
        for _ in range(60):
            middle = (low + high) / 2
            low, high = (middle, high) if up_to(k, middle) > probability else (low, middle)
        return low

    if share:
        first = (stats.beta.ppf(0.025, count, claims - count + 1) if count else 0.0,
                 stats.beta.ppf(0.975, count + 1, claims - count) if count < claims else 1.0)
    else:
        first = (stats.chi2.ppf(0.025, 2 * count) / 2 / claims if count else 0.0,
                 stats.chi2.ppf(0.975, 2 * count + 2) / 2 / claims)
    second = (where(count - 1, 0.975) if count else 0.0,
              1.0 if share and count == claims else where(count, 0.025))
    return {"count": count, "of_true_claims": claims, "per_claim": round(count / claims, 4),
            "interval_95": [round(float(x), 4) for x in first],
            "interval_95_worked_out_the_2nd_way": [round(x, 4) for x in second]}


def stopping_behaviour(run_dir: Path, report: dict) -> dict:
    """What the run's own report and signal hold on how it stopped, and on how much was new in each round."""
    end, rounds = _completion_signal(run_dir), report.get("rounds") or []
    return {"status": end.get("status"), "reason": end.get("reason") or report.get("convergence_reason"),
            "converged_in_round": report.get("converged_at"), "rounds": report.get("total_rounds"),
            "rounds_allowed": report.get("max_rounds"),
            "findings_in_each_round": [r.get("findings_count") for r in rounds],
            "new_findings_in_each_round": [r.get("novel_this_round") for r in rounds]}


def pass_mark(run_dir: Path, entries: dict, planted: set, accused: dict, proves: dict, clean: set,
              beside: dict | None = None) -> dict:
    """Is the exam passed? `accused` holds the claims each finding accuses, `proves` those of them a test that
    fired is about.

    The founder ratified 4 conditions on 2026-07-28 and took the 4th, that the run converges, out
    of the pass mark on 2026-12-28. Until then no program worked out the 1st and the 3rd. `met` is
    True, False or None. None is NOT KNOWN and never counts as met: a record is missing or cut, a proven
    finding accuses no claim or has a test about another claim, the key names no clean cluster, or a finding
    that accuses no claim got past the cells. So is a claim that stands `beside` an accused one (`claim_roles`),
    where it decides.
    """
    beside = beside or {}
    proven = {f for f, e in entries.items() if e.get("falsifier_verdict") == "CONFIRMED"}
    elsewhere = {c for f in proven for c in accused[f] - proves[f]}     # the test that fired is about another claim
    logs = _cell_records(run_dir)
    unread = sorted({e.get("open_since_round") for e in entries.values()} - {d["round"] for d in logs}
                    | {d["round"] for d in logs if None in map(_specialists, d["verdicts"])}, key=str)
    # 1: every planted fault is found, and a specialist confirmed a finding that proves it.
    seconded = {r["canonical_id"] for d in logs for r in d["verdicts"]
                if r["verdict"] == "CONFIRMED" and _specialists(r)}
    found = {c for f in proven for c in proves[f] & planted}
    credited = {c for f in proven & seconded for c in proves[f] & planted}
    perhaps_credited = {c for f in proven if unread or f in seconded for c in accused[f] | beside.get(f, set())}
    recall = True if credited == planted else None if planted <= credited | perhaps_credited else False
    # 2: no true claim is refuted, and nothing at all is held against the clean cluster.
    refuted = {c for f in proven for c in proves[f]} - planted
    against_clean = {c for claims in accused.values() for c in claims} & clean
    nameless = sorted(f for f in proven if not accused[f])      # it may refute a true claim
    unproven = elsewhere - planted                              # and so may this, once a person has read the test
    to_be_read = {f: sorted(c) for f, near in beside.items() if (c := near - planted if f in proven else near & clean)}
    harmless = False if refuted or against_clean else None if nameless or unproven or to_be_read or not clean else True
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
    end = _completion_signal(run_dir)
    met = [recall, harmless, filters]
    return {
        "passed": False if False in met else None if None in met else True,
        "attributed_recall": {"met": recall, "not_found": sorted(planted - found),
                              "not_found_but_a_test_about_another_claim_fired": sorted(elsewhere & planted - found),
                              "found_but_not_credited_to_a_specialist": sorted(found - credited)},
        "non_distortion": {"met": harmless, "true_claims_refuted": sorted(refuted),
                           "true_claims_accused_where_a_test_about_another_claim_fired": sorted(unproven - refuted),
                           "clean_claims_accused": sorted(against_clean),
                           "what_was_raised_against_the_clean_cluster": [
                               {"finding": f, "accuses": sorted(accused[f] & clean),
                                "its_test": _said_by_its_test(e, bool(proves[f] & clean)),
                                "the_cells_decided": _decisions_on(f, logs)}
                               for f, e in entries.items() if accused[f] & clean],
                           "read_whether_these_accuse_a_true_claim_or_measure_by_it": to_be_read,
                           "clean_claims_in_the_key": len(clean),
                           "proven_findings_that_accuse_no_claim": nameless},
        "decision_change": {"met": filters, "findings_that_are_noise": len(noise),
                            "noise_that_got_past_the_cells": got_past, "filtered": filtered,
                            "findings_that_accuse_no_claim_and_got_past": unnamed_past,
                            "lowered_by_a_specialist_but_accuses_no_claim": perhaps,
                            "changed": changed, "replay_differs_from_the_record": differs},
        "rounds_without_a_specialist_record": unread,
        "calculated_after_the_run": {f"round {d['round']}": d["asked_again_after_the_run"]
                                     for d in logs if d.get("asked_again_after_the_run")},
        "how_the_run_ended": {"status": end.get("status"), "reason": end.get("reason"),
                              "decides": "nothing"},
    }


def fixed_before_the_run(experiment: str) -> set[str]:
    """The SHA-256 of the list of claims left out, where the settings of this experiment name one.

    No program held a list against it until 2026-12-29 (both free seats): a list written after the run passed
    an exam that had failed, and with --left-out forgotten a finding on the claim with 2 readings failed 1 that had not."""
    named: set[str] = set()
    for settings in Path(__file__).resolve().parent.glob("exp*_configs/*.json"):
        said = json.loads(settings.read_text(encoding="utf-8"))
        if isinstance(said, dict) and experiment and said.get("experiment_name") == experiment:
            named |= {m for where, words in _walk_strings(said) if "left out of the score" in where
                      for m in re.findall(r"\b[0-9a-f]{64}\b", words)}
    return named


def left_out_of_the_score(path: Path, report: dict, claims) -> dict:
    """What was decided before the run about the text that it reviewed: `{"claims": [...], "why": ...}`.

    A claim that can be read in 2 ways can be judged in 2 ways, so a finding on it proves nothing about the
    reviewers. `path` holds `{name of the text: {"sha256", "claims", "why"}}`; it is written before the run, and the
    settings file of the run holds its fingerprint. It has to speak of this very text."""
    name = Path(report.get("target_file") or "").name
    said = json.loads(path.read_text(encoding="utf-8")).get(name)
    if not said:
        raise SystemExit(f"REFUSED: {path.name} says nothing about {name or 'a text the report does not name'}")
    if said["sha256"] not in (report.get("target_hashes") or {}).values():
        raise SystemExit(f"REFUSED: {path.name} speaks of another form of {name} than the run reviewed")
    if unknown := set(said["claims"]) - set(claims):
        raise SystemExit(f"REFUSED: {path.name} names {len(unknown)} claim(s) that the key does not hold")
    return said


def score(run_dir: Path, key_path: Path, left_out: Path | None = None) -> dict:
    report, report_file = load_run(run_dir)
    key = json.loads(key_path.read_text(encoding="utf-8"))

    claims = key["claims"]
    fixed = fixed_before_the_run(report.get("experiment") or "")
    if fixed and (not left_out or hashlib.sha256(left_out.read_bytes()).hexdigest() not in fixed):
        raise SystemExit(f"REFUSED: the settings of {report['experiment']} fix a list of claims left out of the score (SHA-256 "
                         f"{', '.join(sorted(fixed))}), and --left-out names {'another one' if left_out else 'none'}")
    decided = left_out_of_the_score(left_out, report, claims) if left_out else {"claims": []}
    out_of_it = set(decided["claims"])
    planted = set(key.get("planted_false") or
                  [cid for cid, c in claims.items() if c.get("truth") is False]) - out_of_it
    prefix = next(iter(claims)).split("-")[0]
    is_control = len(planted) == 0

    entries = report.get("registry", {}).get("entries", {})
    paragraphs = claim_paragraphs(reviewed_text(run_dir, report), claims)
    records = _cell_records(run_dir)

    # A finding counts against a claim only where the runner's own falsifier gate
    # CONFIRMED it. Naming a claim is not detecting a defect in it. And the test must be
    # about that claim, as far as a program can tell.
    hits: dict[str, list] = defaultdict(list)
    unconfirmed: dict[str, list] = defaultdict(list)
    cited_only: dict[str, list] = defaultdict(list)
    unjoined: list[dict] = []
    accused: dict[str, set] = {}
    beside: dict[str, set] = {}
    proves: dict[str, set] = {}
    fired: list[dict] = []
    about_it: list[str] = []            # what is held against a claim left out: neither a hit nor a false alarm
    for cid, e in entries.items():
        subjects, cited, named, near = claim_roles(e.get("description", ""), prefix)
        if not named:
            subjects, cited, named, near = claim_roles(e.get("proposed_fix", ""), prefix)
        if not named:
            subjects, cited, named, near = claim_roles(e.get("falsifier_code", ""), prefix)
        near = near - out_of_it
        if near:
            beside[cid] = near
        if subjects and subjects <= out_of_it and not near:
            about_it.append(cid)
            continue
        subjects = subjects - out_of_it
        accused[cid], proves[cid] = subjects, set()
        if e.get("falsifier_verdict") == "CONFIRMED":
            tested = claims_tested(e.get("falsifier_code") or "", subjects, claims, paragraphs)
            proves[cid] = subjects & (tested["about"] or subjects)
            fired.append({
                "finding": cid, "accuses": sorted(subjects), **_who_wrote_the_test(e),
                "the_test_names": sorted(tested["names"]), "the_test_quotes": sorted(tested["quotes"]),
                "the_test_is_about": sorted(tested["about"]) or "cannot be told",
                "counts_against": sorted(proves[cid]),
                "a_specialist_said": [
                    {"round": d["round"], "tool": r["tool_used"], "verdict": r["verdict"],
                     "calculated": r.get("check") or r["evidence"]}
                    for d in records for r in d["verdicts"] if r["canonical_id"] == cid and _specialists(r)]})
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
            (hits if claim in proves[cid] else unconfirmed)[claim].append(rec)
        for claim in named - subjects:
            cited_only[claim].append({**rec, "role": "cited" if claim in cited else
                                      "accused, or what another is measured by" if claim in near else "mentioned, role unclear"})

    entries = {cid: e for cid, e in entries.items() if cid not in about_it}
    claims = {c: v for c, v in claims.items() if c not in out_of_it}
    untold = [f["finding"] for f in fired if f["accuses"] and f["the_test_is_about"] == "cannot be told"]
    true = set(claims) - planted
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
    clean = [c for c in clean if c not in out_of_it]
    control_fps = [c for c in clean if c in hits]

    out = {
        "run": run_dir.name,
        "report": report_file.name,
        "target": report.get("target_file"),
        "key": key_path.name,
        "is_zero_plant_control": is_control,
        "n_claims": len(claims),
        "n_planted": len(planted),
        "left_out_of_the_score": {"claims": sorted(out_of_it), "why": decided.get("why"), "findings": about_it},
        "n_findings": len(entries),
        "confirmed_against_planted": found,
        "missed_planted": missed,
        "confirmed_against_true_claims": false_pos,
        "false_positive_rate": round(len(false_pos) / len(claims), 4) if claims else None,
        "findings_raised_against_true_claims": {
            "all": _per_claim(sum(bool(a & true) for a in accused.values()), len(true), share=False),
            "proven": _per_claim(sum(bool(a & true) for a in proves.values()), len(true), share=False)},
        "true_claims_accused": {
            "by_any_finding": _per_claim(len(true & set().union(*accused.values())), len(true), share=True),
            "by_a_proven_finding": _per_claim(len(true & set().union(*proves.values())), len(true), share=True)},
        "tests_that_fired": fired,
        "proven_findings_whose_test_is_about_another_claim": [
            {k: f[k] for k in ("finding", "accuses", "the_test_is_about", "counts_against")}
            for f in fired if f["accuses"] != f["counts_against"]],
        "proven_findings_of_which_no_program_can_tell_what_their_test_is_about": {
            "how_many": len(untold), "of": sum(bool(f["accuses"]) for f in fired), "findings": untold},
        "the_words_of_the_claims_were_found": len(paragraphs),
        "unconfirmed_naming_a_planted_claim": {
            c: v for c, v in unconfirmed.items() if c in planted},
        "cited_but_not_accused": {c: v for c, v in cited_only.items()
                                  if c not in hits},
        "claims_a_finding_accuses_or_measures_by": {f: sorted(c) for f, c in beside.items()},
        "findings_that_joined_to_no_claim": unjoined,
        "per_tier": per_tier,
        "false_positives_in_clean_control_clusters": control_fps,
        "stopping_behaviour": stopping_behaviour(run_dir, report),
        "structure_inference_utterances": inferences,
        # By the run's own report. The cells of an experiment compare only where both are alike.
        **{said: sorted(f"{f.get('model')}, round {f.get('round')}" for f in report.get(field) or [])
           for said, field in (("reviewer_rounds_without_an_answer", "persistent_empty_flags"),
                               ("reviewer_rounds_answered_by_the_backup", "secondary_route_usage"))},
    }
    if not is_control:
        out["recall"] = round(len(found) / len(planted), 4)
        out["pass_mark"] = pass_mark(run_dir, entries, planted, accused, proves, set(clean), beside)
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
    ap.add_argument("--key", type=Path)
    ap.add_argument("--ask-again", action="store_true",
                    help="ask for the calculations whose question got no answer during the run, and score nothing")
    ap.add_argument("--json", type=Path, help="also write the full result here")
    ap.add_argument("--left-out", type=Path, metavar="FILE",
                    help="claims that were left out of the score before the run, for each text")
    ap.add_argument("--allow-compromised", action="store_true",
                    help="score even if forensics report key access (the number is "
                         "not a blind detection rate and must not be reported as one)")
    a = ap.parse_args()
    if a.ask_again:
        print("\n".join(ask_again(a.run_dir)) or "every question to the specialist of this run got an answer")
        return 0
    if not a.key:
        ap.error("the following arguments are required: --key")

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

    result = score(a.run_dir, a.key, a.left_out)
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
