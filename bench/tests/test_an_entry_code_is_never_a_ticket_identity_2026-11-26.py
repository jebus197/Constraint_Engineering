"""An entry code may be an ALIAS on a ticket. It may never be its IDENTITY.

`tid_of` makes KIND plus `task_ref` the WHOLE identity when a `task_ref` is
present; the `anchor` is then ignored, because `task_ref` takes precedence. So
filing a second finding of the same kind against one task-list entry silently
OVERWRITES the first, and if the first was settled, `close()` lands on the
pre-existing ticket.

THIS HAPPENED TWICE ON 2026-11-26, IN ONE BATCH, AND THE SECOND TIME WAS AFTER
THE LESSON HAD BEEN WRITTEN DOWN:

* `pf:d9cc6568cd70` -- B144's long-standing OPEN ticket for the defunct 0.7
  severity cut -- was closed, although enforcement of the replacement is
  deliberately deferred and the work is unfinished.
* `frx:2b152f35fbc5` -- the bare-date ticket, already CLOSED against his own
  annotation at line 80 of his response file -- was overwritten with unrelated
  content and re-opened, which also broke the burndown generator, since that
  generator requires each of his annotation lines to resolve to exactly 1
  ticket and this one then resolved to 0.

Both were recoverable ONLY because the store is append-only. `reopen()`
correctly refused: a CLOSED ticket is terminal and only the founder may
resurrect one, so the wrong close could not simply be undone.

A note saying "remember to pass task_ref=''" would be the unwired addition
`additive-standard` forbids, and this project's own record settles it: *"The
failure was never the absence of a rule or a checker; it was never running the
checker."* So the rule is a CALLABLE -- `scripts/file_against_an_entry_2026-11-26.py`
-- and these tests EXECUTE it.
"""
import importlib.util
import pathlib
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))


@pytest.fixture(scope="module")
def fae():
    sp = importlib.util.spec_from_file_location(
        "fae_guard", REPO / "scripts" / "file_against_an_entry_2026-11-26.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["fae_guard"] = m
    sp.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def ts():
    from bench.ticket_store import TicketStore, tid_of
    return TicketStore, tid_of


def test_the_collision_is_real_or_this_whole_file_is_pointless(ts):
    """PRECONDITION. If `task_ref` did not dominate the identity there would be
    nothing here to defend, and the helper would be ceremony."""
    _TicketStore, tid_of = ts
    a = tid_of("pf", "TEXT ONE", "B144", "anchor-one")
    b = tid_of("pf", "TEXT TWO COMPLETELY DIFFERENT", "B144", "anchor-two")
    assert a == b, (
        "task_ref no longer dominates the identity; re-read the helper's "
        "justification before trusting it")

    c = tid_of("pf", "TEXT ONE", "", "anchor-one")
    d = tid_of("pf", "TEXT TWO COMPLETELY DIFFERENT", "", "anchor-two")
    assert c != d, "anchors must separate findings once the task_ref is dropped"
    assert c != a and d != a


def test_two_findings_against_one_entry_keep_separate_identities(fae, ts, tmp_path):
    """THE PROPERTY. Several findings against 1 entry is the normal case."""
    TicketStore, _tid_of = ts
    store = TicketStore(path=tmp_path / "t.jsonl") \
        if "path" in TicketStore.__init__.__code__.co_varnames \
        else pytest.skip("TicketStore takes no path override in this build")

    made = []
    for tag in ("first", "second"):
        t, _how = fae.file_against_entry(
            store, kind="pf", entry="B999",
            title=f"probe {tag}", verbatim=f"a distinct finding, the {tag} one",
            source="test", source_ref=f"probe:{tag}",
            anchor=f"probe-anchor:{tag}", subjects=("probe_symbol",))
        made.append(t)

    assert made[0].tid != made[1].tid, "the 2 findings collapsed onto 1 identity"
    for t in made:
        assert t.task_ref == "", "the entry code must not be the identity"
    reachable = {r.tid for r in store.by_task_ref("B999")}
    assert {t.tid for t in made} <= reachable, (
        "the alias was not recorded, so the entry code reaches nothing")


def test_it_refuses_a_missing_entry_or_a_missing_anchor(fae, ts, tmp_path):
    TicketStore, _ = ts
    if "path" not in TicketStore.__init__.__code__.co_varnames:
        pytest.skip("TicketStore takes no path override in this build")
    store = TicketStore(path=tmp_path / "t.jsonl")
    common = dict(kind="pf", title="x", verbatim="y", source="test",
                  source_ref="probe:z")
    with pytest.raises(ValueError, match="entry code is required"):
        fae.file_against_entry(store, entry="  ", anchor="a", **common)
    with pytest.raises(ValueError, match="ANCHOR is required"):
        fae.file_against_entry(store, entry="B999", anchor="   ", **common)


def test_the_demo_proves_the_claim_and_exits_zero(fae):
    """The module's own `__main__` demonstration must hold, since it is what a
    reader runs to check the justification."""
    assert fae._demo() == 0
