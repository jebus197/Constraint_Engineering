"""Simulated-run artefacts must never wear a bare vendor name.

WHAT THIS PINS
--------------
Founder ruling 2026-08-08 amends the earlier simulated-agent naming rule.
Simulated panel members are named ``CC2-SIM``, ``Codex-SIM``, ``Gemini-SIM``,
``DeepSeek-SIM``, ``ChatGPT-SIM``. The ``-SIM`` suffix carries useful role
information, and it may never be dropped — not in labels, finding IDs, report
fields, log directories, notes or commit messages.

The risk the suffix creates is a summariser dropping it, which reproduces the
2026-08-04 provenance failure: a five-agent simulated bench was labelled with the
real panel's names, results were reported as though vendors had produced them, and
the same 24 hours contained a REAL five-model panel under the same five names. Two
panels in the record that a reader could not tell apart. A result attributed to a
model that never produced it is, downstream, indistinguishable from a fabricated
one.

THE VENDOR LIST IS DERIVED, NOT HARDCODED
-----------------------------------------
Tokens come from the panel roster table in ``.claude/CLAUDE.md`` (the "Model Confer
Dispatch (combinable)" table). A panel rotation therefore cannot silently defeat
this check — swap Gemini for Mistral in the roster and Mistral becomes guarded on
the next run. ``test_rotation_cannot_defeat_the_check`` proves that property
against a synthetic roster.

Derivation rule, per roster row: guard the command alias upper-cased and the first
word of the Model column, keeping tokens of three or more characters. On the
2026-05-10 roster that yields CC2, CGPT, Claude, Codex, Gemini, ChatGPT, DeepSeek —
a superset of the five mandated bases. The two-letter aliases (``cx``, ``ge``,
``ds``) are dropped deliberately: they are worth little (a summariser writes
"Gemini", not "ge") and they collide with ordinary text.

TWO MEASURED DESIGN DECISIONS, BOTH OF WHICH REFUTE THE OBVIOUS IMPLEMENTATION
------------------------------------------------------------------------------
1. **"Content mentions the word simulated" is NOT a usable predicate.** Measured
   2026-08-08: 108 files under ``bench/logs/`` contain that word, and essentially
   all of them are REAL panel runs in which a model wrote prose like "(Simulated)
   The defect is present…". Those runs legitimately carry bare vendor names in
   their own filenames (``round7_deepseek_*.json``, ``r1_gemini_*.json``), so a
   substring predicate would turn this guard red across the entire real archive on
   its first run, and the repair would be an exclusion list — i.e. a dead guard.
   The predicate here requires a STRUCTURAL self-declaration instead: a name
   marker, a ``SIM-x`` panel label, a ``-SIM`` suffix, a ``simulated_bench``
   reference, or an explicit ``"simulated": true``-style key. Measured against the
   same archive: zero false selections. ``test_prose_mention_is_not_a_simulated_
   artefact`` pins that so nobody later "fixes" the predicate into over-matching.

2. **A bare vendor token in free prose is NOT a violation; a vendor token in a
   LABEL POSITION is.** ``bench/tools/simulated_bench.py`` contains bare
   ``Claude``, ``Codex`` and ``Gemini`` — inside the docstring that explains the
   2026-08-04 failure. A free-text scan would go red on the institutional memory
   of the very rule it enforces, and the "fix" would be to delete the explanation.
   So violations are only raised where an identity actually gets attached: path
   segments, JSON values under identity keys, Python string literals bound to
   identity keywords / dict keys / names (via AST, so comments and docstrings are
   structurally invisible), and identity-shaped key/value or label constructs in
   other text.

KNOWN BOUNDARY, STATED RATHER THAN HIDDEN
-----------------------------------------
A simulated artefact that carries no marker at all is indistinguishable from a real
run and will not be scanned. That residual is inherent: real runs are *supposed* to
carry bare vendor names. It is bounded by ``bench/tools/simulated_bench.py`` being
in scope unconditionally, and by any file under a name-marked directory being in
scope.

FAILURE IS LOUD, INCLUDING THE FAILURE TO CHECK
-----------------------------------------------
An unparseable roster is a hard FAIL, never a skip — a guard that cannot derive
what it protects is blind, and a blind guard that passes is this project's
signature defect. An empty artefact set skips, but warns as well, so it surfaces
rather than reading as a pass.
"""

from __future__ import annotations

import ast
import json
import re
import sys
import warnings
from pathlib import Path
from typing import Any, Iterable, List, NamedTuple, Sequence, Set, Tuple

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
ROSTER_DOC = REPO_ROOT / ".claude" / "CLAUDE.md"
LOGS_DIR = REPO_ROOT / "bench" / "logs"
SIM_TOOL = REPO_ROOT / "bench" / "tools" / "simulated_bench.py"
DIRECTIVE_DOC = (REPO_ROOT / "bench" / "directives" / "universal"
                 / "cdsfl_core_formal.md")

REQUIRED_SUFFIX = "-SIM"

# The five bases the founder named on 2026-08-08. Asserted as a SUBSET of what the
# roster derivation produces — they are a floor on correctness, not the source.
MANDATED_BASES = {"CC2", "Codex", "Gemini", "DeepSeek", "ChatGPT"}


# ─────────────────────────── roster derivation ────────────────────────────────

class RosterParseError(AssertionError):
    """The roster could not be read. Never downgrade this to a skip."""


_TABLE_HEADER = re.compile(r"^\|\s*cmd\s*\|\s*model\s*\|", re.I)
_SEPARATOR_CELL = set("-: ")
_LEADING_WORD = re.compile(r"[A-Za-z][A-Za-z0-9]*")
_TOKEN_SHAPE = re.compile(r"^[A-Za-z][A-Za-z0-9]*$")
_MIN_TOKEN_LEN = 3
_MIN_ROSTER_ROWS = 3


def parse_panel_roster(text: str) -> List[Tuple[str, str]]:
    """Return [(cmd, model)] from the dispatch table. Empty means parse failure."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if not _TABLE_HEADER.match(line.strip()):
            continue
        rows: List[Tuple[str, str]] = []
        for raw in lines[i + 1:]:
            stripped = raw.strip()
            if not stripped.startswith("|"):
                break
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if len(cells) < 2:
                break
            if all(set(c) <= _SEPARATOR_CELL for c in cells if c):
                continue                                   # markdown rule row
            cmd = cells[0].strip("`").strip()
            model = cells[1].strip("`").strip()
            if cmd and model:
                rows.append((cmd, model))
        if rows:
            return rows
    return []


def roster_vendor_tokens(rows: Sequence[Tuple[str, str]]) -> Set[str]:
    """Guarded tokens: the alias upper-cased plus the Model column's first word."""
    tokens: Set[str] = set()
    for cmd, model in rows:
        candidates = {cmd.upper()}
        lead = _LEADING_WORD.match(model)
        if lead:
            candidates.add(lead.group(0))
        for tok in candidates:
            if len(tok) >= _MIN_TOKEN_LEN and _TOKEN_SHAPE.match(tok):
                tokens.add(tok)
    return tokens


def load_vendor_tokens() -> Set[str]:
    """Derive the guarded vendor list, failing loudly at every blind spot."""
    if not ROSTER_DOC.exists():
        raise RosterParseError(
            f"panel roster not found at {ROSTER_DOC}. This check derives the vendor "
            f"list from that file; without it the check is blind, so it fails rather "
            f"than passing vacuously."
        )
    rows = parse_panel_roster(ROSTER_DOC.read_text(encoding="utf-8", errors="replace"))
    if len(rows) < _MIN_ROSTER_ROWS:
        raise RosterParseError(
            f"parsed {len(rows)} roster row(s) from {ROSTER_DOC}, expected at least "
            f"{_MIN_ROSTER_ROWS}. The 'Model Confer Dispatch (combinable)' table has "
            f"probably changed shape. Fix parse_panel_roster — do NOT hardcode the "
            f"vendor list, or a panel rotation will silently defeat this guard. "
            f"Parsed: {rows}"
        )
    tokens = roster_vendor_tokens(rows)
    if len(tokens) < _MIN_TOKEN_LEN:
        raise RosterParseError(
            f"derived only {sorted(tokens)} from roster rows {rows}; too few to guard."
        )
    return tokens


# ─────────────────────── what counts as a simulated artefact ──────────────────

# A name marker: 'simulated'/'simulation' anywhere, or a bare 'sim' path segment.
# Deliberately does NOT match 'similarity' or 'simple'.
#: A SIM token in a path. `sim` must be bounded -- but a DIGIT is a boundary too,
#: which it was not until 2026-09-02.
#:
#: THE GAP, MEASURED. This project names its simulated runs `sim45_...`, and the
#: old form required `sim` to be followed by one of `_-./` or end-of-string. So
#: **0 of 20 simulated run directories on disk matched the name rule**
#: (Wilson [0.0%, 16.1%]) and selection rested ENTIRELY on the content rule. A
#: simulated artefact carrying no content marker -- an empty file, a plain-text
#: log, a `.txt` -- would not have been selected at all, in a guard the founder
#: ruled on 2026-08-08.
#:
#: Widening to allow a following digit matches 233 further paths across the
#: 15,453 examined, and **all 233 are genuinely simulated run paths: zero false
#: positives**, Wilson [0.0%, 1.6%].
_NAME_MARK = re.compile(r"(?i)simulat|(?:^|[_\-./])sim(?=[_\-./0-9]|$)")

# Cheap byte pre-filter: a superset of _CONTENT_MARK, so the archive is read once
# at ~2.3 s rather than decoded in full at ~13 s.
#
# The superset property is LOAD-BEARING and is pinned by
# ``test_prefilter_is_a_true_superset_of_the_content_mark``. It was false when
# first written: the token was b'"simulated"' (with the closing quote), but the
# last _CONTENT_MARK alternative matches `"run_type": "simulated` with NO closing
# quote, so an artefact declaring itself `{"run_type": "simulated_panel_v2", ...}`
# failed the pre-filter, was never selected, and never scanned — while this guard
# reported a confident pass. Same shape as the line-anchored text arm: a failure
# that renders as a success. Any new _CONTENT_MARK alternative must have a
# corresponding byte token here, or the pin goes red.
_CONTENT_PREFILTER = (b"SIM", b'"simulated', b'"is_simulated"', b"simulated_bench")

# A STRUCTURAL self-declaration. Prose that merely uses the word does not qualify.
_CONTENT_MARK = re.compile(
    r"\bSIM-[A-Z]\b"
    r"|[A-Za-z0-9]-SIM\b"
    r"|simulated_bench"
    r'|"(?:simulated|is_simulated)"\s*:\s*true'
    r'|"(?:mode|run_type|panel_kind|panel)"\s*:\s*"simulated'
)


def name_marks_simulated(relative_path: str) -> bool:
    return bool(_NAME_MARK.search(relative_path))


#: Fields in a REVIEW record that hold a reviewer's own words or commands.
#: A `-SIM` string inside one of these is the reviewer TALKING ABOUT simulated
#: labels, not an artefact declaring itself simulated.
#: `result` and `arguments` ADDED 2026-09-20, completing an omission rather than
#: introducing a new idea. They are the 2 free-text fields the OpenRouter tool
#: record has carried since 2026-04-17 (bench/openrouter_tools.py, the returned
#: tool_calls entries): `arguments` holds the command a reviewer asked for and
#: `result` holds its raw output. They are the same category as `input_preview`
#: and `stdout`, which were already here.
#:
#: WHAT WENT WRONG WITHOUT THEM. `bench/logs/maths_panel_2026-09-20_r2/cgpt.json`
#: is the REAL paid ChatGPT seat of the authorised 7-model review -- its own
#: record reads route='openrouter', ok=True, 16,938 characters, 30 tool calls.
#: A real dispatch is ALLOWED to carry a bare vendor name; only a SIMULATED one
#: must be labelled SIM-A..SIM-E. Because the seat's grep output landed in
#: `result`, which this list did not cover, the guard read the reply as an
#: artefact declaring itself simulated and demanded the -SIM form of a real
#: model's real reply.
#:
#: THE DIRECTIVE IS UNTOUCHED. This narrows the SELECTION predicate so the guard
#: stops misfiring on real dispatches; it does not relax what the guard requires
#: of a genuinely simulated artefact. An exclusion list for the offending round
#: was the alternative and was rejected: it would de-select the same artefacts
#: the guard exists to police, which is the dead-guard outcome this file was
#: written to prevent after the 2026-08-04 provenance failure.
#:
#: `question` ADDED 2026-12-26. Since that day a stored reply keeps the whole question its
#: reviewer was sent, and a question to a real panel may well speak of simulated labels.
_QUOTATION_KEYS = ("response", "input_preview", "command", "prompt", "text",
                   "brief", "evidence", "detail", "description", "stdout",
                   "result", "arguments", "question")


def _strip_quoted_prose(data: bytes) -> bytes:
    """Blank out reviewer-authored free text before looking for a self-declaration.

    THE FALSE POSITIVE, 2026-08-30. `bench/logs/panel_*/cc2.tools.json` is the
    tool log of the REAL CC2 reviewing this repository. It was selected as a
    "simulated artefact" because CC2 had grepped for `CC2-SIM`, so the string
    `-SIM` appeared inside a shell command in its own log -- and the guard then
    flagged the FILENAME `cc2.tools.json` as a bare vendor name.

    That is this file's own stated principle applied one level up: a vendor
    token in free prose is not a violation, and by the same logic a SIM token in
    free prose is not a self-declaration. A real panel that DISCUSSES simulated
    labels must not be reclassified as a simulated run, or every future review
    brief on this subject turns the guard red and the "repair" is an exclusion
    list -- i.e. a dead guard, which is the outcome this file exists to prevent.

    Structural declarations are untouched: `"models": ["CC2-SIM"]`,
    `"model_id": "Gemini-SIM"`, `"simulated": true`, `simulated_bench` and any
    SIM token in a path or an identity key all still select.
    """
    text = data.decode("utf-8", errors="replace")

    # DIFF BODIES ARE REVIEWER-AUTHORED TEXT TOO, 2026-09-02.
    #
    # The same false positive recurred one artefact type later. A REAL panel
    # review's `cc2.patch` was selected as a simulated artefact because the code
    # the reviewer wrote mentions the convention -- `m.endswith("-SIM")`,
    # `label.upper().endswith("-SIM")`, and a test fixture `label="Gemini-SIM"`.
    # Four occurrences, every one of them code ABOUT the SIM rule, and the guard
    # then flagged the FILENAME `cc2.patch` as a bare vendor name.
    #
    # A patch is not JSON, so the quotation-key blanking below could not fire on
    # it. This file's own principle applies unchanged: a SIM token in free prose
    # is not a self-declaration, and code a reviewer wrote is free prose for this
    # purpose. Diff CONTENT lines are blanked; the diff HEADER lines are not, so
    # a patch that genuinely creates `sim45_foo/report.json` still selects on its
    # path.
    if text.lstrip().startswith("diff --git") or "\ndiff --git " in text:
        out = []
        for line in text.split("\n"):
            if line[:1] in ("+", "-", " ") and not line.startswith(("+++", "---")):
                out.append(re.sub(r"-SIM", " " * 4, line))
            else:
                out.append(line)
        text = "\n".join(out)

    for key in _QUOTATION_KEYS:
        # Blank the VALUE of a quotation-bearing JSON key, leaving structure.
        text = re.sub(
            r'("' + key + r'"\s*:\s*")((?:[^"\\]|\\.)*)(")',
            lambda m: m.group(1) + " " * len(m.group(2)) + m.group(3),
            text,
        )
    return text.encode("utf-8", errors="replace")



#: Seat-record routes that only a REAL dispatch produces.
_REAL_ROUTES = {"claude_cli", "openrouter", "deepseek", "google", "codex_exec"}


def _round_is_demonstrably_real(round_dir: Path) -> bool:
    """Does this round's OWN record prove a real model answered in it?

    Evidence, not assumption: a seat record carries `route` and `model`, and a
    simulated seat carries a SIM-suffixed label by the 2026-08-08 ruling this
    file enforces. A round holding at least 1 seat record with a real route and
    an unsuffixed real model id was a real dispatch.
    """
    for record in sorted(round_dir.glob("*.json")):
        if record.name.endswith(".tools.json"):
            continue
        try:
            blob = json.loads(record.read_text(encoding="utf-8", errors="replace"))
        except (OSError, ValueError):
            continue
        if not isinstance(blob, dict):
            continue
        route = str(blob.get("route", "")).strip()
        model = str(blob.get("model", "")).strip()
        if route in _REAL_ROUTES and model and "-sim" not in model.lower():
            return True
    return False


def _is_harvest_of_a_demonstrably_real_round(path: Path) -> bool:
    """A seat's harvested working files are the REVIEWER'S OWN MATERIAL.

    THE FALSE POSITIVE, 2026-09-20, and it is this file's own recorded class one
    level deeper. `_strip_quoted_prose` already exists because on 2026-08-30 the
    REAL CC2's tool log was classified simulated -- it had grepped for `CC2-SIM`,
    so the token appeared in its own command -- and the filename `cc2.tools.json`
    was then read as a bare vendor name. The docstring there states the
    principle: a real panel that DISCUSSES simulated labels must not be
    reclassified as a simulated run, "or every future review brief on this
    subject turns the guard red and the repair is an exclusion list -- i.e. a
    dead guard, which is the outcome this file exists to prevent."

    The 2026-09-20 round reproduced it exactly. Both seats swept the repository
    to answer a git-history question, leaving `.scratch/allpaths.txt` and
    siblings -- listings of every path in this repository, which necessarily
    include files whose NAMES carry `-SIM`, because the codebase implements
    simulated labels. Content-marked simulated, the seat directory `cc2` then
    read as a bare vendor name: 39 hits, all of them the real cc2.

    THIS IS A SCOPE FIX AND NOT A WEAKENING, AND IT IS CONDITIONED ON EVIDENCE.
    The exemption applies only under a round whose OWN seat records prove a real
    model answered. A simulated round harvests to the same layout and is NOT
    exempt, because its seat records carry SIM-suffixed labels -- which is the
    property the 2026-08-08 ruling exists to guarantee, used here as the
    discriminator rather than bypassed.
    """
    parts = path.parts
    if "sandbox_harvest" not in parts:
        return False
    round_dir = Path(*parts[:parts.index("sandbox_harvest")])
    return _round_is_demonstrably_real(round_dir)


def _is_kept_stream_of_a_demonstrably_real_round(path: Path) -> bool:
    """The raw stream a seat had produced when its time ran out.

    THE FALSE POSITIVE, 2026-12-25, the same class again. When a real reviewer's
    attempt is stopped by the clock, `call_claude_cli` keeps what had arrived as
    `<seat>.tools.json.partial`. On 24 December that was 3.5 MB of the real cc2
    reading this repository, so it holds `-SIM` in the files cc2 had opened, under
    keys the quotation list above does not know, and the guard named 528 bare
    vendor names in it. The finished log of the same seat, `cc2.tools.json`, is
    already read correctly.

    THE SAME SCOPE AND THE SAME EVIDENCE AS THE HARVEST ABOVE: exempt only beside a
    seat record that proves a real model answered. The stream of a simulated round,
    or of a round that cannot say, is still scanned.
    """
    return (path.name.endswith(".tools.json.partial")
            and _round_is_demonstrably_real(path.parent))


def _is_raw_stream_of_the_orchestrator(path: Path) -> bool:
    """What the Claude program itself writes while the orchestrator of a run thinks.

    THE FALSE POSITIVE, 2026-12-26. `turn_NNN_stream.jsonl` names the model that really
    answered in every line. That is the evidence behind the word simulated, and nothing is to
    be taken out of it. What the run writes beside it, `decisions.jsonl` and `began_with.json`
    among it, names the seat and is scanned.
    """
    return (path.parent.name == "orchestrator"
            and re.fullmatch(r"turn_\d+_stream\.jsonl", path.name) is not None)


def _is_harvest_of_a_repository_file(path: Path) -> bool:
    """A harvested worktree copy of a REPOSITORY file is out of this guard's scope.

    THE FALSE POSITIVE, 2026-10-16, and it is the same class as the two recorded
    above one level deeper again. This guard scans `bench/logs` and the
    simulation tool. It does NOT scan the repository's own documentation, and it
    must not: `resources/ONBOARDING.md` names every participating model for
    provenance, `resources/RECOVERY.md` quotes the mandated launch argument
    `PANEL_ONLY=cc2,fable`, and both are correct as written. His ruling of
    2026-10-07 is explicit that names are recorded for provenance.

    A panel seat's worktree harvest copies those very files INTO a run
    directory, where the run's own SIM markers then classify the copy as a
    simulated artefact. 8 violations across `ONBOARDING.md` and `RECOVERY.md`
    were produced that way on 2026-10-15 -- `ChatGPT` x4, `cc2` x2, `Gemini`,
    `Codex` -- none of which is a provenance failure. The identical text at its
    real repository path is not scanned at all, so flagging the copy is a scope
    error and nothing else.

    THIS IS A SCOPE FIX AND NOT A WEAKENING, AND IT IS CONDITIONED ON EVIDENCE.
    The exemption applies ONLY when the harvested path resolves to a file that
    actually exists in this repository AND lies outside the directory this guard
    scans. A fabricated path under the harvest tree is NOT exempt, because
    nothing in the repository corresponds to it. A harvested copy of a
    `bench/logs` artefact is NOT exempt either, because that one IS in scope --
    and it is additionally scanned at its canonical location, so the copy's
    verdict can never be the only one.
    """
    parts = path.parts
    if "panel_worktree_harvest" not in parts:
        return False
    i = parts.index("panel_worktree_harvest")
    if len(parts) < i + 3 or parts[i + 1] != "files":
        return False
    mirrored = REPO_ROOT.joinpath(*parts[i + 2:])
    if not mirrored.is_file():
        return False
    try:
        mirrored.relative_to(LOGS_DIR)
    except ValueError:
        return True   # outside the scanned tree -> out of scope, like the original
    return False      # a copy of an in-scope artefact stays in scope


def content_marks_simulated(data: bytes) -> bool:
    if not any(tok in data for tok in _CONTENT_PREFILTER):
        return False
    structural = _strip_quoted_prose(data)
    return bool(_CONTENT_MARK.search(structural.decode("utf-8", errors="replace")))


# ────────────────────────── identity (label) positions ────────────────────────

_IDENTITY_EXACT = {
    "by", "author", "label", "reviewer", "speaker", "source", "attributedto",
    "producedby", "runby", "cell", "member", "members", "roster", "reportedby",
    # The 2026-08-08 ruling names "finding IDs" verbatim alongside labels and
    # report fields. `finding_id` normalises to `findingid`; without this entry
    # {"finding_id": "GEMINI-003"} passed the guard untouched.
    "findingid",
}


def is_identity_key(key: Any) -> bool:
    """True for keys under which a panel member's identity is recorded."""
    normalised = re.sub(r"[^a-z0-9]", "", str(key).lower())
    if any(word in normalised for word in ("model", "agent", "panel")):
        return True
    return normalised in _IDENTITY_EXACT


def bare_vendor_hits(value: str, tokens: Iterable[str]) -> List[str]:
    """Vendor tokens present in ``value`` WITHOUT the mandatory -SIM suffix.

    Suffix matching is case-insensitive so a lowercase directory (``gemini-sim``)
    is accepted; the suffix must still be present and must still be exactly SIM
    (``DeepSeek-SIMULATED`` does not satisfy it).
    """
    hits: List[str] = []
    for token in sorted(tokens):
        pattern = rf"(?<![A-Za-z0-9]){re.escape(token)}(?![A-Za-z0-9])"
        for match in re.finditer(pattern, value, re.I):
            if re.match(r"(?i)-SIM(?![A-Za-z0-9])", value[match.end():]):
                continue                                   # correctly suffixed
            hits.append(token)
            break
    return hits


#: Shared by scan_mixed_log and Violation.render so the two cannot drift.
OUTSIDE_DECLARED_WINDOW = "outside declared provenance window"


class Violation(NamedTuple):
    artefact: str
    location: str
    value: str
    token: str

    def render(self) -> str:
        head = f"  {self.artefact}\n      at {self.location}\n"
        if self.location == OUTSIDE_DECLARED_WINDOW:
            # The OPPOSITE fault to a bare vendor name, so it cannot share the
            # sentence. Rendered through the bare-name template it read:
            # "carries bare vendor name 'SIM-marked line not covered by the
            # provenance sidecar' — must be SIM-marked line ...-SIM".
            return (head + f"      line {self.value!r}\n"
                    f"      is SIM-marked ({self.token}) but falls outside every "
                    f"window the provenance sidecar declares. Either a simulated "
                    f"run has written to this archive again, or the sidecar is "
                    f"stale.")
        return (head + f"      value {self.value!r} carries bare vendor name "
                f"{self.token!r} — must be {self.token}{REQUIRED_SUFFIX}")


def _const_strings(node: ast.AST) -> List[str]:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return [e.value for e in node.elts
                if isinstance(e, ast.Constant) and isinstance(e.value, str)]
    return []


def scan_path(relative_path: str, tokens: Iterable[str]) -> List[Violation]:
    out: List[Violation] = []
    for segment in Path(relative_path).parts:
        for token in bare_vendor_hits(segment, tokens):
            out.append(Violation(relative_path, "path segment", segment, token))
    return out


def scan_json(obj: Any, tokens: Iterable[str], artefact: str,
              trail: str = "$") -> List[Violation]:
    out: List[Violation] = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            here = f"{trail}.{key}"
            if is_identity_key(key):
                items = value if isinstance(value, list) else [value]
                for item in items:
                    if isinstance(item, str):
                        for token in bare_vendor_hits(item, tokens):
                            out.append(Violation(artefact, here, item, token))
            out.extend(scan_json(value, tokens, artefact, here))
    elif isinstance(obj, list):
        for index, item in enumerate(obj):
            out.extend(scan_json(item, tokens, artefact, f"{trail}[{index}]"))
    return out


def scan_python(text: str, tokens: Iterable[str], artefact: str) -> List[Violation]:
    """AST only — comments and docstrings are structurally out of reach."""
    out: List[Violation] = []
    tree = ast.parse(text)
    for node in ast.walk(tree):
        found: List[Tuple[str, str, int]] = []
        if isinstance(node, ast.keyword) and node.arg and is_identity_key(node.arg):
            for s in _const_strings(node.value):
                found.append((f"keyword {node.arg}=", s, getattr(node.value, "lineno", 0)))
        elif isinstance(node, ast.Dict):
            for key, value in zip(node.keys, node.values):
                if (isinstance(key, ast.Constant) and isinstance(key.value, str)
                        and is_identity_key(key.value)):
                    for s in _const_strings(value):
                        found.append((f"dict key {key.value!r}", s,
                                      getattr(value, "lineno", 0)))
        elif isinstance(node, ast.Assign):
            names = [t.id for t in node.targets if isinstance(t, ast.Name)]
            if any(is_identity_key(n) for n in names):
                for s in _const_strings(node.value):
                    found.append((f"assignment to {names}", s, node.lineno))
        for where, value, lineno in found:
            for token in bare_vendor_hits(value, tokens):
                out.append(Violation(artefact, f"line {lineno} {where}", value, token))
    return out


# NOT line-anchored, deliberately. An earlier version anchored the key to the start
# of a line and was refuted by its own fixture: `{"model_id": "Gemini", "trunc` — a
# truncated JSON artefact falling back to the text arm — matched nothing at all and
# the guard reported a confident pass over unchecked content. The same hole covered
# every log-shaped line (`... INFO panel=Gemini dispatched`). Keys carry no spaces,
# which keeps ordinary prose ("the model is: X") from being read as an attribution.
_TEXT_KV = re.compile(
    r"""(?<![A-Za-z0-9_])["'`]?(?P<key>[A-Za-z][A-Za-z0-9_.\-]{0,30}?)["'`]?"""
    r"""[ \t]*[:=][ \t]*["'`]?(?P<val>[A-Za-z][A-Za-z0-9_.\-]*)"""
)
# Closing pipe is a LOOKAHEAD, not consumed. Consuming it made the scan
# non-overlapping, so only alternate cells were ever examined: in
# `| F001 | Gemini | 0.85 |` the first match ate the pipe that opens the Gemini
# cell, and the vendor name in column 2 — the commonest real shape for a findings
# table — was invisible. Zero hits, reported as a pass.
_TEXT_CELL = re.compile(r"\|[ \t]*(?P<val>[A-Za-z][A-Za-z0-9_.\-]*)[ \t]*(?=\|)")
_TEXT_BOLD = re.compile(r"\*\*(?P<val>[A-Za-z][A-Za-z0-9_.\-]*)\*\*[ \t]*[:\-—]")


def scan_text(text: str, tokens: Iterable[str], artefact: str) -> List[Violation]:
    """Label-shaped constructs in prose artefacts: key/value, table cell, bold label."""
    out: List[Violation] = []
    for match in _TEXT_KV.finditer(text):
        if not is_identity_key(match.group("key")):
            continue
        value = match.group("val")
        for token in bare_vendor_hits(value, tokens):
            out.append(Violation(artefact, f"{match.group('key').strip()}: label",
                                 value, token))
    for regex, what in ((_TEXT_CELL, "table cell"), (_TEXT_BOLD, "bold label")):
        for match in regex.finditer(text):
            value = match.group("val")
            for token in bare_vendor_hits(value, tokens):
                out.append(Violation(artefact, what, value, token))
    return out


PROVENANCE_SIDECAR_SUFFIX = ".PROVENANCE.jsonl"


def _provenance_windows(path: Path) -> "List[Tuple[int, int]] | None":
    """Declared simulated line-windows for a MIXED archival log, or None.

    THE MIXED-FILE CASE (2026-08-31, Fable, panel review).
    bench/logs/immune_pipeline.log is a REAL archival log that simulated runs
    appended 174 ``-SIM`` lines to. Classifying the whole file as simulated
    applied the -SIM naming rule to REAL lines from real panels -- names that
    are correct provenance, not violations: 99.4% of the 335 reported
    violations, Wilson [0.9923, 0.9959]. Editing the archive is against its own
    policy (the 2026-07-31 TestModel lines are still in place for the same
    reason), so the separation lives in a sidecar:
    ``<artefact>.PROVENANCE.jsonl`` declares which line ranges are simulated.

    The sidecar does not weaken the guard; ``scan_mixed_log`` makes it
    BIDIRECTIONAL: bare vendor names inside a declared window still fail, and a
    structurally sim-marked line OUTSIDE every declared window fails too -- so
    the contamination this machinery exists to catch re-reddens the guard the
    moment it recurs, sidecar or no sidecar.

    WHY THE WINDOWS ARE CLOSED, NOT GROWING (2026-08-31). A hand-maintained
    declaration that grows with the log is a second source of truth that drifts.
    These two windows cannot grow: the simulated runner now sets
    CDSFL_SHADOW_LOG_DIR to its own run directory, so no simulated run can
    append to this file again. The sidecar records a finite past, not a policy.
    """
    sidecar = path.with_name(path.name + PROVENANCE_SIDECAR_SUFFIX)
    if not sidecar.is_file():
        return None
    windows: List[Tuple[int, int]] = []
    try:
        for line in sidecar.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("artefact", "").rsplit("/", 1)[-1] != path.name:
                continue
            for w in record.get("simulated_windows", []):
                lo, hi = w["lines"]
                windows.append((int(lo), int(hi)))
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError):
        return None      # an unreadable sidecar declares nothing
    return windows or None


def scan_mixed_log(relative_path: str, text: str, tokens: Iterable[str],
                   windows: "List[Tuple[int, int]]") -> List[Violation]:
    out: List[Violation] = []
    lines = text.splitlines()
    for i, line in enumerate(lines, start=1):
        inside = any(lo <= i <= hi for lo, hi in windows)
        if inside:
            out.extend(scan_text(line, tokens, f"{relative_path}:{i}"))
        # NOT _CONTENT_MARK here: its `-SIM\b` arm misses `Fable-SIM_F009`
        # (M and _ are both word chars, so there is no boundary), and that is
        # the commonest shape a sim line takes in this log -- a finding ID.
        # Measured 2026-08-31 over the two declared windows: this arm matches
        # 174 lines where `-SIM\b` matches 2.
        else:
            marker = re.search(r"[A-Za-z0-9-]*-SIM(?![A-Za-z])", line)
            if marker:
                out.append(Violation(
                    f"{relative_path}:{i}", OUTSIDE_DECLARED_WINDOW,
                    line[:120], marker.group(0)))
    return out


#: A reviewer's proposed diff. Scanned by path, never by body: see scan_artefact.
_REVIEWER_PATCH_SUFFIXES = {".patch", ".diff"}


def scan_artefact(path: Path, relative_path: str, data: bytes,
                  tokens: Iterable[str]) -> List[Violation]:
    out = scan_path(relative_path, tokens)
    text = data.decode("utf-8", errors="replace")
    windows = _provenance_windows(path)
    if windows is not None:
        out.extend(scan_mixed_log(relative_path, text, tokens, windows))
        return out
    suffix = path.suffix.lower()
    if suffix in _REVIEWER_PATCH_SUFFIXES:
        # THE REVIEWER'S OWN PATCH, 2026-08-31. A `.patch` is source code a
        # reviewer is PROPOSING, not a record a run produced. Fable's patch for
        # this very guard was flagged because the test fixture it adds contains
        # the synthetic line `... INFO dispatch model: Codex done` -- the fixture
        # a guard against bare vendor names necessarily has to contain. That is
        # _strip_quoted_prose's documented principle one level up: a vendor token
        # in reviewer-authored text is the reviewer TALKING ABOUT labels. The
        # path is still scanned, so a patch NAMED for a bare vendor still fails.
        return out
    if suffix == ".json":
        try:
            out.extend(scan_json(json.loads(text), tokens, relative_path))
        except (json.JSONDecodeError, RecursionError):
            out.extend(scan_text(text, tokens, relative_path))
    elif suffix == ".py":
        try:
            out.extend(scan_python(text, tokens, relative_path))
        except SyntaxError:
            out.extend(scan_text(text, tokens, relative_path))
    elif suffix == ".jsonl":
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                out.extend(scan_json(json.loads(line), tokens, relative_path))
            except json.JSONDecodeError:
                out.extend(scan_text(line, tokens, relative_path))
    else:
        out.extend(scan_text(text, tokens, relative_path))
    return out


# ───────────────────── artefact discovery (one pass, cached) ──────────────────

class Survey(NamedTuple):
    simulated: List[Tuple[Path, str, bytes]]
    prose_only_mentions: List[str]      # say "simulated" but are NOT selected
    unreadable: List[str]
    sim_tool_present: bool


_SURVEY: Survey | None = None


def survey_artefacts() -> Survey:
    global _SURVEY
    if _SURVEY is not None:
        return _SURVEY

    simulated: List[Tuple[Path, str, bytes]] = []
    prose_only: List[str] = []
    unreadable: List[str] = []

    def ingest(path: Path) -> None:
        relative = str(path.relative_to(REPO_ROOT))
        try:
            data = path.read_bytes()
        except OSError as exc:
            unreadable.append(f"{relative}: {type(exc).__name__}: {exc}")
            return
        if _is_harvest_of_a_demonstrably_real_round(path):
            return
        if _is_kept_stream_of_a_demonstrably_real_round(path):
            return
        if _is_raw_stream_of_the_orchestrator(path):
            return
        if _is_harvest_of_a_repository_file(path):
            return
        if name_marks_simulated(relative) or content_marks_simulated(data):
            simulated.append((path, relative, data))
        elif b"imulated" in data:
            prose_only.append(relative)

    if LOGS_DIR.exists():
        for path in sorted(LOGS_DIR.rglob("*")):
            if path.is_file():
                ingest(path)

    sim_tool_present = SIM_TOOL.is_file()
    if sim_tool_present and all(p != SIM_TOOL for p, _, _ in simulated):
        ingest(SIM_TOOL)

    _SURVEY = Survey(simulated, prose_only, unreadable, sim_tool_present)
    return _SURVEY


# ───────────────────────────────── the tests ──────────────────────────────────

class TestRosterDerivation:
    """The vendor list must come from the roster, and must fail loudly if it can't."""

    def test_roster_yields_the_mandated_panel(self):
        rows = parse_panel_roster(ROSTER_DOC.read_text(encoding="utf-8"))
        assert len(rows) >= _MIN_ROSTER_ROWS, f"roster parse degraded: {rows}"
        tokens = roster_vendor_tokens(rows)
        missing = MANDATED_BASES - tokens
        assert not missing, (
            f"the roster derivation lost mandated panel base(s) {sorted(missing)}. "
            f"Derived {sorted(tokens)} from {rows}. Every base named in the "
            f"2026-08-08 ruling must be guarded."
        )

    def test_rotation_cannot_defeat_the_check(self, tmp_path):
        """Swap a panel member in the roster; the new vendor becomes guarded."""
        rotated = tmp_path / "CLAUDE.md"
        rotated.write_text(
            "### Model Confer Dispatch (combinable)\n\n"
            "| Cmd | Model | Route | Identifier |\n"
            "|-----|-------|-------|---|\n"
            "| `cc2` | Claude Opus 4.7 | CLI piped mode | `opus` |\n"
            "| `mi` | Mistral Large 3 | OpenRouter API | `mistralai/large-3` |\n"
            "| `ds` | DeepSeek V4 Pro | DeepSeek direct API | `deepseek-v4-pro` |\n",
            encoding="utf-8")
        tokens = roster_vendor_tokens(parse_panel_roster(rotated.read_text()))
        assert "Mistral" in tokens, (
            f"a rotated-in vendor was not picked up: {sorted(tokens)}. The vendor "
            f"list must be derived from the roster, never hardcoded."
        )
        assert "Gemini" not in tokens, "a rotated-out vendor leaked in from a hardcode"

    def test_unparseable_roster_fails_rather_than_passing_blind(self, tmp_path,
                                                               monkeypatch):
        empty = tmp_path / "CLAUDE.md"
        empty.write_text("# no dispatch table here\n", encoding="utf-8")
        monkeypatch.setattr(sys.modules[__name__], "ROSTER_DOC", empty)
        with pytest.raises(RosterParseError):
            load_vendor_tokens()

    def test_missing_roster_fails_rather_than_passing_blind(self, tmp_path,
                                                            monkeypatch):
        monkeypatch.setattr(sys.modules[__name__], "ROSTER_DOC",
                            tmp_path / "absent" / "CLAUDE.md")
        with pytest.raises(RosterParseError):
            load_vendor_tokens()


class TestDetectorGoesRedAndGreen:
    """P-pass: a planted bare name must go red; the suffixed form must pass."""

    TOKENS = {"CC2", "Codex", "Gemini", "DeepSeek", "ChatGPT", "Claude"}

    def test_json_identity_value_bare_name_is_red(self):
        payload = {"findings": [{"finding_id": "F001", "model_id": "Gemini",
                                 "severity": 0.85}]}
        hits = scan_json(payload, self.TOKENS, "fixture.json")
        assert [h.token for h in hits] == ["Gemini"], f"expected one hit, got {hits}"

    def test_json_identity_value_with_suffix_is_green(self):
        payload = {"findings": [{"finding_id": "F001", "model_id": "Gemini-SIM",
                                 "severity": 0.85}]}
        assert scan_json(payload, self.TOKENS, "fixture.json") == []

    def test_json_identity_list_bare_name_is_red(self):
        payload = {"panel_members": ["CC2-SIM", "Codex-SIM", "DeepSeek"]}
        assert [h.token for h in scan_json(payload, self.TOKENS, "f.json")] \
            == ["DeepSeek"]

    def test_python_identity_keyword_bare_name_is_red(self):
        source = 'row = dict(finding_id="F001", model_id="Codex", severity=0.8)\n'
        assert [h.token for h in scan_python(source, self.TOKENS, "f.py")] == ["Codex"]

    def test_python_identity_keyword_with_suffix_is_green(self):
        source = 'row = dict(finding_id="F001", model_id="Codex-SIM", severity=0.8)\n'
        assert scan_python(source, self.TOKENS, "f.py") == []

    def test_python_identity_assignment_and_list_are_red(self):
        source = 'PANEL_MODELS = ["CC2-SIM", "Gemini", "Codex-SIM"]\n'
        assert [h.token for h in scan_python(source, self.TOKENS, "f.py")] == ["Gemini"]

    def test_path_segment_bare_name_is_red(self):
        hits = scan_path("bench/logs/simulated_run_x/gemini/round_00.json", self.TOKENS)
        assert [h.token for h in hits] == ["Gemini"]

    def test_path_segment_with_suffix_is_green_including_lowercase(self):
        assert scan_path("bench/logs/simulated_run_x/gemini-sim/round_00.json",
                         self.TOKENS) == []

    def test_suffix_must_be_exactly_sim(self):
        """`DeepSeek-SIMULATED` does not satisfy the mandatory suffix."""
        assert bare_vendor_hits("DeepSeek-SIMULATED", self.TOKENS) == ["DeepSeek"]
        assert bare_vendor_hits("DeepSeek-SIM", self.TOKENS) == []

    def test_prose_and_docstrings_are_not_violations(self):
        """Pins bench/tools/simulated_bench.py, whose docstring names the vendors.

        A free-text scan would go red on the text explaining the 2026-08-04
        provenance failure, and the 'fix' would be deleting that explanation.
        """
        source = (
            '"""Labelling these `Gemini`/`Codex` on 2026-08-04 was a provenance\n'
            'failure. They are Claude subagents, not the named frontier models."""\n'
            '# Never label a simulated agent DeepSeek or ChatGPT.\n'
            'row = dict(model_id="SIM-A")\n'
        )
        assert scan_python(source, self.TOKENS, "f.py") == []

    def test_jsonl_artefacts_are_scanned_line_by_line(self, tmp_path):
        """The .jsonl arm must actually run, not sit as untested code."""
        art = tmp_path / "simulated_rounds.jsonl"
        art.write_text('{"model_id": "CC2-SIM"}\n{"model_id": "ChatGPT"}\n',
                       encoding="utf-8")
        hits = scan_artefact(art, "simulated_rounds.jsonl", art.read_bytes(),
                             self.TOKENS)
        assert [h.token for h in hits] == ["ChatGPT"], hits

    def test_malformed_json_falls_back_to_text_rather_than_scanning_nothing(
            self, tmp_path):
        """A truncated artefact must still be checked — silence here is the defect."""
        art = tmp_path / "simulated_truncated.json"
        art.write_text('{"model_id": "Gemini", "trunc', encoding="utf-8")
        hits = scan_artefact(art, "simulated_truncated.json", art.read_bytes(),
                             self.TOKENS)
        assert [h.token for h in hits] == ["Gemini"], (
            f"a malformed simulated artefact was scanned into silence: {hits}")

    def test_prefilter_is_a_true_superset_of_the_content_mark(self):
        """The cheap byte pre-filter must never veto something _CONTENT_MARK matches.

        If it does, the artefact is not merely mis-scanned — it is never selected,
        so nothing scans it and this guard reports a confident pass over content it
        never read. Every alternative of _CONTENT_MARK gets a case here.
        """
        corpus = [
            b'{"model_id": "SIM-A"}',
            b'{"model_id": "Gemini-SIM"}',
            b'produced by simulated_bench.py',
            b'{"simulated": true}',
            b'{"is_simulated": true}',
            b'{"mode": "simulated"}',
            b'{"run_type": "simulated_panel_v2", "model_id": "Gemini"}',
            b'{"panel": "simulated run 3", "model_id": "Codex"}',
            b'{"panel_kind": "simulated-exp48", "model_id": "DeepSeek"}',
        ]
        for blob in corpus:
            marked = bool(_CONTENT_MARK.search(blob.decode("utf-8", errors="replace")))
            assert marked, f"fixture no longer exercises _CONTENT_MARK: {blob!r}"
            assert content_marks_simulated(blob), (
                f"pre-filter vetoed an artefact that _CONTENT_MARK matches: {blob!r}. "
                f"It would never be selected and never scanned, and this guard would "
                f"go green over unread content. Add a byte token to _CONTENT_PREFILTER."
            )

    def test_markdown_table_cell_in_any_column_is_red(self):
        """Not just column 1 — the regex must overlap on the shared pipe.

        A findings table puts the identity in column 2 or 3. The original pattern
        consumed the closing pipe, so `| F001 | Gemini | 0.85 |` produced no hit.
        """
        row = "| Finding | Model | Severity |\n| F001 | Gemini | 0.85 |\n"
        assert [h.token for h in scan_text(row, self.TOKENS, "simulated_note.md")] \
            == ["Gemini"], "a vendor name in a non-leading table cell was missed"
        ok = "| F001 | Gemini-SIM | 0.85 |\n"
        assert scan_text(ok, self.TOKENS, "simulated_note.md") == []

    def test_finding_id_carrying_a_bare_vendor_name_is_red(self):
        """The 2026-08-08 ruling names finding IDs explicitly."""
        payload = {"findings": [{"finding_id": "GEMINI-003", "severity": 0.9}]}
        assert [h.token for h in scan_json(payload, self.TOKENS, "f.json")] == ["Gemini"]
        good = {"findings": [{"finding_id": "GEMINI-SIM-003", "severity": 0.9}]}
        assert scan_json(good, self.TOKENS, "f.json") == []

    def test_end_to_end_fixture_files_go_red_then_green(self, tmp_path):
        """Whole-artefact P-pass over real files on disk, both directions."""
        bad = tmp_path / "simulated_panel.json"
        bad.write_text(json.dumps({"run": "sim", "panel": ["Gemini", "CC2-SIM"]}),
                       encoding="utf-8")
        violations = scan_artefact(bad, "simulated_panel.json", bad.read_bytes(),
                                   self.TOKENS)
        assert [v.token for v in violations] == ["Gemini"], violations

        good = tmp_path / "simulated_panel_ok.json"
        good.write_text(json.dumps({"run": "sim", "panel": ["Gemini-SIM", "CC2-SIM"]}),
                        encoding="utf-8")
        assert scan_artefact(good, "simulated_panel_ok.json", good.read_bytes(),
                             self.TOKENS) == []


class TestRepositoryCopyScope:
    """`_is_harvest_of_a_repository_file` must exempt copies and nothing else.

    Each condition in the predicate is falsified separately, because a scope fix
    that over-matches is a dead guard -- the exact outcome this file's own
    docstrings say it exists to prevent.
    """

    def test_a_harvested_copy_of_a_repository_doc_is_exempt(self):
        """The measured case: ONBOARDING.md copied into a run directory."""
        assert (REPO_ROOT / "resources" / "ONBOARDING.md").is_file(), (
            "the fixture this test is built on is gone; re-derive it rather than "
            "deleting the test"
        )
        path = (LOGS_DIR / "somerun" / "panel_worktree_harvest" / "files"
                / "resources" / "ONBOARDING.md")
        assert _is_harvest_of_a_repository_file(path)

    def test_a_fabricated_harvest_path_is_not_exempt(self):
        """Nothing in the repository corresponds to it, so it stays in scope."""
        path = (LOGS_DIR / "somerun" / "panel_worktree_harvest" / "files"
                / "resources" / "NO_SUCH_FILE_2026-10-16.md")
        assert not (REPO_ROOT / "resources" / "NO_SUCH_FILE_2026-10-16.md").exists()
        assert not _is_harvest_of_a_repository_file(path)

    def test_a_harvested_copy_of_an_in_scope_artefact_is_not_exempt(self):
        """A `bench/logs` file IS scanned, so its copy must not slip the net."""
        candidates = [q for q in LOGS_DIR.rglob("*.json")
                      if q.is_file() and "panel_worktree_harvest" not in q.parts]
        assert candidates, "no bench/logs artefact to build the fixture from"
        inner = candidates[0].relative_to(REPO_ROOT)
        path = (LOGS_DIR / "somerun" / "panel_worktree_harvest" / "files" / inner)
        assert not _is_harvest_of_a_repository_file(path)

    def test_a_path_outside_the_harvest_tree_is_not_exempt(self):
        assert not _is_harvest_of_a_repository_file(
            LOGS_DIR / "somerun" / "resources" / "ONBOARDING.md")

    def test_the_files_segment_is_required(self):
        """`panel_worktree_harvest/<x>` without the `files` segment is not a copy."""
        assert not _is_harvest_of_a_repository_file(
            LOGS_DIR / "somerun" / "panel_worktree_harvest" / "manifest.json")
        assert not _is_harvest_of_a_repository_file(
            LOGS_DIR / "somerun" / "panel_worktree_harvest" / "notfiles"
            / "resources" / "ONBOARDING.md")

    def test_the_exemption_is_actually_load_bearing_on_this_archive(self):
        """It must suppress real violations, or it is an addition nothing reaches.

        Counted by EXECUTION over the live archive: with the exemption disabled
        the survey yields violations in harvested repository docs; with it
        enabled it yields none from that tree.
        """
        tokens = load_vendor_tokens()
        harvest_hits = 0
        for path in sorted(LOGS_DIR.rglob("*")):
            if not path.is_file() or not _is_harvest_of_a_repository_file(path):
                continue
            try:
                data = path.read_bytes()
            except OSError:
                continue
            if name_marks_simulated(str(path.relative_to(REPO_ROOT))) or \
                    content_marks_simulated(data):
                harvest_hits += len(scan_artefact(
                    path, str(path.relative_to(REPO_ROOT)), data, tokens))
        assert harvest_hits > 0, (
            "the exemption suppresses nothing on this archive, so it is an "
            "addition nothing reaches. Either the harvest tree is gone or the "
            "predicate no longer matches it."
        )
        survey = survey_artefacts()
        leaked = [rel for _, rel, _ in survey.simulated
                  if "panel_worktree_harvest" in Path(rel).parts
                  and _is_harvest_of_a_repository_file(REPO_ROOT / rel)]
        assert not leaked, leaked


class TestSimulatedPredicate:
    """The predicate must select self-declared simulated artefacts and nothing else."""

    def test_name_marker_selects(self):
        assert name_marks_simulated("bench/logs/simulated_bench_last.json")
        assert name_marks_simulated("bench/logs/sim/round_00.json")

    def test_name_marker_does_not_over_match(self):
        assert not name_marks_simulated("bench/dm/_similarity.py")
        assert not name_marks_simulated("bench/logs/simple_run.log")

    def test_structural_content_markers_select(self):
        assert content_marks_simulated(b'{"model_id": "SIM-A"}')
        assert content_marks_simulated(b'{"model_id": "Gemini-SIM"}')
        assert content_marks_simulated(b'produced by simulated_bench.py')

    def test_a_kept_question_about_simulated_labels_is_not_a_declaration(self):
        """A real reviewer that was asked about them stays a real reviewer."""
        asked = b'{"metadata": {"question": "Is \\"Gemini-SIM\\" written everywhere?"}%s}'
        assert not content_marks_simulated(asked % b"")
        assert content_marks_simulated(asked % b', "model_id": "Gemini-SIM"')

    @pytest.mark.parametrize("where, raw", [
        ("orchestrator/turn_001_stream.jsonl", True), ("orchestrator/decisions.jsonl", False),
        ("orchestrator/turn_001_reply.md", False), ("r0_CC2/turn_001_stream.jsonl", False)])
    def test_only_the_raw_stream_of_the_orchestrator_is_left_out(self, where, raw):
        assert _is_raw_stream_of_the_orchestrator(LOGS_DIR / "some_sim_run" / where) is raw

    def test_prose_mention_is_not_a_simulated_artefact(self):
        """The measured refutation of the obvious predicate — do not relax this.

        Real panel runs contain prose like '(Simulated) The defect is present'.
        Selecting on that substring would flag the whole real archive, whose
        filenames legitimately carry bare vendor names.
        """
        real_prose = (b'{"description": "**Attempt**: (Simulated) The defect is '
                      b'present because the second call returns True."}')
        assert not content_marks_simulated(real_prose)

        survey = survey_artefacts()
        if survey.prose_only_mentions:
            sample = survey.prose_only_mentions[:3]
            assert all(not name_marks_simulated(p) for p in sample), sample


#: ★ PRE-REPAIR HISTORY, PINNED BY NAME. His ruling, 2026-10-16.
#:
#: These identifiers were recorded by free run 2 of 2026-10-15, before the
#: runner stripped a bare vendor token from a model-supplied identifier. They
#: are experimental evidence and are NOT rewritten. The guard below treats them
#: as known history and fails on anything else, so the regression detector still
#: works while history stays intact.
#:
#: Reproduce with:
#:   python3 scripts/how_many_identifiers_carry_a_bare_vendor_name_2026-10-16.py
#:
#: The 3rd is from the orchestrator run of 25 December 2026: Codex-SIM declared itself done under
#: the name of another reviewer. Since 26 December such a declaration makes no finding.
ARCHIVED_BARE_VENDOR_IDS = frozenset({
    "Gemini-SIM_GEMINI_F004",
    "Gemini-SIM_GEMINI_F005",
    "Codex-SIM_CC2_R5_CONVERGENCE",
})

#: The 2 records which that run kept of its orchestrator while they still named the model that
#: played it instead of the seat. The run is sealed, so they stay as they were written.
ARCHIVED_RECORDS = frozenset(
    f"bench/logs/orchestrator_sim_20261225T234012Z/orchestrator/{name}"
    for name in ("began_with.json", "decisions.jsonl"))


class TestLiveArtefacts:
    """The actual guard, over the repository's real simulated artefacts."""

    def test_no_bare_vendor_name_in_any_simulated_artefact(self):
        tokens = load_vendor_tokens()
        survey = survey_artefacts()

        assert not survey.unreadable, (
            "in-scope artefacts could not be read, so this guard did not actually "
            "check them:\n  " + "\n  ".join(survey.unreadable)
        )

        if not survey.simulated:
            reason = (
                f"no simulated artefacts found. Searched {LOGS_DIR} recursively for a "
                f"name marker (simulated/simulation/a bare 'sim' segment) or a "
                f"structural content marker (SIM-x label, -SIM suffix, "
                f"simulated_bench reference, \"simulated\": true), plus "
                f"{SIM_TOOL} (present={survey.sim_tool_present}). Guarded vendor "
                f"tokens derived from the roster: {sorted(tokens)}. This check is "
                f"NOT passing — it found nothing to check."
            )
            warnings.warn(reason, stacklevel=2)
            pytest.skip(reason)

        violations: List[Violation] = []
        for path, relative, data in survey.simulated:
            violations.extend(scan_artefact(path, relative, data, tokens))

        # ── His ruling of 2026-10-16 ──────────────────────────────────────
        # *"We normalise going forward, since recording vendor names is purely a
        # recording statistic and has no impact on capability, or how our
        # experiments work."*
        #
        # WHY THIS CHECK CHANGED SHAPE. It used to assert the archive carries no
        # bare vendor name anywhere. That became unreachable on 2026-10-15, when
        # a seat wrote `GEMINI_F004` as its OWN finding identifier and the runner
        # prefixed the correct seat label to it, yielding
        # `Gemini-SIM_GEMINI_F004`. The seat label was never wrong; the bare name
        # arrived inside the model's own text. The only two ways to turn this
        # green were to rewrite recorded findings -- falsifying experimental
        # evidence, refused -- or to normalise what future runs write, which is
        # what he ruled.
        #
        # So the archive exceptions are PINNED BY NAME rather than tolerated by
        # pattern. A new bare vendor name anywhere still fails, which is the
        # regression this check exists to detect. What it no longer does is
        # demand that history be rewritten.
        #
        # Measured by `scripts/how_many_identifiers_carry_a_bare_vendor_name_
        # 2026-10-16.py`: 2 distinct identifiers, 4 recorded findings, 1 run.
        historical = [v for v in violations if v.value in ARCHIVED_BARE_VENDOR_IDS]
        fresh = [v for v in violations if v.value not in ARCHIVED_BARE_VENDOR_IDS
                 and v.artefact not in ARCHIVED_RECORDS]

        assert not fresh, (
            f"{len(fresh)} NEW bare vendor name(s) in simulated artefacts. Every "
            f"simulated panel member must carry the mandatory {REQUIRED_SUFFIX} "
            f"suffix (founder ruling 2026-08-08): CC2-SIM, Codex-SIM, Gemini-SIM, "
            f"DeepSeek-SIM, ChatGPT-SIM. A bare vendor name here is a provenance "
            f"failure — it makes a simulated result indistinguishable from a real "
            f"one. These are not among the {len(ARCHIVED_BARE_VENDOR_IDS)} "
            f"identifiers pinned as pre-repair history, so either a run regressed "
            f"or the pin is incomplete.\n"
            + "\n".join(v.render() for v in fresh)
        )

        # THE PIN MUST NOT GO STALE IN THE OTHER DIRECTION EITHER. If the
        # archived occurrences ever disappear -- because someone rewrote the
        # evidence, or pruned the run -- this check would silently become
        # vacuous while still reading green. So it states what it found.
        assert historical, (
            "the pinned pre-repair identifiers are no longer present in the "
            "archive. Either the recorded evidence was rewritten (which is "
            "forbidden) or the run was removed. If the archive is genuinely "
            "clean now, delete ARCHIVED_BARE_VENDOR_IDS and restore the "
            "unconditional assertion -- do not leave a pin that guards nothing."
        )

    def test_every_pinned_identifier_is_actually_in_the_archive(self):
        """The pin may not grow to pre-excuse an identifier that does not exist.

        Without this, adding `Gemini-SIM_GEMINI_F999` to the pin would silently
        authorise that identifier in advance, and the guard would wave through
        the very regression it exists to catch. Measured by EXECUTION: every
        pinned value must be found in the live archive, so the pin can only ever
        describe history, never licence a future.
        """
        tokens = load_vendor_tokens()
        survey = survey_artefacts()
        if not survey.simulated:
            pytest.skip("no simulated artefacts to check the pin against")
        found = set()
        for path, relative, data in survey.simulated:
            for v in scan_artefact(path, relative, data, tokens):
                found |= {v.value, v.artefact}
        unjustified = sorted((ARCHIVED_BARE_VENDOR_IDS | ARCHIVED_RECORDS) - found)
        assert not unjustified, (
            f"{len(unjustified)} pinned identifier(s) do not occur anywhere in "
            f"the archive, so the pin is excusing something that has not "
            f"happened. Remove them: {unjustified}"
        )

    def test_the_forward_path_cannot_produce_a_bare_vendor_name(self):
        """The archive exceptions above are only defensible if the cause is fixed.

        `execute-do-not-grep`: this CALLS the runner's composition function on
        the exact identifier shape the models emitted, rather than asserting on
        the text of the composer. A pin on history plus a live defect would be
        the worst of both.
        """
        import sys as _sys

        _sys.path.insert(0, str(REPO_ROOT / "bench"))
        import runner_core  # noqa: PLC0415

        compose = getattr(runner_core, "_compose_finding_id", None)
        assert compose is not None, (
            "the shared composition function is gone, so the forward repair that "
            "justifies ARCHIVED_BARE_VENDOR_IDS no longer exists."
        )
        tokens = load_vendor_tokens()
        offenders = []
        for vendor in sorted(runner_core.MODEL_SPECS):
            for seat in (f"{vendor}{REQUIRED_SUFFIX}", vendor):
                for supplied in (f"{vendor.upper()}_F004", f"{vendor}_F004",
                                 f"{vendor.lower()}-F004"):
                    out = compose(supplied, seat)
                    for tok in tokens:
                        if re.search(rf"{REQUIRED_SUFFIX}_{re.escape(tok)}[_\-:]",
                                     out, re.I):
                            offenders.append((supplied, seat, out))
        assert not offenders, (
            "the runner still composes identifiers carrying a bare vendor name, "
            "so the archive pin is hiding a live defect:\n  "
            + "\n  ".join(f"{a} @ {b} -> {c}" for a, b, c in offenders)
        )

    def test_integrity_directive_section_is_present(self):
        """This file is named ..._and_integrity_directive.py; nothing pinned it.

        The falsifier-integrity section was added to the universal directive on
        2026-08-08 and is loaded as the panel's system prompt. It carried no test,
        so a later edit could delete it and every suite would stay green — the
        section would simply stop reaching the panel, silently. Anchors below are
        the load-bearing behaviours, not the prose around them.
        """
        assert DIRECTIVE_DOC.is_file(), (
            f"the universal directive is missing at {DIRECTIVE_DOC}; it is loaded as "
            f"the panel system prompt by launcher_core and the orchestrator."
        )
        text = DIRECTIVE_DOC.read_text(encoding="utf-8")

        assert "## Falsifier Integrity" in text, (
            "the falsifier-integrity section has been removed from the universal "
            "directive. It is what tells the panel a verdict must derive from the "
            "artefact under review alone."
        )
        required = {
            "artefact-alone rule": "artefact under review alone",
            "admissibility predicate": "admissible(f)",
            "no key/answer-file read": "scoring key",
            "no weakening a test": "weaken",
            "no uncomputed verdict": "did not compute",
            "no early termination": "terminate early",
            "the archived instance": "C0012",
        }
        missing = sorted(name for name, anchor in required.items()
                         if anchor not in text)
        assert not missing, (
            f"the falsifier-integrity section lost its load-bearing content: "
            f"{missing}. Restore it or update this pin deliberately — do not delete "
            f"the pin to make the suite green."
        )
        assert text.count("```") % 2 == 0, (
            "unbalanced code fences in the universal directive; the panel would "
            "receive a mangled system prompt."
        )

    @pytest.mark.parametrize("name", ["cdsfl_core_formal.md", "cdsfl_operational.md", "cdsfl_core.txt"])
    def test_no_instruction_tells_a_reviewer_of_an_exam_s_planted_faults(self, name):
        """Both free seats, 2026-12-29. These files are the instruction of every reviewer. From 8 August on, the story of
        July's incident told all 6 how many faults the chemistry exam had planted and that all were found, how its key
        is laid out, what a claim of it is called, and which notes tell the rest. The exams of July were sat before
        that, and the control exists to see what is raised where nothing is planted. Every rule stands as it stood."""
        text = (DIRECTIVE_DOC.parent / name).read_text(encoding="utf-8")
        told = re.findall(r"\d+\s*/\s*\d+ detection|\d+ (?:planted|seeded) \w+|\b[A-Z]{2}-\d\d\b|planted_false"
                          r"|vault_keys|\bExp\.? 4[89]\b|\bExam_\w+", text)
        assert not told, f"{name} tells every reviewer of an exam: {told}"

    def test_the_named_simulation_tool_is_in_scope(self):
        """If the tool is renamed away, say so — do not quietly lose the coverage."""
        survey = survey_artefacts()
        if not survey.sim_tool_present:
            warnings.warn(
                f"{SIM_TOOL} is absent, so the Python arm of this guard scans "
                f"nothing named in the brief. If it moved, update SIM_TOOL.",
                stacklevel=2)
            pytest.skip(f"{SIM_TOOL} not present")
        assert any(p == SIM_TOOL for p, _, _ in survey.simulated), (
            f"{SIM_TOOL} exists but was not picked up as a simulated artefact; "
            f"the discovery pass has a hole."
        )


class TestAReviewerQuotingSimLabelsIsNotASimulatedArtefact:
    """The selector must not turn a REAL panel review into a simulated run.

    THE FALSE POSITIVE, 2026-08-30. `bench/logs/panel_*/cc2.tools.json` is the
    real CC2's tool log. CC2 had grepped for `CC2-SIM` while reviewing the
    naming repair, so `-SIM` appeared inside a shell command in its own log; the
    selector matched it anywhere in bytes, classified a real artefact as
    simulated, and then flagged the filename `cc2.tools.json` as a bare vendor
    name. Left unfixed, every future review brief on this subject turns the
    guard red, and the obvious "repair" is an exclusion list -- a dead guard,
    which is precisely what this file exists to prevent.

    Both directions are pinned, because a selector that stops selecting is a
    worse failure than one that over-selects.
    """

    STRUCTURAL = [
        ('a models list',        b'{"models": ["CC2-SIM", "Gemini-SIM"]}'),
        ('a model_id',           b'{"model_id": "Gemini-SIM", "x": 1}'),
        ('an explicit flag',     b'{"simulated": true}'),
        ('a SIM-x panel label',  b'{"label": "SIM-A"}'),
        ('a bench reference',    b'{"src": "simulated_bench"}'),
        ('quoted AND structural',
         b'{"response": "about CC2-SIM", "models": ["CC2-SIM"]}'),
    ]
    QUOTED_ONLY = [
        ('a reviewer command',   b'{"input_preview": "grep -rn CC2-SIM bench/"}'),
        ('reviewer prose',       b'{"response": "I checked CC2-SIM and Fable-SIM."}'),
    ]

    @pytest.mark.parametrize("why,data", STRUCTURAL, ids=[c[0] for c in STRUCTURAL])
    def test_a_structural_declaration_still_selects(self, why, data):
        assert content_marks_simulated(data), (
            f"{why} no longer selects — the guard has been weakened and a "
            f"simulated artefact can now carry bare vendor names unnoticed"
        )

    @pytest.mark.parametrize("why,data", QUOTED_ONLY, ids=[c[0] for c in QUOTED_ONLY])
    def test_a_reviewer_merely_quoting_a_sim_label_does_not_select(self, why, data):
        assert not content_marks_simulated(data), (
            f"{why} selects, so a real review that discusses simulated labels "
            f"is misclassified as a simulated run"
        )

    def test_the_real_run_artefacts_are_still_selected(self):
        """The strongest check available: the actual artefact that carried the
        123 bare vendor names must still be caught."""
        for rel in ("bench/logs_quarantine/sim45_memory_20260830T153011Z/"
                    "sim45_memory_report.json",
                    "bench/logs/sim45_memory_20260830T161215Z/"
                    "sim45_memory_report.json"):
            f = REPO_ROOT / rel
            if f.is_file():
                assert content_marks_simulated(f.read_bytes()), rel


class TestTheHarvestExemptionDiscriminates:
    """The 2026-09-20 scope fix, driven both ways.

    An exemption that applied to every harvest would be a hole in the one guard
    this project has against a simulated result reading as a real one. It is
    conditioned on the round's OWN seat records, and these tests require it to
    say yes to a real round, no to a simulated one, and no when it cannot tell.
    """

    @staticmethod
    def _round(tmp_path, name, record):
        import json as _json
        r = tmp_path / name
        (r / "sandbox_harvest" / "cc2" / "attempt-1").mkdir(parents=True)
        if record is not None:
            (r / "cc2.json").write_text(_json.dumps(record), encoding="utf-8")
        f = r / "sandbox_harvest" / "cc2" / "attempt-1" / "notes.txt"
        f.write_text("a repository path listing mentioning CC2-SIM\n",
                     encoding="utf-8")
        return f

    def test_a_real_round_is_exempt(self, tmp_path):
        f = self._round(tmp_path, "panel_real",
                        {"model": "cc2", "route": "claude_cli", "ok": True})
        assert _is_harvest_of_a_demonstrably_real_round(f) is True

    def test_a_SIMULATED_round_is_NOT_exempt(self, tmp_path):
        """The hole this must not have. A simulated round harvests to the same
        layout, and its seat records carry the SIM suffix the 2026-08-08 ruling
        mandates -- which is used here as the discriminator rather than
        bypassed."""
        f = self._round(tmp_path, "panel_sim",
                        {"model": "CC2-SIM", "route": "simulated", "ok": True})
        assert _is_harvest_of_a_demonstrably_real_round(f) is False

    def test_a_round_with_no_seat_record_is_NOT_exempt(self, tmp_path):
        """Fails CLOSED. Unknown provenance is not evidence of a real run."""
        f = self._round(tmp_path, "panel_unknown", None)
        assert _is_harvest_of_a_demonstrably_real_round(f) is False

    def test_a_path_outside_a_harvest_is_never_exempt(self, tmp_path):
        d = tmp_path / "panel_real"
        d.mkdir()
        (d / "cc2.json").write_text('{"model": "cc2", "route": "claude_cli"}',
                                    encoding="utf-8")
        other = d / "somefile.json"
        other.write_text("CC2-SIM", encoding="utf-8")
        assert _is_harvest_of_a_demonstrably_real_round(other) is False

    def test_a_kept_stream_is_skipped_beside_a_REAL_seat_record_only(
            self, tmp_path, monkeypatch):
        """Through the whole survey, so that it also fails if nothing asks. The same
        stream lies in a real round, a simulated one and one without a record."""
        module = sys.modules[__name__]
        stream = b'{"model":"claude-opus-5-5","file":{"content":"CC2-SIM"}}\n'
        for name, record in (
                ("panel_real", {"model": "claude-opus-5-5", "route": "claude_cli"}),
                ("panel_stand_in", {"model": "CC2-SIM", "route": "simulated"}),
                ("panel_unknown", None)):
            self._round(tmp_path, name, record)
            (tmp_path / name / "cc2.tools.json.partial").write_bytes(stream)
            (tmp_path / name / "cc2.stream").write_bytes(stream)
        monkeypatch.setattr(module, "LOGS_DIR", tmp_path)
        monkeypatch.setattr(module, "REPO_ROOT", tmp_path)
        monkeypatch.setattr(module, "SIM_TOOL", tmp_path / "absent.py")
        monkeypatch.setattr(module, "_SURVEY", None)
        selected = {p.relative_to(tmp_path).as_posix()
                    for p, _, _ in survey_artefacts().simulated}
        assert {f"{n}/cc2.tools.json.partial" for n in ("panel_stand_in", "panel_unknown")
                } <= selected, selected
        assert "panel_real/cc2.tools.json.partial" not in selected
        assert "panel_real/cc2.stream" in selected, "it now skips more than that 1 file"

    def test_an_unreadable_seat_record_does_not_grant_the_exemption(self, tmp_path):
        f = self._round(tmp_path, "panel_broken", None)
        (f.parents[3] / "cc2.json").write_text("{not json", encoding="utf-8")
        assert _is_harvest_of_a_demonstrably_real_round(f) is False

