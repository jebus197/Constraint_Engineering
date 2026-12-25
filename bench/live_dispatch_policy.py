"""Single source of truth for "may this process dispatch to a live model?".

Why this module exists (2026-07-31)
-----------------------------------
Measurement on 2026-07-31 established that `python3 -m pytest bench/tests/`
was making live outbound model calls on any machine where the `claude` CLI is
installed and authenticated. 17 tests reached
`bench/immune_agents.py::_active_llm_classify`, which shells out to
`claude -p ... --model <haiku>` with a 15 s timeout under a global lock:
93 dispatches per full suite run, up to ~1,395 s of serialised model time,
paid for out of the founder's Max subscription, with test outcomes depending
on what the model happened to say that day.

The dispatch sites were *already* written to fail open: every one of them is
guarded by `if not _get_claude_cli(): return <fallback>`. On a machine with no
CLI the suite has always been silently offline. This module makes that same,
already-exercised offline branch the DEFAULT under pytest, so the suite behaves
identically everywhere instead of differing by whether a binary happens to be
on PATH.

Contract
--------
`live_dispatch_allowed()` is False when running under pytest, True otherwise.
Setting ``CDSFL_ALLOW_LIVE_DISPATCH=1`` restores live dispatch under pytest —
the live path is disabled by default, never made unreachable:

    CDSFL_ALLOW_LIVE_DISPATCH=1 python3 -m pytest bench/tests/test_exp29_integration.py

The same environment variable also disables the network guard installed by
``bench/tests/conftest.py``, so one switch turns the whole suite live.

Scope boundary
--------------
This is a *policy* gate, not a *containment* mechanism. It closes the one
measured dispatch chain at its source. Containment for every other outbound
path — the scholarly APIs reached by the ouroboros cell, the huggingface hub,
and any dispatch site added in future — is the conftest guard's job. Do not
add per-module copies of this check; import this function.
"""

from __future__ import annotations

import logging
import os
import sys

__all__ = ["live_dispatch_allowed", "under_pytest", "OPT_IN_ENV",
           "install_paid_tripwire", "paid_tripwire_installed"]

#: THE canonical set of metered endpoints. ONE copy, imported by everything
#: that needs it.
#:
#: CC2, third-pass review 2026-08-30: the test netguard and the simulated-run
#: tripwire each held their own hand-maintained copy, they had ALREADY diverged
#: (8 hosts vs 5), and BOTH omitted api.groq.com and models.inference.ai.azure.com
#: -- which bench/run_benchmark.py:650 and :686 actually dispatch to. Two copies
#: of a money-critical constant is one copy too many.
#:
#: NOT claimed to be exhaustive. Fable proved on the same day that a provider
#: deny-list cannot be completed; this is defence in depth, and the primary
#: control is that billable credentials are held aside for the duration of a
#: free-network test.
PAID_HOSTS = frozenset({
    "openrouter.ai", "api.openai.com", "api.anthropic.com",
    "api.deepseek.com", "generativelanguage.googleapis.com",
    "api.groq.com", "api.mistral.ai", "api.cohere.ai",
    "models.inference.ai.azure.com", "api.x.ai", "api.together.xyz",
    "api.fireworks.ai", "api.perplexity.ai", "api.moonshot.ai",
})

OPT_IN_ENV = "CDSFL_ALLOW_LIVE_DISPATCH"

_logger = logging.getLogger(__name__)
_warned = False


def under_pytest() -> bool:
    """True when this process is a pytest run.

    Three independent signals, because each covers a gap in the others:
      * ``PYTEST_CURRENT_TEST`` — set by pytest per test, but NOT during
        collection or module import, which is when several dispatch sites
        would first be reached.
      * ``pytest`` in ``sys.modules`` — covers collection and import time,
        and is set before any conftest runs.
      * ``CDSFL_UNDER_PYTEST`` — explicit override, set by the conftest, so a
        subprocess spawned by a test inherits the policy rather than deciding
        it is a production run.
    """
    return (
        "PYTEST_CURRENT_TEST" in os.environ
        or "pytest" in sys.modules
        or os.environ.get("CDSFL_UNDER_PYTEST") == "1"
    )


def live_dispatch_allowed() -> bool:
    """False under pytest unless ``CDSFL_ALLOW_LIVE_DISPATCH=1`` is set."""
    global _warned
    if os.environ.get(OPT_IN_ENV) == "1":
        return True
    if not under_pytest():
        return True
    if not _warned:
        _warned = True
        # Logged, never silent: if a real experiment ever imports pytest and
        # is throttled by this gate, the reason is in the log rather than
        # showing up as an unexplained absence of model calls.
        _logger.info(
            "live model dispatch disabled: running under pytest. "
            "Set %s=1 to re-enable.", OPT_IN_ENV,
        )
    return False


def paid_tripwire_installed() -> bool:
    """Does THIS process currently refuse paid hosts?"""
    import socket
    return bool(getattr(socket.getaddrinfo, "_cdsfl_paid_tripwire", False))


def install_paid_tripwire():
    """Refuse every host in `PAID_HOSTS` when its name is looked up, in THIS process.

    Returns what the caller must put back. A 2nd install returns the block itself
    rather than the original resolver, so a nested frame that "restores" it leaves
    the block standing (2026-11-22).

    ★ IN THIS PROCESS ONLY, AND THAT WAS A BILLING HOLE UNTIL 2026-12-23. Every
    model call is made in a CHILD process (`runner_core.dispatch_to_model`), and on
    macOS a child starts fresh: it does not inherit a patched function. Measured:
    block present in the parent, ABSENT in the child under this machine's default
    start method. So a run that announced itself as simulated would have called the
    paid vendors with the keys `source_env()` loads. The child now asks its parent,
    through `paid_tripwire_installed`, and installs the same block before it calls
    anything. It lives here, beside `PAID_HOSTS`, because the child must be able to
    install it without importing a launcher.
    """
    import socket
    if paid_tripwire_installed():
        return socket.getaddrinfo
    original = socket.getaddrinfo

    def _no_paid(host, port, *a, **kw):
        h = str(host).lower().rstrip(".")
        if any(h == d or h.endswith("." + d) for d in PAID_HOSTS):
            raise RuntimeError(
                f"SIMULATED RUN ATTEMPTED A PAID DISPATCH to {h}. The seam has "
                f"a hole. Refusing rather than billing.")
        return original(host, port, *a, **kw)

    _no_paid._cdsfl_paid_tripwire = True
    _no_paid._cdsfl_original = original
    socket.getaddrinfo = _no_paid
    return original
