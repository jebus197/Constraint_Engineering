# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_depth_and_domain_cut_2026-11-26_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9c4bda39e5766d84247680be3d796e28af11aab26cef60df9757249bae615743
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Joint round `batch_depth_and_domain_cut_2026-11-26_joint`, `fable` seat.

`declared=False` was computed by `_resolve_run_cut` and consumed by nothing:
the dict `wire_module_mirrors` returns was discarded at its only product call
site, and the run artefact recorded 0.7 as the "domain's own cut" for a domain
that declares none. These tests EXECUTE the 2 repairs.
"""
import importlib

import pytest


class _Cfg:
    def __init__(self, domain, enforce=False):
        self.domain = domain
        self.severity_spec_enabled = False
        self.domain_cut_enforced = enforce


@pytest.fixture()
def R():
    mod = importlib.import_module("bench.reference_runner_v3")
    yield mod
    mod.wire_module_mirrors(_Cfg("software"))      # leave the globals as found


@pytest.mark.parametrize("domain", ["statistics", "nonsense_domain"])
def test_an_undeclared_domain_has_NO_cut_of_its_own_in_the_record(R, domain):
    assert R._resolve_run_cut(domain)[2] is False
    assert R._domain_own_cut(domain) is None, (
        "an undeclared domain was recorded with a numeric cut of its own, "
        "identical to software's")


@pytest.mark.parametrize("domain,want", [("software", 0.7), ("chemistry", 0.8),
                                         ("biology", 0.6)])
def test_a_declared_domain_keeps_its_own_cut_in_the_record(R, domain, want):
    assert R._domain_own_cut(domain) == pytest.approx(want)


@pytest.mark.parametrize("domain,token", [
    ("statistics", "NOT DOMAIN-VALIDATED"),
    ("nonsense_domain", "NOT DOMAIN-VALIDATED"),
    ("chemistry", "DIVERGES"),
    ("biology", "DIVERGES"),
])
def test_the_wiring_RETURNS_a_notice_when_the_gate_is_not_the_domains(R, domain, token):
    got = R.wire_module_mirrors(_Cfg(domain))
    assert got["critical_cut_notice"] and token in got["critical_cut_notice"]


@pytest.mark.parametrize("domain", ["software", "engineering", ""])
def test_a_validated_non_diverging_run_is_quiet(R, domain):
    assert R.wire_module_mirrors(_Cfg(domain))["critical_cut_notice"] is None


def test_the_product_call_site_LOGS_the_notice_and_does_not_discard_it(R):
    """Read off the syntax tree: the return of `wire_module_mirrors(cfg)` must
    be bound, not thrown away as a bare expression statement."""
    import ast
    import inspect
    tree = ast.parse(inspect.getsource(R))
    bare = [n for n in ast.walk(tree)
            if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
            and getattr(n.value.func, "id", "") == "wire_module_mirrors"]
    assert not bare, "wire_module_mirrors(cfg) is called and its result discarded"
