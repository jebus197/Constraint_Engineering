"""The spend gate refuses by SPEND POSSIBILITY, not by seat names. It guards money.

★ WHAT THE GATE IS FOR, IN ITS OWN WORDS. `scripts/suite_record.py:gate`
refuses a PAID dispatch when the last full-suite record is not green, and its
docstring states the justification: "A ROUND WITH 0 PAID SEATS IS NOT GATED, and
that is the rule working rather than bending. This gate's whole justification is
that unknown is not a licence to SPEND; where nothing is spent there is nothing
to protect." It also names the failure mode of over-refusing: "a red suite could
block the review that closes the entry that turns the suite green -- which is
not a guard, it is a deadlock."

★ THE DEFECT, FOUND 2026-12-01. The runner's call site at
`bench/reference_runner_v3.py:18827` computes `paid_seats` from the CONFIG'S
MODEL LABELS, counting every seat whose `api` is not `claude_cli`. For B20's
dry-run arm -- models CC2, Codex, Gemini, DeepSeek, ChatGPT -- that is 4 PAID
SEATS. But the arm's wrapper installs the paid tripwire BEFORE the runner runs,
in the same process:
    bench/tools/run_simulated_resumable_2026-11-08.py:88  install_paid_tripwire()
    bench/tools/run_simulated_resumable_2026-11-08.py:97  rc = R.main()
and the tripwire patches `socket.getaddrinfo` to refuse every paid host at the
TRANSPORT layer. So nothing could bill, and the gate was refusing a run that
spends zero. The count was of INTENT, not of POSSIBILITY.

★ WHY THIS IS NOT A LOOSENING, AND THE TESTS BELOW ARE THE ARGUMENT. A real paid
run never installs the tripwire, so the marker is absent and the gate refuses
exactly as before -- asserted here in both directions, including that the
refusal returns the instant the tripwire is removed. The marker is set by the
project's own canonical installer and is read off the LIVE patched function, not
inferred from a config or a filename.

★ THE DEPENDENCY IT CREATES, DISCLOSED. The gate now trusts that the tripwire
REMAINS installed after preflight. The tripwire's own docstring records a latent
hole of that shape -- 43 witnesses by exhaustive enumeration to length 6, a
solver returning satisfiable, producer
`scripts/is_the_tripwire_hole_reachable_2026-11-22.py` -- recorded as LATENT
because the actuator drives the wrapper as a separate process. This change makes
that hole's consequence larger if it ever becomes reachable.
"""
from __future__ import annotations

import importlib.util
import io
import json
import pathlib
import socket
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
SR_PATH = REPO / "scripts" / "suite_record.py"

RED = {"exit_code": 1, "failed": 41, "passed": 19367, "commit": "deadbeef",
       "when": "2026-12-01T06:00:00+00:00", "command": "pytest"}
GREEN = {"exit_code": 0, "failed": 0, "passed": 19408, "commit": "cafebabe",
         "when": "2026-12-01T06:00:00+00:00", "command": "pytest"}


@pytest.fixture()
def sr(tmp_path):
    """A FRESH module per test, with RECORD redirected away from the live file."""
    sys.path.insert(0, str(REPO / "scripts"))
    spec = importlib.util.spec_from_file_location("_sr_spend", SR_PATH)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.RECORD = tmp_path / "rec.json"
    return m


def _set(sr, state):
    if state is None:
        if sr.RECORD.exists():
            sr.RECORD.unlink()
    else:
        sr.RECORD.write_text(json.dumps(state), encoding="utf-8")


def _call(sr, paid, monkeypatch, override=False):
    out, err = io.StringIO(), io.StringIO()
    monkeypatch.delenv("RUNNER_SUITE_UNCHECKED", raising=False)
    if override:
        monkeypatch.setenv("RUNNER_SUITE_UNCHECKED", "1")
    try:
        #: `paid_apis` NAMED since 2026-12-06 (frx:844f741ac86e): the gate may
        #: call billing impossible only when it is told every route and each is
        #: in-process. These tests always meant the in-process case; the
        #: subprocess and unnamed cases are driven by
        #: test_the_spend_gate_sees_every_route_2026-12-06.py.
        sr.gate(spend="test", override_env="RUNNER_SUITE_UNCHECKED",
                paid_seats=paid, out=out, err=err, paid_apis=("openrouter",))
        return 0, out.getvalue() + err.getvalue()
    except SystemExit as e:
        return (e.code or 0), out.getvalue() + err.getvalue()


@pytest.fixture()
def tripwire():
    """The REAL canonical installer, not a stand-in."""
    sys.path.insert(0, str(REPO / "bench" / "tools"))
    sys.path.insert(0, str(REPO / "bench"))
    import run_simulated_experiment as RSE          # noqa: PLC0415
    original = RSE.install_paid_tripwire()
    try:
        yield
    finally:
        socket.getaddrinfo = original


class TestTheMoneyTests:
    """Without the tripwire, a paid dispatch on a bad record MUST be refused."""

    @pytest.mark.parametrize("paid", [1, 2, 4, 5])
    def test_a_red_record_refuses_every_paid_count(self, sr, monkeypatch, paid):
        assert not getattr(socket.getaddrinfo, "_cdsfl_paid_tripwire", False)
        _set(sr, RED)
        rc, txt = _call(sr, paid, monkeypatch)
        assert rc == 2, f"paid={paid} was NOT refused on a red record: {txt}"

    def test_a_missing_record_refuses(self, sr, monkeypatch):
        _set(sr, None)
        assert _call(sr, 4, monkeypatch)[0] == 2

    def test_an_unreadable_record_refuses(self, sr, monkeypatch):
        sr.RECORD.write_text("{not json", encoding="utf-8")
        assert _call(sr, 4, monkeypatch)[0] == 2


class TestTheUnchangedBehaviour:
    def test_a_green_record_proceeds(self, sr, monkeypatch):
        _set(sr, GREEN)
        assert _call(sr, 4, monkeypatch)[0] == 0

    def test_zero_paid_seats_proceed_on_red(self, sr, monkeypatch):
        """The gate's own pre-existing rule, which must not have moved."""
        _set(sr, RED)
        rc, txt = _call(sr, 0, monkeypatch)
        assert rc == 0 and "0 paid seats" in txt, txt

    def test_the_override_env_still_works(self, sr, monkeypatch):
        _set(sr, RED)
        assert _call(sr, 4, monkeypatch, override=True)[0] == 0


class TestSpendPossibilityWithTheRealTripwire:
    def test_the_real_installer_sets_the_marker_the_gate_reads(self, sr, tripwire):
        ok, why = sr.paid_dispatch_is_impossible(("openrouter",))
        assert ok is True, "the canonical installer did not set the marker"
        assert "tripwire" in why

    def test_a_red_record_proceeds_when_nothing_can_bill(self, sr, monkeypatch,
                                                         tripwire):
        _set(sr, RED)
        rc, txt = _call(sr, 4, monkeypatch)
        assert rc == 0, f"a ZERO-SPEND run was refused on a red record: {txt}"
        assert "no spend to protect" in txt, txt
        assert "tripwire" in txt, "the reason must SAY it was the tripwire"

    def test_a_missing_record_proceeds_when_nothing_can_bill(self, sr, monkeypatch,
                                                             tripwire):
        _set(sr, None)
        assert _call(sr, 4, monkeypatch)[0] == 0


class TestTheRefusalComesStraightBack:
    def test_removing_the_tripwire_restores_the_refusal(self, sr, monkeypatch):
        """★ THE DECISIVE NEGATIVE. If this passes only because the marker is
        sticky, the gate would be permanently open after one simulated run."""
        sys.path.insert(0, str(REPO / "bench" / "tools"))
        sys.path.insert(0, str(REPO / "bench"))
        import run_simulated_experiment as RSE      # noqa: PLC0415
        original = RSE.install_paid_tripwire()
        _set(sr, RED)
        assert _call(sr, 4, monkeypatch)[0] == 0, "the tripwire route is broken"
        socket.getaddrinfo = original
        assert not getattr(socket.getaddrinfo, "_cdsfl_paid_tripwire", False)
        assert sr.paid_dispatch_is_impossible()[0] is False
        rc, txt = _call(sr, 4, monkeypatch)
        assert rc == 2, (
            f"THE GATE STAYED OPEN after the tripwire was removed. That is a "
            f"billing hole: {txt}")
