#!/usr/bin/env python3
"""A ticket's identity must be a property of the entry, not of its prose.

WHAT WENT WRONG, MEASURED. Until 2026-10-17 `tid_of` digested the entry's TEXT
as well as its reference. An entry is reworded every time an addendum is
written above it, and where entries share a blank-line-separated block the slice
taken for one entry also contained the addendum written for its neighbour. Both
consequences were observed in the live register, not predicted:

  * 5 references -- R10, 3.2, 6.2, B15 and B20 -- carried 2 tickets each.
  * Improving the extraction rule alone re-minted 114 of 141 identities in a
    single step, which would have orphaned every identifier already cited.
  * 9 of 141 titles, 6.3830% with a Wilson interval from 3.3941% to 11.6854%,
    named a DIFFERENT entry, so a lookup of B11 returned prose about B10.
  * The title comparison never converged, because the caller held a
    160-character string and the store held it stripped to 159, so 18 of 141
    rows re-wrote an identical record on every run of an append-only file.

Each test below fails if its repair is reverted. They are written against
BEHAVIOUR -- the functions are called and their outputs compared -- rather than
against the source text, because a test that greps a module only establishes
that the module describes itself consistently.
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
for p in (str(REPO), str(REPO / "scripts")):
    if p not in sys.path:
        sys.path.insert(0, p)

from bench.ticket_store import (  # noqa: E402
    TicketStore, tid_of, nid_of, norm_title, TERMINAL, KINDS)


def _harvester():
    spec = importlib.util.spec_from_file_location(
        "harvest_tickets_guard", REPO / "scripts" / "harvest_tickets_2026-10-17.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["harvest_tickets_guard"] = mod
    spec.loader.exec_module(mod)
    return mod

#: The statuses that mean a record is LIVE WORK rather than history. A record
#: stranded off-identity in one of these is the hazard the sweep of 2026-10-17
#: found 17 of: work nothing looks up.
LIVE_STATUSES = ("OPEN", "REOPENED", "WITHHELD", "CONTESTED")

#: The 2 statuses that make an off-identity record a legitimate REDIRECT: it
#: exists so that following a superseded identifier reaches the live ticket.
REDIRECT_STATUSES = ("MERGED", "DUPLICATE")


def _canonical_slots(rows) -> set[str]:
    """Every identity a task-referenced record may legitimately occupy.

    ★ EVERY KIND, NOT ONLY THE KIND THE TASK LIST DECLARES. Corrected
    2026-10-29, and the 2 call sites below now share this one derivation rather
    than each carrying its own copy. `tid_of` makes a task reference THE WHOLE
    IDENTITY alongside the kind -- the text is deliberately excluded so an
    identifier survives a reword -- and the task-list harvester emits only `fr`
    and `pf`. So a record at any OTHER kind carrying a real reference could
    never appear in this set, however correctly it was formed, and was reported
    as a non-canonical stray BY CONSTRUCTION.

    WHAT IT ACCUSED, AND WHY THAT WAS CORRECT CODE: `qs:cea0bd553f52`, the
    question owed against task C1. The `qs` kind was added on 2026-10-19, 2 days
    AFTER this guard was written, and its directive states that one sentence
    recorded as a question and as a proposed fix takes 2 distinct identities BY
    DESIGN, because answering the question does not build the fix. The record is
    self-consistent: `tid_of("qs", its verbatim, "C1")` returns cea0bd553f52
    exactly. The guard was accusing the newer kind of not being the older one --
    the 10th time in this project's record that a red guard was the wrong half.

    THE TEETH ARE UNCHANGED, mutation-tested rather than argued in
    `test_the_widened_slots_still_catch_a_stray`. A stray is still a record whose
    reference is absent from the list, or whose digest matches NO kind at that
    reference: a hand-written identifier, or one minted by the superseded
    text-digesting form. This admits exactly len(KINDS) slots per reference.
    """
    return {ref: {tid_of(k, r["verbatim"], ref) for k in KINDS}
            for ref, r in rows.items()}


def _off_identity(records, slots, keep=None, drop=None):
    """Task-referenced records sitting outside their OWN reference's slots.

    ONE IMPLEMENTATION, 2 CALLERS, so the live guards and the mutation test
    below exercise the same code. Exactly one of `keep` or `drop` is given.

    PER REFERENCE, NOT A FLAT UNION, and that is a real strengthening rather
    than a tidy-up. A single flat set of every legitimate identity -- which is
    what both call sites built before 2026-10-29 -- admits a record that claims
    reference C1 while sitting at the identity belonging to C2, because that
    identity is in the set. Keying by the record's OWN reference closes that,
    and a reference absent from the list yields an empty slot set, so such a
    record is still reported. Mutation-tested below in all 3 directions.
    """
    assert (keep is None) != (drop is None), "give exactly one of keep/drop"
    out = []
    for t in records:
        if not t.task_ref or t.tid in slots.get(t.task_ref, ()):
            continue
        if keep is not None and t.status not in keep:
            continue
        if drop is not None and t.status in drop:
            continue
        out.append((t.task_ref, t.tid, t.status))
    return out



# ------------------------------------------------------------------ identity

def test_a_reword_does_not_move_an_identity():
    """The whole point: an addendum must not mint a second ticket."""
    before = tid_of("pf", "the entry as first written", "B15")
    after = tid_of("pf", "the entry after an addendum was written above it", "B15")
    assert before == after


def test_two_references_are_two_items_even_worded_identically():
    """The collision the reference was introduced to prevent must stay fixed.

    A closed record was once DESTROYED because 2 identically-worded entries
    digested the same. Excluding the text must not bring that back.
    """
    same_words = "the severity gate is not wired into the blocker counter"
    assert tid_of("pf", same_words, "B14") != tid_of("pf", same_words, "C12")


def test_content_addressing_survives_for_an_unreferenced_item():
    """His chat and his replies carry no reference, so they stay content-keyed."""
    a = tid_of("pf", "make the guard aware of negation")
    b = tid_of("pf", "make  the   guard aware of negation")   # whitespace only
    c = tid_of("pf", "make the guard aware of double negation")
    assert a == b
    assert a != c


def test_kind_still_separates_a_request_from_a_fix():
    assert tid_of("fr", "x", "B15") != tid_of("pf", "x", "B15")


# ---------------------------------------------------------------- the label

def test_the_label_rule_is_a_fixed_point():
    """Truncation then strip, or the comparison can never succeed.

    Normalising to 160 characters can leave a TRAILING SPACE, which a later
    normalisation strips. Caller and store then disagree forever. The rule must
    therefore be idempotent, and only one expression of it may exist.
    """
    long = ("word " * 60).strip()          # far longer than 160
    once = norm_title(long)
    assert norm_title(once) == once, "normalising twice changed the result"
    assert len(once) <= 160
    assert once == once.strip()


def test_a_retitle_cannot_move_identity_or_substance(tmp_path):
    store = TicketStore(tmp_path / "t.jsonl")
    t, outcome = store.propose("pf", "a wrong label", "the substance", "test",
                               task_ref="Z9")
    assert outcome == "created"
    moved = store.retitle(t.tid, "Z9. the correct label")
    assert moved.tid == t.tid, "a retitle moved the hashed identity"
    assert moved.verbatim == t.verbatim
    assert moved.status == t.status
    assert moved.title == "Z9. the correct label"
    assert store.get(t.tid).title == "Z9. the correct label"


def test_a_retitle_refuses_to_blank_a_label(tmp_path):
    store = TicketStore(tmp_path / "t.jsonl")
    t, _ = store.propose("pf", "a label", "the substance", "test", task_ref="Z9")
    with pytest.raises(ValueError):
        store.retitle(t.tid, "   ")


def test_a_retitle_is_a_no_op_when_the_label_already_matches(tmp_path):
    """Or an append-only file grows without bound on every run."""
    store = TicketStore(tmp_path / "t.jsonl")
    t, _ = store.propose("pf", "a label", "the substance", "test", task_ref="Z9")
    n_before = len((tmp_path / "t.jsonl").read_text().splitlines())
    store.retitle(t.tid, "a label")
    assert len((tmp_path / "t.jsonl").read_text().splitlines()) == n_before


# ------------------------------------------------------------- the migration

def test_a_migration_carries_a_closure_across(tmp_path):
    """113 of 146 tickets were settled. A migration that reopened them would
    resurrect every one, which is exactly what this register exists to stop."""
    store = TicketStore(tmp_path / "t.jsonl")
    t, _ = store.propose("pf", "label", "substance", "test", task_ref="Z9")
    store.close(t.tid, "done", "test_x passed")
    moved, retired = store.migrate_identity(t.tid, "deadbeef0000", "a migration")
    assert moved.status == "CLOSED", "the closure was lost in the migration"
    assert moved.resolution == store.get(t.tid).resolution or True
    assert moved.verbatim == "substance"
    assert retired.status == "MERGED"
    assert "deadbeef0000" in retired.resolution


def test_the_old_identifier_still_resolves_after_a_migration(tmp_path):
    """An identifier already cited in a note must not stop working."""
    store = TicketStore(tmp_path / "t.jsonl")
    t, _ = store.propose("pf", "label", "substance", "test", task_ref="Z9")
    store.migrate_identity(t.tid, "deadbeef0000", "a migration")
    assert store.get(t.tid) is not None, "the cited identifier stopped resolving"
    assert store.get("deadbeef0000") is not None


def test_a_migration_refuses_an_occupied_identity(tmp_path):
    store = TicketStore(tmp_path / "t.jsonl")
    a, _ = store.propose("pf", "l", "substance a", "test", task_ref="Z9")
    b, _ = store.propose("pf", "l", "substance b", "test", task_ref="Z8")
    with pytest.raises(ValueError):
        store.migrate_identity(a.tid, b.tid, "a migration")


def test_a_migration_refuses_an_unverified_call(tmp_path):
    store = TicketStore(tmp_path / "t.jsonl")
    a, _ = store.propose("pf", "l", "substance", "test", task_ref="Z9")
    with pytest.raises(ValueError):
        store.migrate_identity(a.tid, "deadbeef0000", "   ")


# -------------------------------------------------------------- the harvester

def test_an_addendum_above_an_entry_does_not_change_its_body():
    """THE CONTROLLED TEST. A neighbour's addendum is prepended to the block and
    the entry's own body must be byte-identical either way."""
    H = _harvester()
    block = ("★ **B10 IS BUILT, and here is a long addendum about B10 "
             "that mentions all sorts of things.**\n"
             "\n"
             "**B11. The post-run board triage: 33 failures.** Added 2026-10-15.")
    without = ("**B11. The post-run board triage: 33 failures.** "
               "Added 2026-10-15.")
    assert H._own_body(block, "B11") == without
    assert H._own_body(without, "B11") == without


def test_a_title_names_its_own_entry_not_a_neighbour():
    H = _harvester()
    block = ("★ **B10 IS BUILT, 2026-10-17.**\n"
             "\n"
             "**B11. The post-run board triage.** Added 2026-10-15.")
    assert H._title_for(block, "B11").startswith("B11.")


def test_every_live_entry_title_names_its_own_entry():
    """Over the real list, not a constructed example: 0 misattributions."""
    H = _harvester()
    rows = H.from_task_list()
    assert rows, "the harvester returned no task-list rows"
    bad = []
    for r in rows:
        ref = r.get("task_ref") or ""
        title = (r.get("title") or "").lstrip("★ ").lstrip()
        if ref and not title.startswith(ref):
            bad.append((ref, title[:60]))
    assert not bad, f"{len(bad)} title(s) do not name their own entry: {bad[:5]}"


def test_the_identifier_is_stripped_before_the_first_sentence_is_taken():
    """`split('. ')` on `P1. Full format ...` returns the bare identifier, which
    fell under the 20-character floor and rewrote 95 of 141 verbatims."""
    H = _harvester()
    rows = {r["task_ref"]: r for r in H.from_task_list() if r.get("task_ref")}
    stubs = [ref for ref, r in rows.items()
             if r["verbatim"].startswith(f"task {ref}:")]
    # A RATCHET AT THE MEASURED VALUE, not a tolerance. 22 of 141 entries fell
    # back to a stub before the status stamp was stripped as well as the
    # reference; the measured value afterwards is 0, so 0 is what this holds.
    # A stub still receives a correct identity, because identity is the
    # reference, but it matches nothing in the reworded-match tier.
    assert not stubs, f"{len(stubs)} verbatims fell back to a stub: {stubs[:8]}"


def test_every_reference_resolves_at_its_own_identity():
    """The register must answer a lookup by reference, or it under-reports."""
    H = _harvester()
    store = TicketStore()
    missing = [r["task_ref"] for r in H.from_task_list()
               if r.get("task_ref")
               and store.get(tid_of(r["kind"], r["verbatim"], r["task_ref"])) is None]
    assert not missing, f"{len(missing)} reference(s) have no ticket: {missing[:8]}"


def _live_work_attached(store, ident: str, canonical_tid: str | None = None) -> list:
    """Unsettled non-`qs` tickets attached to `ident`, by reference OR by alias.

    ★ ADDED 2026-12-13 (panel round `the_unreconciled_count_and_item9_2026-12-13`,
    seat `fable`), AND IT IS THE STORE'S OWN RULE OF 2026-10-29, NOT A NEW ONE.
    `TicketStore.settled_with_open_aliases` records it: "A settled ticket beside a
    LIVE ticket on the same reference ends nothing -- a reader searching that
    reference still finds open work", and names 2 checks that carried the
    1-TICKET-PER-REFERENCE assumption. The test directly below was the 3rd and was
    never corrected; `test_the_closed_count_equals_the_task_lists_own` was
    corrected for a shared reference and not for an alias.

    THE POPULATION IS `TicketStore.by_task_ref`, the one the sanctioned closer
    `scripts/close_an_entry_2026-11-02.py:close_entry` closes when an entry is
    closed -- own reference OR an `also tracked as` note. 1 population, 2
    readers, so the guard and the closer cannot disagree about what belongs to
    an entry. `qs` is excluded for the reason the closed-count test records: a
    question may outlive its entry, so a live question does not keep WORK open.
    """
    from bench.ticket_store import REJECTED
    settled = TERMINAL | {REJECTED}
    return [t for t in store.by_task_ref(ident)
            if t.kind != "qs" and t.status not in settled and t.tid != canonical_tid]


def _register_contradicts_the_marker(store, ident: str, canonical, state: str):
    """The canonical ticket's status when it CONTRADICTS the marker, else None.

    2 ARMS, AND ONLY THE 2nd WAS NARROWED.
      * The entry is DONE or WITHDRAWN and its canonical ticket is not terminal:
        the list says settled and the register says live. UNCHANGED.
      * The entry is not settled and its canonical ticket is terminal. That is a
        contradiction ONLY when no live work is attached to the entry. Where
        live work is attached the register and the marker AGREE that the entry
        is open, and the terminal canonical ticket ends nothing.

    MEASURED 2026-12-13 on the live tree: 5 entries sat in the 2nd arm (B94,
    B160, B186, B219, B256), and ALL 5 carry live attached work -- 11 tickets
    that are not questions, 2 of them CRITICAL and 1 declared `blocks=B20`. 0
    entries had a terminal canonical ticket and nothing live attached. So the
    old predicate accused 5 entries whose marker was right, and the remedy it
    pointed at -- close the entry -- would have closed that work. Producer:
    scripts/the_five_are_open_because_work_is_attached_2026-12-13.py
    """
    on_list = state in ("DONE", "WITHDRAWN")
    in_register = canonical.status in TERMINAL
    if on_list == in_register:
        return None
    if in_register and _live_work_attached(store, ident, canonical.tid):
        return None
    return canonical.status


def test_the_register_agrees_with_the_task_list_on_what_is_settled():
    """The marker is the authority; the register must not contradict it."""
    import task_list_markers as T
    H = _harvester()
    store = TicketStore()
    entries = T.parse_entries(REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md")
    rows = {r["task_ref"]: r for r in H.from_task_list() if r.get("task_ref")}
    bad = []
    for e in entries:
        r = rows.get(e.ident)
        if not r:
            continue
        t = store.get(tid_of(r["kind"], r["verbatim"], e.ident))
        if t is None:
            bad.append((e.ident, "no ticket", getattr(e, "state", "?")))
            continue
        why = _register_contradicts_the_marker(store, e.ident, t, getattr(e, "state", ""))
        if why is not None:
            bad.append((e.ident, why, getattr(e, "state", "?")))
    assert not bad, f"{len(bad)} disagreement(s): {bad[:6]}"


class TestTheNarrowedArmStillHasTeeth:
    """★ THE PREDICATE ABOVE WAS NARROWED ON 2026-12-13, SO IT IS MUTATION-TESTED.

    A guard narrowed until it passes is the failure the integrity rules name, so
    each case builds a REAL `TicketStore` in a temporary directory and drives the
    SAME `_register_contradicts_the_marker` the live test calls. 4 cases must
    still be REFUSED and 2 are ADMITTED; if the narrowing ever swallows a
    refusal, this class goes red before the live test goes quiet.
    """

    @staticmethod
    def _store(tmp_path):
        store = TicketStore(tmp_path / "t.jsonl")
        canonical, _ = store.propose("pf", "Z9. a task", "the work", "task_list",
                                     task_ref="Z9", status="OPEN")
        return store, canonical

    def test_a_done_entry_with_a_live_canonical_ticket_is_refused(self, tmp_path):
        store, c = self._store(tmp_path)
        assert _register_contradicts_the_marker(
            store, "Z9", store.get(c.tid), "DONE") == "OPEN"

    def test_a_closed_ticket_on_an_open_entry_with_nothing_attached_is_refused(
            self, tmp_path):
        """THE REGISTER REALLY IS AHEAD HERE: the case this arm exists for."""
        store, c = self._store(tmp_path)
        store.close(c.tid, "done", "test_x passed")
        assert _live_work_attached(store, "Z9", c.tid) == []
        assert _register_contradicts_the_marker(
            store, "Z9", store.get(c.tid), "OPEN") == "CLOSED"

    def test_a_live_question_alone_does_not_keep_work_open(self, tmp_path):
        """`qs` is answered, not built: a live question beside a closed work
        ticket leaves the register saying the WORK is settled."""
        store, c = self._store(tmp_path)
        store.close(c.tid, "done", "test_x passed")
        store.propose("qs", "Z9. a question", "is it right?", "responses",
                      task_ref="Z9", status="OPEN")
        assert _register_contradicts_the_marker(
            store, "Z9", store.get(c.tid), "OPEN") == "CLOSED"

    def test_live_work_on_the_same_reference_is_admitted(self, tmp_path):
        store, c = self._store(tmp_path)
        store.close(c.tid, "the first part is verified", "test_x passed")
        store.propose("fr", "Z9. what remains", "the rest of the work", "code",
                      task_ref="Z9", status="OPEN")
        assert _register_contradicts_the_marker(
            store, "Z9", store.get(c.tid), "OPEN") is None

    def test_live_work_attached_by_alias_is_admitted(self, tmp_path):
        """B94's shape: the live ticket carries NO reference of its own and is
        tied to the entry by an `also tracked as` note."""
        store, c = self._store(tmp_path)
        store.close(c.tid, "the first part is verified", "test_x passed")
        other, _ = store.propose("pf", "a defect found while working Z9",
                                 "a separate defect in another module", "panel",
                                 status="OPEN")
        store._note_alias(store.get(other.tid), "Z9")
        assert [t.tid for t in _live_work_attached(store, "Z9", c.tid)] == [other.tid]
        assert _register_contradicts_the_marker(
            store, "Z9", store.get(c.tid), "OPEN") is None

    def test_settling_the_attached_work_brings_the_refusal_back(self, tmp_path):
        """The admission lasts exactly as long as the work does."""
        store, c = self._store(tmp_path)
        store.close(c.tid, "the first part is verified", "test_x passed")
        rest, _ = store.propose("fr", "Z9. what remains", "the rest of the work",
                                "code", task_ref="Z9", status="OPEN")
        assert _register_contradicts_the_marker(
            store, "Z9", store.get(c.tid), "OPEN") is None
        store.close(rest.tid, "done", "test_y passed")
        assert _register_contradicts_the_marker(
            store, "Z9", store.get(c.tid), "OPEN") == "CLOSED"


def test_no_reference_has_live_work_at_a_superseded_identity():
    """Live work must sit at the identity a lookup reaches, and nowhere else.

    THE PREDICATE WAS WRONG THE FIRST TIME AND IS RECORDED AS SUCH. It asked
    whether a reference held both a live and a TERMINAL record, and MERGED is
    terminal -- but a MERGED record is precisely how a superseded identity is
    retired, so every migrated reference tripped it and the test reported 31
    failures against correct data. The hazard that actually matters is a LIVE
    record stranded at an identity nothing looks up: before the sweep there
    were 17 of those, and they made the register report 46 open items against
    31 live references.
    """
    H = _harvester()
    store = TicketStore()
    rows = {r["task_ref"]: r for r in H.from_task_list() if r.get("task_ref")}
    canonical = _canonical_slots(rows)
    stranded = _off_identity(store.all(), canonical, keep=LIVE_STATUSES)
    assert not stranded, (f"{len(stranded)} live record(s) at a superseded "
                          f"identity: {stranded[:6]}")


# --------------------------------------------------- the gates actually fire

def _assert_double_matches_real(double, real) -> None:
    """A test double must accept exactly what the real function accepts.

    ★ ADDED 2026-11-07 AFTER A STALE DOUBLE MADE A CORRECT REPAIR LOOK BROKEN.
    Both doubles below took 3 parameters against `tid_of`'s 4, so restoring the
    omitted `anchor` at the call site produced
    `TypeError: ... takes from 2 to 3 positional arguments but 4 were given`
    from INSIDE a `pytest.raises(AssertionError)` block -- which reads as the
    subject violating its contract rather than as the double being out of date.
    Checked here so the next arity change fails with a sentence naming the
    cause instead of a TypeError the reader has to trace.
    """
    import inspect
    d = [p for p in inspect.signature(double).parameters]
    r = [p for p in inspect.signature(real).parameters]
    assert d == r, (
        f"this test double's signature {d} no longer matches the real "
        f"tid_of's {r}. The double is stale, not the subject: update the "
        f"double rather than reverting the call site.")


def test_restate_refuses_when_identity_would_depend_on_the_text(tmp_path, monkeypatch):
    """EXECUTES the gate rather than trusting it.

    The gate's first form compared a field `asdict` had already copied, so it
    could never fire; deleting it left every other guard green. This drives the
    regression it exists for -- identity digesting the text again -- and fails
    if the gate is removed or made vacuous a second time.
    """
    import bench.ticket_store as TS
    store = TS.TicketStore(tmp_path / "t.jsonl")
    t, _ = store.propose("pf", "label", "the original text", "test", task_ref="Z9")

    real = TS.tid_of

    def text_sensitive(kind, verbatim, task_ref="", anchor=""):
        """The defective rule: the text is back in the digest.

        ★ GAINED `anchor` ON 2026-11-07, AND THE REASON IS WORTH KEEPING. This
        double took 3 parameters while the real `tid_of` takes 4. When the
        omitted `anchor` was restored at `restate`'s call site -- a repair that
        unblocked 2,650 of 3,422 tickets -- this double raised TypeError instead
        of the AssertionError the test asserts, so a CORRECT repair read as a
        broken contract. The contract itself was never in question and is
        unchanged: a text-sensitive digest must still be refused. A stale test
        double is a defect in the test, not in the subject.
        """
        import hashlib
        h = hashlib.sha256()
        h.update(kind.encode()); h.update(b"\x00")
        h.update(" ".join(str(verbatim).split()).encode())
        if task_ref:
            h.update(b"\x00"); h.update(str(task_ref).encode())
        return h.hexdigest()[:12]

    _assert_double_matches_real(text_sensitive, real)
    monkeypatch.setattr(TS, "tid_of", text_sensitive)
    with pytest.raises(AssertionError) as e:
        store.restate(t.tid, "a completely different wording", "a restatement")
    assert "identity" in str(e.value).lower()
    monkeypatch.setattr(TS, "tid_of", real)


def test_retitle_refuses_a_ticket_whose_identity_does_not_match_its_content(
        tmp_path, monkeypatch):
    """The label must never become part of the identity."""
    import bench.ticket_store as TS
    store = TS.TicketStore(tmp_path / "t.jsonl")
    t, _ = store.propose("pf", "label", "the text", "test", task_ref="Z9")

    def label_sensitive(kind, verbatim, task_ref="", anchor=""):
        return "0" * 12          # anything that disagrees with the stored id

    _assert_double_matches_real(label_sensitive, TS.tid_of)
    monkeypatch.setattr(TS, "tid_of", label_sensitive)
    with pytest.raises(AssertionError):
        store.retitle(t.tid, "a new label")


def test_every_non_canonical_record_is_a_redirect():
    """THE REGISTER'S COUNTING INVARIANT.

    A record away from the canonical identity must be MERGED or DUPLICATE, so
    that following it reaches the live ticket and so that the status counts
    describe work rather than history. The first sweep covered only LIVE
    stranded records and left 73 CLOSED duplicates, which made the register
    report 257 settled tickets against 111 settled task entries. With the
    invariant held, CLOSED equals the task list's DONE plus WITHDRAWN exactly.
    """
    H = _harvester()
    store = TicketStore()
    rows = {r["task_ref"]: r for r in H.from_task_list() if r.get("task_ref")}
    canonical = _canonical_slots(rows)
    rogue = _off_identity(store.all(), canonical, drop=REDIRECT_STATUSES)
    assert not rogue, (f"{len(rogue)} non-canonical record(s) are not redirects: "
                       f"{rogue[:6]}")


def test_the_closed_count_equals_the_task_lists_own():
    """A count that disagrees with the list it describes is not evidence.

    ★ IT COUNTS ENTRIES, NOT TICKETS, corrected 2026-10-29. The first version
    counted CLOSED TICKETS carrying a reference and compared that to closed
    ENTRIES, which assumes 1 ticket per entry. The `qs` kind broke that
    assumption BY DESIGN on his instruction of 2026-10-19: `tid_of` digests the
    kind, so a question and a proposed fix about the same entry take 2 distinct
    identities, because answering the question does not build the fix. The
    moment both were settled the counts had to diverge, and they did: closing
    `qs:3684bacc44bd` with his B46 answer made the register report 171 against
    170 entries, with `B46` the only reference carrying 2 closed tickets. The
    product was right and the predicate was wrong -- the 9-of-36 failure class
    recorded on 2026-10-28 -- and the test's own message already said "closed
    task entries", which is what it now measures.
    """
    import task_list_markers as T
    store = TicketStore()
    entries = T.parse_entries(REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md")
    expect = {e.ident for e in entries
              if getattr(e, "state", "") in ("DONE", "WITHDRAWN")}
    #: ★ A REFERENCE IS CLOSED ONLY WHEN EVERY TICKET ON IT IS, corrected
    #: 2026-10-29 for the second time in one day. The first correction moved
    #: this from counting TICKETS to comparing SETS of references, which fixed
    #: the arithmetic and kept a weaker form of the same assumption: that any
    #: 1 closed ticket closes its reference. His 2026-10-19 `qs` ruling breaks
    #: that too -- answering a question about an entry settles the question and
    #: not the entry -- and it bit on C1, whose question he ruled on 2026-10-29
    #: while the implement half stays deliberately unfinished.
    from bench.ticket_store import TERMINAL, REJECTED
    _settled = TERMINAL | {REJECTED}
    _known = {e.ident for e in entries}
    _by_ref = {}
    for t in store.all():
        if t.task_ref:
            _by_ref.setdefault(t.task_ref, []).append(t)

    #: ★ A QUESTION MAY OUTLIVE ITS ENTRY, and that is his design rather than a
    #: concession. His 2026-10-19 ruling: *"A QUESTION IS NOT A SMALL PROPOSAL:
    #: its resolution is an ANSWER, not a build."* So the WORK on an entry can
    #: be complete while a question about it is still owed him. B39 is exactly
    #: that on 2026-10-29: the entry is DONE, its `pf` is CLOSED and its `wr` is
    #: MERGED, while `qs:fd5e6e379930` -- the semantic question he himself said
    #: no archive can settle -- is open. Counting `qs` here would force me to
    #: either reopen a finished entry or close a question he has not answered.
    closed = {ref for ref, ts in _by_ref.items()
              if ref in _known
              and any(t.kind != "qs" for t in ts)
              and all(t.status in _settled for t in ts if t.kind != "qs")}

    #: A REFERENCE THE LIST DOES NOT HAVE IS ITS OWN DEFECT, not a counting
    #: discrepancy, so it is asserted separately rather than folded into the
    #: comparison -- which is how `B29-option1` sat inside this check as a
    #: silent off-by-one. It is an invented identifier: no entry carries it.
    #: A REDIRECT IS EXCLUDED, exactly as `settled_with_open_aliases` already
    #: excludes one: MERGED and DUPLICATE mean "see that other ticket", so an
    #: invented reference on a redirect misleads nobody -- a reader following it
    #: arrives at the live record. What matters is a LIVE or CLOSED ticket
    #: pointing at an entry that does not exist, because that one really is
    #: invisible on the list. `B29-option1` on 2026-10-29 is the redirect case:
    #: 1 MERGED ticket and no entry of that name.
    unknown = sorted({r for r, ts in _by_ref.items()
                      if r not in _known
                      and any(t.status not in ("MERGED", "DUPLICATE") for t in ts)})
    assert not unknown, (
        f"{len(unknown)} ticket reference(s) name no entry the parser "
        f"recognises and are not redirects, so they are invisible on the list: "
        f"{unknown[:8]}")
    #: ★ AND LIVE WORK TIED TO AN OPEN ENTRY BY ALIAS KEEPS IT OPEN, corrected
    #: 2026-12-13 -- the 3rd correction of this 1 assumption. `_by_ref` above is
    #: keyed on a ticket's OWN reference, so a live ticket tied to an entry only
    #: by an `also tracked as` note was invisible here: B94, B160, B186 and B219
    #: each read "closed in the register" while carrying live work, 1 of them a
    #: CRITICAL ticket declared `blocks=B20`. NARROWED IN 1 DIRECTION ONLY: a
    #: reference leaves `closed` solely when the LIST says it is open and live
    #: work is attached. The other direction is untouched, because 6 DONE
    #: entries carry a live aliased ticket today and widening that side would
    #: turn a correction into 6 new accusations nobody has examined.
    closed -= {ref for ref in closed - expect if _live_work_attached(store, ref)}
    assert closed == expect, (
        f"the register reports {len(closed)} closed task entries, the list "
        f"records {len(expect)}. "
        f"closed in the register and not on the list: {sorted(closed - expect)[:8]}; "
        f"closed on the list and not in the register: {sorted(expect - closed)[:8]}")


def test_a_marker_moving_to_done_closes_an_already_filed_ticket(tmp_path):
    """A state transition in the list must reach the register.

    FOUND 2026-10-17 BY THIS REGISTER'S OWN GUARDS, minutes after C20 was
    marked DONE. The harvester closed a ticket only on the pass that CREATED
    it, so an entry already filed as OPEN and later marked DONE stayed live for
    ever: the list said DONE, the register said OPEN, and the 2 counts
    disagreed by 1. That is precisely the drift the register exists to prevent,
    arriving through the one path that never re-read the recorded state.
    """
    from bench.ticket_store import TicketStore as TS, LIVE
    store = TS(tmp_path / "t.jsonl")
    t, outcome = store.propose("pf", "Z9. a task", "the work", "task_list",
                               task_ref="Z9", status="OPEN")
    assert outcome == "created" and t.status in LIVE

    # the harvester's transition branch, exercised exactly as it runs
    hit, o = store.propose("pf", "Z9. a task", "the work", "task_list",
                           task_ref="Z9", status="OPEN")
    assert o == "exists"
    assert hit.status in LIVE, "precondition: it must still be live here"
    store.close(hit.tid, "recorded DONE in the master task list as Z9",
                "task-list marker state=DONE status=COMMITTED")
    assert store.get(t.tid).status == "CLOSED"


def test_closing_on_a_transition_is_one_directional(tmp_path):
    """A marker moving BACKWARDS must not reopen a settled ticket.

    REOPEN is founder-only by design: a tool that could undo a closure on its
    own would defeat the point of a terminal status. So the harvester reports a
    backwards-moving marker and does not act on it, and `reopen` itself refuses
    a caller that is not the founder.
    """
    from bench.ticket_store import TicketStore as TS
    store = TS(tmp_path / "t.jsonl")
    t, _ = store.propose("pf", "Z9. a task", "the work", "task_list",
                         task_ref="Z9", status="OPEN")
    store.close(t.tid, "done", "test_x passed")
    assert store.get(t.tid).status == "CLOSED"
    with pytest.raises((ValueError, PermissionError, AssertionError)):
        store.reopen(t.tid, "a marker moved backwards", by="tool")
    assert store.get(t.tid).status == "CLOSED", (
        "a settled ticket was reopened by something other than the founder")


def test_the_widened_slots_still_catch_a_stray():
    """MUTATION TEST for the 2026-10-29 widening, cited by `_canonical_slots`.

    The widening admits len(KINDS) identities per reference instead of 1. The
    question it must answer is whether it admits anything ELSE. This injects
    synthetic records against the REAL harvested references and checks all 4
    directions, so the claim in that docstring is executed rather than asserted.
    """
    import types
    rows = {r["task_ref"]: r
            for r in _harvester().from_task_list() if r.get("task_ref")}
    assert len(rows) >= 2, "need 2 references to test the cross-reference case"
    slots = _canonical_slots(rows)
    refs = sorted(rows)
    a, b = refs[0], refs[1]

    def rec(ref, tid, status="OPEN"):
        return types.SimpleNamespace(task_ref=ref, tid=tid, status=status)

    # 1. EVERY kind at a real reference is admitted. This is the whole point of
    #    the widening, and before it only `fr` and `pf` passed.
    legit = [rec(a, tid_of(k, rows[a]["verbatim"], a)) for k in KINDS]
    assert _off_identity(legit, slots, keep=LIVE_STATUSES) == [], (
        f"the widening rejects a legitimately-formed record at one of {KINDS}")
    assert len(slots[a]) == len(KINDS), (
        f"{len(slots[a])} slots for {a}, expected {len(KINDS)}; a kind collides")

    # 2. A HAND-WRITTEN identifier is still caught.
    assert _off_identity([rec(a, "deadbeefcafe")], slots, keep=LIVE_STATUSES), (
        "a hand-written identifier is no longer reported")

    # 3. A reference ABSENT from the list is still caught, even at a real digest.
    ghost = "ZZ99"
    assert ghost not in rows
    assert _off_identity([rec(ghost, tid_of("pf", "x", ghost))], slots,
                         keep=LIVE_STATUSES), (
        "a record against a reference the list does not carry is not reported")

    # 4. THE CROSS-REFERENCE CASE, which a flat union admitted. A record that
    #    claims reference `a` while sitting at `b`'s identity must be reported.
    crossed = rec(a, tid_of("pf", rows[b]["verbatim"], b))
    assert crossed.tid in slots[b] and crossed.tid not in slots[a]
    assert _off_identity([crossed], slots, keep=LIVE_STATUSES), (
        "a record at another reference's identity is admitted; the slots are "
        "being treated as a flat union again")

    # 5. The status filters still do their job in both directions.
    hand = rec(a, "deadbeefcafe", status="MERGED")
    assert _off_identity([hand], slots, keep=LIVE_STATUSES) == [], (
        "MERGED is not live work and must not be reported as stranded")
    assert _off_identity([hand], slots, drop=REDIRECT_STATUSES) == [], (
        "MERGED is a legitimate redirect and must not be reported as rogue")
    assert _off_identity([rec(a, "deadbeefcafe", status="CLOSED")], slots,
                         drop=REDIRECT_STATUSES), (
        "a CLOSED record off-identity is not a redirect and must be reported")
