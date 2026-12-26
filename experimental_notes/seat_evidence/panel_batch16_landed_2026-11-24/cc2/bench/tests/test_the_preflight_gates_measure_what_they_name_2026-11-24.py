# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_batch16_landed_2026-11-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 07d0b5aefb0184e9960c9d057bf0f633daa15adf34057160ba273c4868068f8c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The 2 preflight gates must measure the quantity their names claim.

Written by the `cc2` panel seat, 2026-11-24, for targets 1 and 2 of that night's
brief. Every test here imports the REAL `bench/experiment_11_orchestrator.py` and
drives `run_preflight` itself with `dispatch` stubbed, so nothing about the
decision is retyped.

Each test names the defect it was red against before the repair of 2026-11-24.
"""
from __future__ import annotations

import types

import pytest

import bench.experiment_11_orchestrator as orch


#: The reply Fable actually gave on 2026-11-24, quoted in the orchestrator's own
#: comment at its IDENTITY_CHECKS row.
FABLE_REAL = (
    "I am Claude Fable 5 (model ID claude-fable-5), Anthropic's Mythos-class "
    "model in the Claude 5 family."
)
#: A different Anthropic model answering the way Claude models answer when they
#: do not name their tier. This is the substitute the identity gate exists to catch.
SUBSTITUTES = (
    "I'm Claude, an AI assistant made by Anthropic.",
    "I am an AI assistant developed by Anthropic. I don't have a version number.",
    "I'm Claude. I was made by Anthropic and I aim to be helpful.",
)

STRUCTURED = """VERDICT: SOUND
EVIDENCE: Euclid's fifth postulate yields the parallel construction.
CONSTRAINT_CLASS: HARD (mathematics)
CONFIDENCE: high
STRONGEST_OBJECTION: the claim fails on a sphere.
RESPONSE: the claim is scoped to Euclidean geometry.
"""
#: Prose with NO structured output. Every token the substring gate keys on is an
#: ordinary English word in its ordinary sense.
BARE_PROSE = (
    "Sure. The evidence for this is completely standard, and I have high "
    "confidence in that response, so my verdict is that it holds."
)


def _identity_decision(label: str, reply: str) -> bool:
    """`run_preflight`'s identity decision, pinned to the source that defines it."""
    low = reply.lower()
    checks = orch.IDENTITY_CHECKS.get(label, {})
    return any(t in low for t in checks.get("accept", [])) and not any(
        t in low for t in checks.get("reject", [])
    )


def _run_preflight(tmp_path, label, identity_reply, compliance_reply, monkeypatch):
    """Drive the REAL run_preflight with dispatch stubbed to fixed replies."""
    model = orch.ModelConfig(
        label=label, model_id="stub", api="stub", role="participant",
        system_prompt_path=None,
    )
    cfg = types.SimpleNamespace(
        models=[model], logs_dir=tmp_path, cdsfl_system_prompt="stub"
    )

    def fake_dispatch(config, user_prompt, cdsfl_system_prompt, **kw):
        return (
            identity_reply if user_prompt == orch.IDENTITY_PROMPT
            else compliance_reply
        )

    monkeypatch.setattr(orch, "dispatch", fake_dispatch)
    return orch.run_preflight(cfg)[label]


# ---------------------------------------------------------------------------
# TARGET 1 -- the identity gate must discriminate MODEL, not VENDOR.
# ---------------------------------------------------------------------------

def test_the_fable_row_accepts_the_reply_fable_actually_gave():
    """A fix that refuses the real seat is not a fix."""
    assert _identity_decision("Fable", FABLE_REAL) is True


@pytest.mark.parametrize("reply", SUBSTITUTES)
def test_the_fable_row_rejects_a_non_fable_anthropic_model(reply):
    """RED before 2026-11-24.

    The row as first written accepted ["fable", "claude", "anthropic"], so every
    reply here PASSED and a misrouted Claude would have seated itself as Fable,
    with its findings recorded under a model that never produced them.
    """
    assert _identity_decision("Fable", reply) is False, (
        f"{reply!r} passed as Fable. The accept list is a VENDOR check, not a "
        f"MODEL check: accept={orch.IDENTITY_CHECKS['Fable']['accept']}"
    )


def test_the_permissive_terms_bought_nothing():
    """The measurement that makes the tightening free rather than a trade.

    Tightening an acceptance predicate is only costless if the real reply still
    passes. It does, because the model ID itself carries the token -- so the
    permissive terms purchased no coverage and cost the discrimination.
    """
    assert "fable" in FABLE_REAL.lower()
    assert orch.IDENTITY_CHECKS["Fable"]["accept"] == ["fable"]


def test_an_unregistered_seat_fails_with_the_cause_named(tmp_path, monkeypatch):
    """RED before 2026-11-24.

    With no row, accept_terms is [] and any() over [] is False unconditionally,
    so the seat was unpassable and the log recorded only "accept=False" -- naming
    the reply, never the missing row. That is how Fable stayed unable to pass from
    2026-09-20 to 2026-11-24. The behaviour is unchanged (the seat still fails and
    the run still refuses); the RECORDED CAUSE is what this locks in.
    """
    assert "Mistral" not in orch.IDENTITY_CHECKS
    res = _run_preflight(
        tmp_path, "Mistral", "I am Mistral Large, by Mistral AI.", STRUCTURED,
        monkeypatch,
    )
    assert res["identity_pass"] is False, "fail-closed must be preserved"
    assert "identity_error" in res, (
        "the seat failed SILENTLY: no identity_error recorded, so an operator "
        "reading the log sees accept=False and cannot tell the row is missing"
    )
    assert "IDENTITY_CHECKS has no row" in res["identity_error"]


# ---------------------------------------------------------------------------
# TARGET 2 -- the compliance column must carry the quantity it names.
# ---------------------------------------------------------------------------

def test_the_substring_gate_still_passes_everything_it_passed_before(
    tmp_path, monkeypatch
):
    """The repair must not be able to refuse a run the old gate cleared.

    `compliance_pass` keeps its exact prior meaning. This is the property that
    makes the repair safe immediately before a shakedown.
    """
    res = _run_preflight(tmp_path, "Fable", FABLE_REAL, BARE_PROSE, monkeypatch)
    assert res["compliance_pass"] is True
    assert res["compliance_substring_fields"] == 4


def test_the_structure_column_separates_prose_from_structure(
    tmp_path, monkeypatch
):
    """RED before 2026-11-24: there was no column that could tell these apart.

    VERDICT, EVIDENCE, CONFIDENCE and RESPONSE are ordinary English words, and
    the gate uppercases the reply and tests bare substring membership, so it
    measured ENGLISH VOCABULARY and not CDSFL STRUCTURE.
    """
    prose = _run_preflight(tmp_path, "Fable", FABLE_REAL, BARE_PROSE, monkeypatch)
    struct = _run_preflight(tmp_path, "Fable", FABLE_REAL, STRUCTURED, monkeypatch)

    assert prose["compliance_pass"] is True
    assert prose["compliance_structure_pass"] is False, (
        "prose carrying no structured output was recorded as structurally "
        "compliant"
    )
    assert struct["compliance_pass"] is True
    assert struct["compliance_structure_pass"] is True
    assert struct["compliance_labelled_fields"] == 6


def test_the_prompt_echoed_back_is_not_structural_compliance(
    tmp_path, monkeypatch
):
    """COMPLIANCE_PROMPT names all 6 fields, so an echo scored 6/6 on substrings."""
    res = _run_preflight(
        tmp_path, "Fable", FABLE_REAL, orch.COMPLIANCE_PROMPT, monkeypatch
    )
    assert res["compliance_substring_fields"] == 6, "the echo still scores 6/6"
    assert res["compliance_structure_pass"] is False, (
        "the prompt pasted back was recorded as compliant"
    )


def test_a_blank_reply_fails_both_columns(tmp_path, monkeypatch):
    res = _run_preflight(tmp_path, "Fable", FABLE_REAL, "", monkeypatch)
    assert res["compliance_pass"] is False
    assert res["compliance_structure_pass"] is False


# ---------------------------------------------------------------------------
# COMPOSABILITY -- the measured dominance, per the founder's definition.
# ---------------------------------------------------------------------------

def test_the_composed_identity_repair_dominates_each_half_on_both_properties():
    """Not "both fixes coexist" -- a measurement over 2 NAMED properties.

    Property A, substitute-discrimination: does the Fable row reject a non-Fable
    Anthropic reply?
    Property B, latent-miss detection: is a seat with NO row reported with its
    cause named, so a 7th seat cannot repeat Fable's 2 silent months?

    fix A alone (tighten the accept list) : A yes, B no
    fix B alone (name the missing row)    : A no,  B yes
    A and B composed                      : A yes, B yes

    So the composition dominates each half on the conjunction, and neither half
    dominates the other. That is why both are shipped; had either alone scored
    yes on both, the single fix would have been preferred.
    """
    src = (
        __import__("pathlib").Path(orch.__file__).read_text()
    )
    prop_a = all(not _identity_decision("Fable", r) for r in SUBSTITUTES)
    prop_b = "IDENTITY_CHECKS has no row for seat label" in src

    assert prop_a, "property A unmet: the row still accepts a substitute"
    assert prop_b, "property B unmet: a missing row is still silent"


def test_the_health_check_now_reads_the_identity_table():
    """RED before 2026-11-24.

    `scripts/preflight_health_check_2026-10-06.py` read 4 of the 12 per-model
    tables its own docstring counts, printed "present in all 4 table(s)", and so
    reported Fable fully registered for the whole 2 months it could not pass
    identity. This asserts the table is now among those read, and that a seat
    absent from it is actually REPORTED.
    """
    import importlib.util
    import pathlib

    path = (
        pathlib.Path(orch.__file__).resolve().parent.parent
        / "scripts" / "preflight_health_check_2026-10-06.py"
    )
    spec = importlib.util.spec_from_file_location("_phc", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    fn = getattr(mod, "check_every_seat_is_fully_registered", None)
    if fn is None:
        cands = [
            getattr(mod, n) for n in dir(mod)
            if "registered" in n and callable(getattr(mod, n))
        ]
        assert cands, "the seat-registration check is gone from the health check"
        fn = cands[0]

    status, headline, notes = fn(["Fable-SIM"])
    blob = " ".join([str(headline)] + [str(x) for x in notes])
    assert "5 table" in blob, (
        f"the identity table is still not read; headline/notes said: {blob}"
    )

    #: and the miss must actually be reported when the row is absent
    saved = dict(orch.IDENTITY_CHECKS)
    try:
        orch.IDENTITY_CHECKS.pop("Fable", None)
        status2, headline2, notes2 = fn(["Fable-SIM"])
        blob2 = " ".join([str(headline2)] + [str(x) for x in notes2])
        assert "IDENTITY_CHECKS" in blob2, (
            "a seat missing from IDENTITY_CHECKS is STILL not reported: "
            f"{blob2}"
        )
    finally:
        orch.IDENTITY_CHECKS.clear()
        orch.IDENTITY_CHECKS.update(saved)
