#!/usr/bin/env python3
"""HIS 2026-11-26 INSTRUCTION, EXECUTED: seats triage, and only 5 things reach him.

★ WHAT THIS GUARDS, in his words: *"the models in the panel review and our
experiments should be able to accurately generate their own severity rating ...
that can then be included in their ticket stores ... so that the work that lands
on my desk should be both minimal"*.

★ IT EXECUTES EVERY LAYER RATHER THAN READING IT. `execute-do-not-grep`: a test
that asserts on the source text of a module asserts only that the module
describes itself consistently. So the SYSTEM prompt is built by executing the
dispatcher module, the parser is called on known inputs, and the store partition
is exercised on a REAL temporary store with real writes.

★ THE VALIDATION CASES ARE KNOWN ANSWERS IN BOTH DIRECTIONS. A parser that
returns 0 rows on every input would pass a test that only checks "prose is not a
row". `the passing input cannot test a defence`: the well-formed cases must
PARSE and the malformed ones must COMPLAIN, or the instrument is untested.
"""
from __future__ import annotations
import importlib.util
import json
import pathlib
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

PARSER = REPO / "scripts" / "the_seats_triage_their_own_findings_2026-11-26.py"
DISPATCHER = REPO / "bench" / "confer_maths_panel_2026-09-05.py"


def _load(path: pathlib.Path, name: str):
    """Import a script by path with a CLEAN argv.

    The scripts answer `--help` at import time, so pytest's own argv would be
    parsed as theirs. This trap has cost this session 3 separate repairs.
    """
    saved = sys.argv
    sys.argv = [str(path)]
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.argv = saved


@pytest.fixture(scope="module")
def tri():
    assert PARSER.is_file(), f"the parser is missing: {PARSER}"
    return _load(PARSER, "tri_mod")


@pytest.fixture(scope="module")
def system_prompt():
    """The REAL SYSTEM string, produced by executing the dispatcher."""
    return _load(DISPATCHER, "panel_mod").SYSTEM


# ── THE ASK REACHES EVERY SEAT ─────────────────────────────────────────────

def test_the_system_prompt_asks_every_seat_for_a_severity(system_prompt):
    """The clause is in the EXECUTED string, not merely in the file."""
    for needle in ("TRIAGE |", "severity=CRITICAL", "NON_CRITICAL"):
        assert needle in system_prompt, f"SYSTEM does not carry {needle!r}"


def test_the_system_prompt_carries_the_INSTRUCTION_not_only_the_format(system_prompt):
    """★ THIS TEST EXISTS BECAUSE A MUTATION FOUND ITS ABSENCE.

    `scripts/the_triage_axis_mutations_2026-11-26.py` removed the instruction
    sentence "TRIAGE EVERY FINDING YOU RETURN" and the guard stayed GREEN on 25
    tests, because every assertion checked the FORMAT LINE, which sits in a
    separate string literal and survived. A seat would then have received a
    pipe-delimited format with nothing telling it to fill one in. The format and
    the instruction are 2 things and each needs its own assertion.
    """
    assert "TRIAGE EVERY FINDING YOU RETURN" in system_prompt, (
        "SYSTEM carries the format line but not the instruction to use it")
    assert "1 line per finding" in system_prompt
    assert "does NOT read your prose" in system_prompt, (
        "the seat is not told the parser ignores prose, so a seat that writes "
        "its severity in a sentence will have it silently dropped")


def test_the_system_prompt_names_all_5_escalation_categories(system_prompt):
    """5, not 4: his 2 messages give different 4th categories and BOTH are kept."""
    from bench.ticket_store import ESCALATIONS
    assert len(ESCALATIONS) == 5
    for cat in ESCALATIONS:
        assert cat in system_prompt, f"SYSTEM does not name {cat}"


def test_the_system_prompt_says_difficulty_is_not_grounds_to_escalate(system_prompt):
    """His standing rule: a hard or contested judgement is NOT one of the 4/5."""
    assert "not grounds to escalate" in system_prompt
    assert "difficulty is the panel" in system_prompt


# ── THE PARSER, ON KNOWN ANSWERS IN BOTH DIRECTIONS ────────────────────────

WELL_FORMED = [
    "TRIAGE | the cut is a constant | severity=CRITICAL | escalate=NONE "
    "| why=rewrites archived verdicts",
    "  - TRIAGE | x | severity=NON_CRITICAL | escalate=NONE | why=cosmetic only here",
    "> TRIAGE | y | severity=CRITICAL | escalate=SAFETY | why=disables a safety check",
    "TRIAGE | a | severity=critical | escalate=none | why=lowercase is accepted",
]

MALFORMED = [
    "TRIAGE | z | severity=MEDIUM | escalate=NONE | why=not a real severity ok",
    "TRIAGE | z | severity=CRITICAL | escalate=URGENT | why=not a real category ok",
    "TRIAGE | z | severity=CRITICAL | escalate=NONE | why=short",
    "TRIAGE |  | severity=CRITICAL | escalate=NONE | why=no title at all here",
]

NOT_A_ROW = [
    "The severity here is critical and it blocks B20.",
    "I rate this CRITICAL. severity=CRITICAL",
    "",
]


@pytest.mark.parametrize("text", WELL_FORMED)
def test_a_well_formed_line_parses(tri, text):
    rows, bad = tri.parse_triage(text)
    assert len(rows) == 1, f"expected 1 row from {text!r}, got {rows} / {bad}"
    assert not bad
    assert rows[0]["severity"] in ("CRITICAL", "NON_CRITICAL")
    assert len(rows[0]["why"]) >= 12


@pytest.mark.parametrize("text", MALFORMED)
def test_a_malformed_line_complains_and_is_not_a_row(tri, text):
    """An attempted line that is wrong is a COMPLAINT, never a silent row."""
    rows, bad = tri.parse_triage(text)
    assert rows == [], f"a malformed line became a row: {rows}"
    assert len(bad) == 1, f"a malformed line produced no complaint: {text!r}"


@pytest.mark.parametrize("text", NOT_A_ROW)
def test_prose_is_never_a_row(tri, text):
    """The parser must not infer a severity from prose, in either direction."""
    rows, bad = tri.parse_triage(text)
    assert rows == []
    assert bad == []


def test_a_realistic_multi_finding_reply_parses_every_line(tri):
    reply = (
        "My analysis found three defects.\n\n"
        "TRIAGE | domain cut applied retroactively | severity=CRITICAL "
        "| escalate=SPEC_OR_PERFORMANCE | why=moves 11320 archived severities\n"
        "TRIAGE | depth limit only reports | severity=NON_CRITICAL "
        "| escalate=NONE | why=reported only, no behaviour change\n"
        "TRIAGE | window bound drops offset | severity=NON_CRITICAL "
        "| escalate=NONE | why=off by one hour at the boundary\n")
    rows, bad = tri.parse_triage(reply)
    assert len(rows) == 3, f"{rows}"
    assert not bad
    assert [r["severity"] for r in rows] == ["CRITICAL", "NON_CRITICAL", "NON_CRITICAL"]
    assert rows[0]["escalate"] == "SPEC_OR_PERFORMANCE"
    assert rows[1]["escalate"] == ""


def test_the_seat_reply_walker_finds_text_at_any_key(tri, tmp_path):
    """A seat's reply shape varies by round, so the walker must not name 1 path."""
    d = tmp_path / "round"
    d.mkdir()
    (d / "cc2.json").write_text(json.dumps(
        {"outer": {"deep": [{"body": "TRIAGE | q | severity=CRITICAL "
                                     "| escalate=NONE | why=buried deep in json"}]}}))
    got = tri.seat_text(d, "cc2")
    rows, bad = tri.parse_triage(got)
    assert len(rows) == 1 and not bad, f"{got!r} -> {rows} / {bad}"


def test_a_missing_seat_reply_is_empty_not_an_error(tri, tmp_path):
    d = tmp_path / "round"
    d.mkdir()
    assert tri.seat_text(d, "fable") == ""


# ── THE STORE PARTITION, ON REAL WRITES ────────────────────────────────────

@pytest.fixture
def store(tmp_path):
    from bench.ticket_store import TicketStore
    return TicketStore(tmp_path / "t.jsonl")


def _file_one(store, title="a defect"):
    """File 1 real ticket. `propose` returns (ticket, outcome); only `created`
    is new work, which is the store's own contract and is asserted here so a
    silent dedup cannot make a partition test pass on 1 ticket."""
    t, outcome = store.propose(
        kind="pf", title=title, verbatim=f"{title} verbatim text here",
        source="panel", source_ref="test")
    assert outcome == "created", f"expected a new ticket, got {outcome}"
    return t


def test_an_escalation_must_be_one_of_his_categories(store):
    from bench.ticket_store import ESCALATIONS
    t = _file_one(store)
    with pytest.raises(ValueError, match="escalation must be 1 of"):
        store.set_escalation(t.tid, "URGENT", "not one of his five categories")
    for cat in ESCALATIONS:
        store.set_escalation(t.tid, cat, f"a stated reason for {cat} here")


def test_an_escalation_must_state_why(store):
    t = _file_one(store)
    with pytest.raises(ValueError, match="at least 12 characters"):
        store.set_escalation(t.tid, "SAFETY", "short")


def test_an_empty_escalation_means_mine_and_needs_no_reason(store):
    """Clearing is always allowed: the default is MINE, which is his instruction."""
    t = _file_one(store)
    store.set_escalation(t.tid, "SAFETY", "a safety impact stated here")
    cleared = store.set_escalation(t.tid, "", "")
    assert cleared.escalation == ""


def test_his_queue_and_my_queue_partition_the_open_set_exactly(store):
    """PARTITION, executed: no ticket in both, none in neither, at every step."""
    #: ★ THE 6 TITLES MUST BE GENUINELY DISTINCT. The first version used
    #: "defect number 0".."defect number 5" and the store's own similarity
    #: dedup returned `reworded-match` on the 2nd, so the partition would have
    #: been asserted over 1 ticket rather than 6. The store was right and the
    #: fixture was wrong; the assertion in `_file_one` is what caught it.
    DISTINCT = [
        "the window bound loses its timezone offset entirely",
        "severity cut hardcoded as a float constant in evidence",
        "panel round directory lacks any full record note",
        "heredoc write target attributed to an anchor string",
        "memory index line exceeds the hundred fifty char limit",
        "depth limit reported but never terminates the work",
    ]
    ts = [_file_one(store, d) for d in DISTINCT]
    for t in ts[:2]:
        store.set_escalation(t.tid, "SAFETY", "a safety impact stated here")
    o = {t.tid for t in store.open_tickets()}
    h = {t.tid for t in store.his_queue()}
    m = {t.tid for t in store.my_queue()}
    assert h & m == set(), "a ticket is in BOTH queues"
    assert h | m == o, "a ticket is in NEITHER queue"
    assert len(h) == 2, f"expected 2 escalated, got {len(h)}"


def test_an_escalated_ticket_is_not_workable_by_me(store):
    """The Stop gate must not prod for work that cannot be done here."""
    t = _file_one(store)
    assert t.tid in {x.tid for x in store.workable()}
    store.set_escalation(t.tid, "IRREDUCIBLE", "no tool can settle this one")
    assert t.tid not in {x.tid for x in store.workable()}
    assert t.tid in {x.tid for x in store.his_queue()}


def test_clearing_an_escalation_returns_the_ticket_to_my_workable_set(store):
    """The exclusion is reversible, so an escalation cannot strand work."""
    t = _file_one(store)
    store.set_escalation(t.tid, "FUNDAMENTAL", "changes how CDSFL works overall")
    assert t.tid not in {x.tid for x in store.workable()}
    store.set_escalation(t.tid, "", "")
    assert t.tid in {x.tid for x in store.workable()}


def test_the_escalation_is_recorded_in_the_notes_with_its_reason(store):
    """A stamp that leaves no audit trail cannot be reviewed afterwards."""
    t = _file_one(store)
    nt = store.set_escalation(t.tid, "LEGAL_ETHICAL", "licence terms are unclear")
    assert any("escalation LEGAL_ETHICAL" in n and "licence terms" in n
               for n in nt.notes), nt.notes


def test_a_legacy_row_without_the_new_fields_still_loads(store):
    """8357 rows on disk predate these 2 fields and must keep loading."""
    from bench.ticket_store import Ticket
    t = _file_one(store)
    d = json.loads(t.to_json())
    legacy = {k: v for k, v in d.items()
              if k not in ("escalation", "escalation_why")}
    back = Ticket(**legacy)
    assert back.escalation == ""
    assert back.escalation_why == ""
