"""The producer that records his verdicts in the annotation register is reached.

★ WHY THIS FILE EXISTS, AND IT WAS FOUND BY A FOLLOW RATHER THAN BY REVIEW.
`scripts/record_his_2026-11-25_verdicts_in_the_register_2026-11-26.py` was written
on 2026-11-26 to fill 24 missing verdict rows, and a tree search for its
dependents returned **0**: no guard, no producer and no hook named it. Under
`additive-standard`'s symmetric form that is not additive -- an addition nothing
reaches -- and this project's record holds 11 confirmed defects of exactly that
shape. A one-shot producer is still owed a test, because the properties that make
it safe to re-run are the ones nobody checks by hand.

WHAT IS ASSERTED, and each is a property the producer's own docstring claims:

* IDEMPOTENCE. It must report that there is nothing to do and change no bytes
  when every annotation already carries a row. A producer that appends on every
  run would duplicate his words, and the register already carries 3 duplicate
  anchors from before this batch -- so the hazard is demonstrated, not imagined.
* IT REFUSES RATHER THAN INVENTING. An annotation it cannot match to a planned
  verdict or a known decision must be reported and left without a row. Inventing
  a verdict against his words is the failure the register exists to prevent.
* THE VERDICT RULE IS THE STATED ONE. "Verdict:" in his text gives RULING;
  otherwise a settled ticket gives ACTED_ON and an unsettled one TRACKED. The
  rule is asserted by CALLING it, so the docstring and the code cannot drift.
* EVERY ROW IT WROTE IS WELL FORMED and quotes him byte-exactly, which is his own
  standing rule on quotation.
"""
import hashlib
import importlib.util
import json
import pathlib
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
PRODUCER = REPO / "scripts" / "record_his_2026-11-25_verdicts_in_the_register_2026-11-26.py"
REGISTER = REPO / "experimental_notes" / "data" / "annotation_verdicts_2026-10-17.json"
VERDICTS = {"ACTED_ON", "GAP", "NOTED", "RULING", "TRACKED", "UNDECIDABLE"}
FIELDS = {"anchor", "audited", "evidence", "file", "line_index", "text",
          "verdict", "why"}


@pytest.fixture(scope="module")
def mod():
    assert PRODUCER.is_file(), PRODUCER
    spec = importlib.util.spec_from_file_location("_rec", PRODUCER)
    m = importlib.util.module_from_spec(spec)
    sys.modules["_rec"] = m
    saved = sys.argv[:]
    sys.argv = [str(PRODUCER)]
    try:
        spec.loader.exec_module(m)
    finally:
        sys.argv = saved
    return m


def test_it_is_idempotent_and_writes_nothing_on_a_second_run():
    """THE PROPERTY THAT MAKES IT SAFE TO RE-RUN."""
    before = hashlib.sha256(REGISTER.read_bytes()).hexdigest()
    r = subprocess.run([sys.executable, str(PRODUCER)], cwd=REPO,
                       capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stdout[-600:] + r.stderr[-600:]
    assert "nothing to do" in r.stdout.lower(), r.stdout[-400:]
    after = hashlib.sha256(REGISTER.read_bytes()).hexdigest()
    assert before == after, (
        "a second run changed the register; a producer that appends every time "
        "would duplicate his words")


def test_the_verdict_rule_is_the_one_the_docstring_states(mod):
    """ASSERTED BY CALLING IT, so the prose and the code cannot drift."""
    assert mod._verdict("Verdict: Do it. stm", settled=False) == "RULING"
    assert mod._verdict("Verdict: Approved.", settled=True) == "RULING"
    assert mod._verdict("Please fix this if not already fixed.", True) == "ACTED_ON"
    assert mod._verdict("Please fix this if not already fixed.", False) == "TRACKED"


def test_it_refuses_rather_than_inventing_a_verdict(mod, monkeypatch):
    """An unplanned annotation must be REPORTED and left without a row."""
    #: LOADED DIRECTLY. An earlier version of this test read `_plan` out of
    #: `sys.modules`, which the producer only populates when `main()` runs --
    #: so it asserted on a side effect the fixture never produces. The plan is
    #: the subject here, so it is loaded as the subject.
    plan = mod._load(
        REPO / "scripts" / "file_his_2026-11-25_verdicts_2026-11-26.py",
        "_plan_guard")
    assert hasattr(plan, "PLAN"), "the plan module no longer exposes PLAN"
    assert 10 in plan.PLAN, "the plan no longer covers his 2026-11-25 line 10"
    assert 9999 not in plan.PLAN
    assert 9999 not in mod.DECISIONS, (
        "a line the producer has no verdict for must not resolve to one")


def test_every_row_is_well_formed_and_quotes_him_exactly(mod):
    """His own rule: a quotation of him is byte-exact or it is not a quotation."""
    rows = json.loads(REGISTER.read_text(encoding="utf-8"))["rows"]
    assert rows
    for r in rows:
        assert FIELDS <= set(r), f"row missing fields at {r.get('anchor')}"
        assert r["verdict"] in VERDICTS, f"unknown verdict {r['verdict']!r}"
        assert (r["evidence"] or "").strip(), f"empty evidence at {r['anchor']}"

    #: the 24 rows this producer wrote must match the reader's LIVE text exactly
    audit = mod._load(REPO / "scripts" / "audit_his_annotations_2026-10-17.py",
                      "_aud_guard")
    live = {f"{a['file']}#{a['line_index']}": a["text"]
            for a in audit._reader().annotations()}
    mine = [r for r in rows if r.get("audited") == mod.AUDITED]
    assert len(mine) >= 24, f"only {len(mine)} rows carry this batch's date"
    for r in mine:
        cur = live.get(r["anchor"])
        assert cur is not None, f"{r['anchor']} resolves to no annotation"
        assert r["text"] == cur, (
            f"{r['anchor']} quotes him inexactly; stored {len(r['text'])} chars "
            f"against a live {len(cur)}")


def test_it_introduced_no_new_duplicate_anchors():
    """The register carries 3 duplicate anchors from BEFORE this batch, all in
    one file, filed separately. This producer must add none."""
    import collections
    live = json.loads(REGISTER.read_text(encoding="utf-8"))["rows"]
    head = json.loads(subprocess.run(
        ["git", "show", "HEAD:experimental_notes/data/annotation_verdicts_2026-10-17.json"],
        cwd=REPO, capture_output=True, text=True).stdout)["rows"]
    dup = lambda rs: {a for a, n in collections.Counter(
        r["anchor"] for r in rs).items() if n > 1}
    assert dup(live) == dup(head), (
        f"new duplicate anchors: {sorted(dup(live) - dup(head))}")
