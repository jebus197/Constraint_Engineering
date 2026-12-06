# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_the_seven_fixes_2026-12-05_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 764819023d665aa9b07fc6a0fda9d51c289be1adda19520686a17773cfae1aa5
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The spend gate calls a paid dispatch impossible only when it is.

Tickets frx:844f741ac86e (the tripwire's refusal moves the call onto the
codex_exec subprocess), frx:7eeae8effc55 (the gate read 6 proxy names where the
client reads getproxies(); the probe tested 1 host of 13), and the same falsy
class as frx:9bd1603ededd in the gate's own override variable.

HYPOTHESIS: with a RED record, gate() proceeds on the tripwire's account only
when every named route is in-process, no proxy the client would honour is set,
and every paid host is refused; and dispatch() never launches codex_exec while
the tripwire is installed.
FALSIFIED BY: rc 0 on a red record in any of the cases below, or call_codex
being reached under the tripwire.
"""
import functools
import importlib.util
import io
import json
import pathlib
import socket
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
RED = {"exit_code": 1, "failed": 41, "passed": 19367, "commit": "deadbeef",
       "when": "2026-12-01T06:00:00+00:00", "command": "pytest"}


@pytest.fixture()
def sr(tmp_path, monkeypatch):
    sys.path.insert(0, str(REPO / "scripts"))
    spec = importlib.util.spec_from_file_location(
        "_sr_routes", REPO / "scripts" / "suite_record.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.RECORD = tmp_path / "rec.json"
    m.RECORD.write_text(json.dumps(RED), encoding="utf-8")
    for k in list(__import__("os").environ):
        if k.lower().endswith("_proxy"):
            monkeypatch.delenv(k)
    monkeypatch.delenv("RUNNER_SUITE_UNCHECKED", raising=False)
    return m


@pytest.fixture()
def tripwire():
    sys.path.insert(0, str(REPO / "bench" / "tools"))
    sys.path.insert(0, str(REPO / "bench"))
    import run_simulated_experiment as RSE          # noqa: PLC0415
    original = RSE.install_paid_tripwire()
    try:
        yield
    finally:
        socket.getaddrinfo = original


def _gate(sr, **kw):
    out, err = io.StringIO(), io.StringIO()
    try:
        sr.gate(spend="test", override_env="RUNNER_SUITE_UNCHECKED",
                paid_seats=4, out=out, err=err, **kw)
        return 0, err.getvalue()
    except SystemExit as e:
        return e.code, err.getvalue()


def test_control_in_process_routes_under_the_tripwire_proceed(sr, tripwire):
    rc, txt = _gate(sr, paid_apis={"openrouter", "deepseek", "google"})
    assert rc == 0 and "no spend to protect" in txt, txt


def test_a_codex_exec_secondary_route_is_refused(sr, tripwire):
    rc, txt = _gate(sr, paid_apis={"openrouter", "codex_exec"})
    assert rc == 2, f"gate proceeded with a subprocess route in play: {txt}"


def test_unnamed_routes_are_refused(sr, tripwire):
    assert _gate(sr)[0] == 2


@pytest.mark.parametrize("name", ["Https_Proxy", "hTTp_pRoXy", "FTP_PROXY",
                                  "HTTPS_PROXY", "all_proxy"])
def test_any_proxy_the_client_would_honour_is_refused(sr, tripwire, monkeypatch, name):
    monkeypatch.setenv(name, "http://127.0.0.1:9")
    rc, txt = _gate(sr, paid_apis={"openrouter"})
    assert rc == 2, f"{name} is set and the gate said billing is impossible: {txt}"


def test_no_proxy_alone_is_not_a_proxy(sr, tripwire, monkeypatch):
    monkeypatch.setenv("NO_PROXY", "localhost")
    assert _gate(sr, paid_apis={"openrouter"})[0] == 0


def test_a_resolver_refusing_only_openai_is_not_a_tripwire(sr, monkeypatch):
    """Refuses api.openai.com, answers for the other 12 paid hosts."""
    def partial(host, port, *a, **kw):
        if str(host).endswith("api.openai.com"):
            raise RuntimeError("SIMULATED RUN ATTEMPTED A PAID DISPATCH")
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", port))]
    partial._cdsfl_paid_tripwire = True
    monkeypatch.setattr(socket, "getaddrinfo", partial)
    ok, why = sr.paid_dispatch_is_impossible({"openrouter"})
    assert ok is False, why
    assert _gate(sr, paid_apis={"openrouter"})[0] == 2


@pytest.mark.parametrize("value", ["0", "false", "no", "off", " 0 ", "None"])
def test_a_falsy_override_does_not_authorise_spend(sr, monkeypatch, value):
    monkeypatch.setenv("RUNNER_SUITE_UNCHECKED", value)
    rc, txt = _gate(sr, paid_apis={"openrouter"})
    assert rc == 2, f"RUNNER_SUITE_UNCHECKED={value!r} authorised a paid dispatch: {txt}"


def test_a_truthy_override_still_works(sr, monkeypatch):
    monkeypatch.setenv("RUNNER_SUITE_UNCHECKED", "1")
    assert _gate(sr, paid_apis={"openrouter"})[0] == 0


def test_dispatch_refuses_the_codex_exec_route_under_the_tripwire(tripwire, monkeypatch):
    sys.path.insert(0, str(REPO / "bench"))
    import experiment_11_orchestrator as orch       # noqa: PLC0415
    launched = []
    monkeypatch.setattr(orch, "call_codex", lambda **kw: launched.append(kw) or "x")
    cfg = orch.ModelConfig(label="Codex", model_id="openai/gpt-5.3-codex",
                           api="openrouter", role="participant", system_prompt_path=None,
                           secondary_api="codex_exec", secondary_model_id="gpt-5.5")
    with pytest.raises(RuntimeError, match="PAID DISPATCH"):
        orch.dispatch(cfg, "hello", "", use_secondary=True)
    assert launched == [], "codex exec was launched under the tripwire"


def test_dispatch_still_reaches_codex_exec_without_the_tripwire(monkeypatch):
    assert not getattr(socket.getaddrinfo, "_cdsfl_paid_tripwire", False)
    sys.path.insert(0, str(REPO / "bench"))
    import experiment_11_orchestrator as orch       # noqa: PLC0415
    launched = []
    monkeypatch.setattr(orch, "call_codex", lambda **kw: launched.append(kw) or "x")
    cfg = orch.ModelConfig(label="Codex", model_id="openai/gpt-5.3-codex",
                           api="openrouter", role="participant", system_prompt_path=None,
                           secondary_api="codex_exec", secondary_model_id="gpt-5.5")
    assert orch.dispatch(cfg, "hello", "", use_secondary=True) == "x"
    assert len(launched) == 1


def test_the_runner_names_secondary_routes_to_the_gate():
    """The 2 runner call sites pass the routes, and the helper counts secondaries."""
    src = (REPO / "bench" / "reference_runner_v3.py").read_text(encoding="utf-8")
    assert src.count("paid_apis=_paid_route_apis(cfg, exp_config)") == 2
    ns = {}
    start = src.index("def _paid_route_apis(")
    end = src.index("    return _apis\n", start) + len("    return _apis\n")
    exec(src[start:end], ns)                                        # noqa: S102
    class M:                                                        # noqa: E701
        def __init__(s, label, api, sec): s.label, s.api, s.secondary_api = label, api, sec
    cfg = type("C", (), {"models": ["A", "B"]})()
    exp = type("E", (), {"models": [M("A", "openrouter", "codex_exec"),
                                    M("B", "claude_cli", "openrouter"),
                                    M("Z", "google", None)]})()
    assert ns["_paid_route_apis"](cfg, exp) == {"openrouter", "codex_exec"}
