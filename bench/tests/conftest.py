"""Suite-wide offline guarantee for bench/tests (installed 2026-07-31).

THE DEFECT THIS CLOSES
----------------------
Measured 2026-07-31: `python3 -m pytest bench/tests/` made real outbound calls
from 62 distinct tests, to 5 distinct external targets, and NONE of those tests
carried `pytest.mark.network`. The marker deselected 3 tests out of ~2,060, so
`-m "not network"` had never been an offline run. Three families:

  * claude CLI (Haiku classifier) — 17 tests, 93 dispatches, serialised behind
    a lock at 15 s each: up to ~1,395 s of Max-subscription model time per
    suite run, and outcomes that varied with the model's reply.
  * huggingface.co — 35 tests, via
    `bench/dm/_similarity.py::_get_embedding_model` loading all-MiniLM-L6-v2.
  * export.arxiv.org / api.openalex.org / api.semanticscholar.org — 10 tests,
    via the ouroboros cell's literature search.

Every one of the 62 passes with those calls denied. Not one asserted on live
model behaviour; they all reached the wire incidentally on the way to
assertions about local state.

THE THREE MECHANISMS HERE, AND WHY EACH IS NEEDED
-------------------------------------------------
1. HF_HUB_OFFLINE / TRANSFORMERS_OFFLINE, set at import time below.
   all-MiniLM-L6-v2 is already in the local huggingface cache; the network
   call was only the hub's revision check. Pinning offline keeps the embedding
   backend FULLY FUNCTIONAL from cache with zero network — so the 35
   huggingface offenders lose no coverage at all, rather than being pushed
   onto the lexical-Jaccard fallback. Verified: the model loads and encodes
   with every socket denied. On a machine with no cache the existing
   `except Exception -> lexical fallback` still applies, exactly as today.

2. CDSFL_UNDER_PYTEST=1, so `bench/live_dispatch_policy.live_dispatch_allowed()`
   is False. That closes the claude-CLI chain at its source, in one function,
   via a fail-open branch the code already had.

3. The socket / subprocess guard. This is the containment layer and the
   regression guard. It is what covers the scholarly-API family — whose source
   file `bench/ouroboros_cell.py` was under concurrent edit and could not be
   touched — and it is what will catch the NEXT dispatch site somebody adds,
   which mechanisms 1 and 2 cannot.

DENIAL IS SOFT BY DESIGN
------------------------
Sockets are denied with `ConnectionError`, DNS with `socket.gaierror`,
subprocess launch with `FileNotFoundError` — all ordinary, catchable `OSError`
subclasses. That is deliberate: it simulates a machine with no network and no
model CLI, so the application's own offline fallbacks engage and the suite
stays green (measured: 2055 passed / 2058 selected in 276 s). A guard that
raised something uncatchable would instead convert a well-handled absence into
a hard failure and tell us nothing new.

STRICT MODE — the regression guard
----------------------------------
    python3 -m pytest bench/tests/ --netguard-strict
    CDSFL_NETGUARD_STRICT=1 python3 -m pytest bench/tests/

additionally FAILS any test that *attempted* an outbound call, even if the
attempt was swallowed. That swallowing is real: 11 of the 62 offenders never
raised anything visible, because `bench/immune_agents.py` catches
`(sp.TimeoutExpired, OSError, Exception)`. They were caught only by recording.

Strict mode is opt-in rather than the default for one honest reason: the
ouroboros tests still attempt scholarly-API calls, and their source file was
off-limits in the window this guard was written. They are listed by name in
`KNOWN_OUTBOUND` below so strict mode is green TODAY and goes red on any NEW
offender. When the ouroboros literature search grows a seam for injecting a
fake client, delete its entries here and the exemption goes with it.

RUNNING THE LIVE PATH ON PURPOSE
--------------------------------
    CDSFL_ALLOW_LIVE_DISPATCH=1 python3 -m pytest bench/tests/test_exp29_integration.py

One switch: it disables this guard AND re-enables `_get_claude_cli()`. The
live path is disabled by default; it is never unreachable.
"""

from __future__ import annotations

import ipaddress
import json
import os
import pathlib
import time
import sys
import socket
import subprocess
import sys
from typing import Any, Dict, List, Optional

import pytest

# ---------------------------------------------------------------------------
# Environment pinning — MUST happen at conftest import, before any test module
# imports huggingface_hub / sentence_transformers. Those libraries read these
# variables once, into module constants, at *their* import time.
# ---------------------------------------------------------------------------

OPT_IN_ENV = "CDSFL_ALLOW_LIVE_DISPATCH"
_LIVE = os.environ.get(OPT_IN_ENV) == "1"

#: ★ GIT'S OWN VARIABLES STAY OUT OF THE TESTS, 2026-12-23. Inside a commit git tells
#: the hook `GIT_INDEX_FILE=.git/index`, and every git command that a test starts is
#: told the same. In a linked work tree `.git` is a file, so that path leads nowhere and
#: git ends with 128: a test that passes by itself refused the commit. A test finds its
#: repository by the folder it stands in, inside a commit as outside it.
for _name in ("GIT_INDEX_FILE", "GIT_PREFIX", "GIT_DIR", "GIT_WORK_TREE"):
    os.environ.pop(_name, None)

if not _LIVE:
    os.environ["CDSFL_UNDER_PYTEST"] = "1"
    # Load models from the local cache; skip the hub revision check.
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    os.environ.setdefault("HF_DATASETS_OFFLINE", "1")
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

_STRICT = (
    os.environ.get("CDSFL_NETGUARD_STRICT") == "1"
    or "--netguard-strict" in sys.argv
)

# Tests that still reach the wire, with the reason. Exempt in strict mode only.
# Every entry is a nodeid substring. Shrink this list; never grow it without
# writing down why here.
KNOWN_OUTBOUND: Dict[str, str] = {
    "test_ouroboros_query_quality.py":
        "OuroborosCell literature search hits arxiv/openalex/semanticscholar. "
        "bench/ouroboros_cell.py was under concurrent edit on 2026-07-31 and "
        "could not be given a fake-client seam. Calls are still DENIED here — "
        "these tests pass offline — they are merely exempt from the strict "
        "auto-fail.",
    "test_immune_agents.py::TestOuroborosCell":
        "same OuroborosCell literature search, exercised from the immune "
        "agent test module.",
    "test_ouroboros_loop_close.py::TestRunShadowCellsGating::"
    "test_reader_backend_defaults_to_haiku":
        "the ouroboros reader backend defaults to 'haiku' and spawns the "
        "claude CLI from a path that does NOT route through "
        "immune_agents._get_claude_cli, so the source-level gate cannot reach "
        "it. Same off-limits file. The spawn is denied here; the assertion "
        "(that the default is still 'haiku') does not depend on it.",
}


class _NetguardState:
    def __init__(self) -> None:
        self.current_nodeid: Optional[str] = None
        self.per_test: Dict[str, List[Dict[str, Any]]] = {}
        self.total = 0


_state = _NetguardState()

# argv[0] basenames that mean "this shells out to a model or the network".
# Everything else is recorded-but-permitted: the B-Cell verifiers legitimately
# spawn local python for sympy/z3/statsmodels, and blocking those would break
# real offline coverage.
_NETWORK_BINARIES = {
    "claude", "codex", "gemini", "chatgpt", "llm", "ollama",
    "curl", "wget", "http", "httpie", "nc", "ncat", "telnet", "ssh", "scp",
    "gh", "pip", "pip3", "npm", "npx", "brew",
    # THE LICENSED WOLFRAM KERNEL (Question 11, 2026-09-17). Not a network
    # call, but the suite is automated use, which Wolfram's terms bar, and the
    # Engine here is single-kernel, so a test starting it would contend with the
    # operator's own session. A fake binary of this name was reached before.
    "wolframscript", "WolframKernel", "wolfram",
}

_LOOPBACK_HOSTS = {
    "localhost", "127.0.0.1", "::1", "0.0.0.0", "",
    "localhost.localdomain", "ip6-localhost",
}


def _is_loopback(host: Any) -> bool:
    if host is None or host in _LOOPBACK_HOSTS:
        return True
    h = str(host)
    return h.startswith("127.") or h == "::1" or h.startswith("unix:")


def _record(kind: str, target: str, detail: str) -> None:
    _state.total += 1
    nodeid = _state.current_nodeid or "<outside-test>"
    _state.per_test.setdefault(nodeid, []).append(
        {"kind": kind, "target": target, "detail": detail[:400]}
    )


def _deny(kind: str, target: str, detail: str) -> None:
    """Record the attempt, then deny it with a realistic, catchable error."""
    _record(kind, target, detail)
    msg = (
        f"CDSFL netguard denied {kind} -> {target}. The test suite is offline "
        f"by default; set {OPT_IN_ENV}=1 to allow live calls."
    )
    if kind == "subprocess":
        raise FileNotFoundError(2, msg, target)
    if kind == "dns":
        raise socket.gaierror(socket.EAI_NONAME, msg)
    raise ConnectionError(msg)


# ---------------------------------------------------------------------------
# Patched entry points. socket.socket.connect is the single choke point for
# requests / httpx / urllib / http.client / urllib3 / the anthropic SDK /
# google-genai / openai and anything else that speaks TCP from Python.
# ---------------------------------------------------------------------------

_orig = {
    "getaddrinfo": socket.getaddrinfo,
    "gethostbyname": socket.gethostbyname,
    "create_connection": socket.create_connection,
    "connect": socket.socket.connect,
    "connect_ex": socket.socket.connect_ex,
    "popen_init": subprocess.Popen.__init__,
}


#: Endpoints that COST MONEY. This is the guard's real subject and it is
#: untouched by anything below.
#:
#: Founder ruling 2026-08-30: "the internet here is always enabled... ouroboros
#: outreach clearly only needs to cost money during a real experimental run.
#: Testing it here, or before an experimental run, clearly needs to cost nothing
#: more than my Max subscription."
#:
#: So the free window is a PAID DENY-LIST, not a free ALLOW-LIST. An allow-list
#: was tried first and was the wrong shape: literature retrieval follows a DOI
#: to whichever publisher happens to host the paper (measured: www.mdpi.com),
#: so the set of hosts it legitimately needs cannot be enumerated in advance.
#: Enumerating it would have produced a guard that passes by denying the very
#: fetch the test exists to exercise -- which is how these 3 tests spent 49 days
#: "passing" without ever running.
# `bench/` on the path FIRST, or the import below silently falls back to a
# truncated copy — which it did on the first attempt, so the running netguard
# held 5 hosts while the canonical list held 13. A fallback that degrades a
# money-critical constant without a word is the defect this import was meant to
# remove.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from live_dispatch_policy import PAID_HOSTS as _PAID_HOSTS  # noqa: E402
#: Metered model CLIs. `claude` is DELIBERATELY absent: it runs on the Max
#: subscription, which the ruling above names as the permitted cost floor.
_PAID_BINARIES = frozenset({"codex", "gemini", "chatgpt", "llm"})
#: The ONLY network-capable binaries a free_network test may launch. An
#: allow-list, because the deny-list let `curl` through to a paid endpoint.
_FREE_WINDOW_BINARIES = frozenset({"claude"})

#: Open ONLY while a `free_network`-marked test is executing.
_free_window = False
#: IPs resolved during the window, so a follow-up connect() -- which sees an IP,
#: not a name -- is matched to the name that was checked.
_free_ips: set = set()


def _normalise_host(host) -> str:
    h = str(host).lower().rstrip(".").strip("'\"")
    if h.startswith("b'") or h.startswith('b"'):     # bytes hostname repr
        h = h[2:].rstrip("'\"")
    return h


def _looks_like_ip(h: str) -> bool:
    try:
        ipaddress.ip_address(h)
        return True
    except ValueError:
        return False


def _free_allowed(host) -> bool:
    """Permission inside a free_network window.

    REBUILT 2026-08-30 AFTER FABLE BROKE THE FIRST VERSION IN ONE PASS. Its
    three falsifiers all succeeded against a plain paid-host deny-list:

      1. `curl https://openrouter.ai/...` returned HTTP 200 inside the window,
         because curl was not on the metered-BINARY list.
      2. `dig` resolved openrouter.ai out-of-process and a raw-IP
         `create_connection(("104.18.2.115", 443))` connected, because the
         deny-list holds NAMES and an IP matches none of them.
      3. api.x.ai, api.together.xyz, api.fireworks.ai, api.perplexity.ai and
         AWS Bedrock were all allowed — a deny-list of paid providers cannot be
         exhaustive, because the set grows without notice.

    So the control is no longer "which hosts are paid". It is bounded by
    CAPABILITY instead:

      * a NAME is permitted unless it is a known paid host, and resolving it
        records its addresses;
      * an IP is permitted ONLY if THIS guard resolved it during THIS window.
        A raw-IP connect to an address obtained out-of-process is refused, which
        closes (2) without needing to know every provider's address range;
      * network BINARIES are an allow-list of one (`claude`, the Max-plan CLI),
        which closes (1).

    The paid-host list is retained as defence in depth and is NOT claimed to be
    exhaustive — Fable proved it cannot be.
    """
    if not _free_window:
        return False
    h = _normalise_host(host)
    if _looks_like_ip(h):
        # Only an address this guard resolved for an allowed NAME in this window.
        return h in _free_ips
    return not any(h == d or h.endswith("." + d) for d in _PAID_HOSTS)


#: Env vars that can AUTHORISE A CHARGE. Held aside for the duration of a
#: free_network test and restored afterwards.
_CREDENTIAL_SUFFIXES = ("_API_KEY", "_TOKEN", "_SECRET", "_ACCESS_KEY",
                        "_SECRET_KEY")
#: ★ CDSFL_CREDENTIAL_PASSPHRASE ADDED 2026-11-11, found by tracing what
#: depends on the new credential store rather than after something went wrong.
#: The suffix list above catches a name ending in _API_KEY, _TOKEN, _SECRET,
#: _ACCESS_KEY or _SECRET_KEY, and this one ends in _PASSPHRASE, so it matched
#: NOTHING. On its own a passphrase bills nobody -- but it UNLOCKS
#: `bench/credential_store.py`, whose whole purpose is to hold vendor API keys,
#: so leaving it in the environment during a free-network window reinstates
#: exactly the route this hold-list exists to close, one indirection further
#: out. The same argument applies to a confined panel seat: the store file is
#: encrypted and useless to a seat that reads it by absolute path, which is why
#: encryption at rest beats the plain `.env` it replaces, but a passphrase
#: sitting in the environment would hand over the key as well as the lock.
_CREDENTIAL_NAMES = ("CDSFL_KEY_DIR", "AWS_ACCESS_KEY_ID",
                     "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN",
                     "CDSFL_CREDENTIAL_PASSPHRASE")
_held_credentials: dict = {}


def _hold_credentials() -> None:
    """Remove billable credentials from the environment for the window.

    WHY THIS AND NOT A LONGER DENY-LIST (Fable, 2026-08-30). Its third falsifier
    showed api.x.ai, api.together.xyz, api.fireworks.ai, api.perplexity.ai and
    AWS Bedrock all permitted, and that list cannot be completed: new providers
    appear without notice, so a host deny-list is a losing race.

    Spending money requires a CREDENTIAL, not a hostname. With the credentials
    held aside, reaching a metered endpoint yields 401 and bills nothing,
    whichever host it is and whether the call is in-process or a subprocess.
    The Max-plan `claude` CLI is unaffected: it authenticates from its own
    stored session, not from these variables.
    """
    for k in list(os.environ):
        if k.endswith(_CREDENTIAL_SUFFIXES) or k in _CREDENTIAL_NAMES:
            _held_credentials[k] = os.environ.pop(k)


def _restore_credentials() -> None:
    while _held_credentials:
        k, v = _held_credentials.popitem()
        os.environ[k] = v


def set_free_window(on: bool) -> None:
    global _free_window
    _free_window = bool(on)
    if on:
        _hold_credentials()
    else:
        _free_ips.clear()
        _restore_credentials()


def _guard_getaddrinfo(host, port, *a, **kw):
    if _free_allowed(host):
        res = _orig["getaddrinfo"](host, port, *a, **kw)
        for entry in res:                       # remember the resolved IPs
            try:
                _free_ips.add(str(entry[4][0]).lower())
            except Exception:                   # noqa: BLE001
                pass
        return res
    if _is_loopback(host):
        return _orig["getaddrinfo"](host, port, *a, **kw)
    _deny("dns", str(host), f"getaddrinfo({host!r}, {port!r})")


def _guard_gethostbyname(host):
    if _free_allowed(host):
        ip = _orig["gethostbyname"](host)
        _free_ips.add(str(ip).lower())
        return ip
    if _is_loopback(host):
        return _orig["gethostbyname"](host)
    _deny("dns", str(host), f"gethostbyname({host!r})")


def _guard_create_connection(address, *a, **kw):
    host = address[0] if isinstance(address, (tuple, list)) else address
    if _free_allowed(host):
        return _orig["create_connection"](address, *a, **kw)
    if _is_loopback(host):
        return _orig["create_connection"](address, *a, **kw)
    _deny("tcp", str(host), f"create_connection({address!r})")


def _guard_connect(self, address):
    if self.family in (socket.AF_INET, socket.AF_INET6):
        host = address[0] if isinstance(address, (tuple, list)) else address
        if not _is_loopback(host) and not _free_allowed(host):
            _deny("tcp", str(host), f"socket.connect({address!r})")
    return _orig["connect"](self, address)


def _guard_connect_ex(self, address):
    if self.family in (socket.AF_INET, socket.AF_INET6):
        host = address[0] if isinstance(address, (tuple, list)) else address
        if not _is_loopback(host) and not _free_allowed(host):
            _deny("tcp", str(host), f"socket.connect_ex({address!r})")
    return _orig["connect_ex"](self, address)


def _guard_popen_init(self, args, *a, **kw):
    argv = [str(x) for x in args] if isinstance(args, (list, tuple)) else [str(args)]
    exe = os.path.basename(argv[0]) if argv else "<empty>"
    joined = " ".join(argv)
    if _free_window and exe in _FREE_WINDOW_BINARIES:
        # ALLOW-LIST OF ONE, not a deny-list (Fable, 2026-08-30). The previous
        # rule permitted any binary not named as metered, so `curl` reached
        # openrouter.ai with HTTP 200 from inside a free_network test.
        return _orig["popen_init"](self, args, *a, **kw)
    if exe in _NETWORK_BINARIES or "http://" in joined or "https://" in joined:
        _deny("subprocess", exe, joined)
    return _orig["popen_init"](self, args, *a, **kw)


def install_netguard() -> None:
    socket.getaddrinfo = _guard_getaddrinfo
    socket.gethostbyname = _guard_gethostbyname
    socket.create_connection = _guard_create_connection
    socket.socket.connect = _guard_connect
    socket.socket.connect_ex = _guard_connect_ex
    subprocess.Popen.__init__ = _guard_popen_init


def uninstall_netguard() -> None:
    socket.getaddrinfo = _orig["getaddrinfo"]
    socket.gethostbyname = _orig["gethostbyname"]
    socket.create_connection = _orig["create_connection"]
    socket.socket.connect = _orig["connect"]
    socket.socket.connect_ex = _orig["connect_ex"]
    subprocess.Popen.__init__ = _orig["popen_init"]


def netguard_attempts(nodeid: str) -> List[Dict[str, Any]]:
    """Attempts recorded against a nodeid. Used by the pinning tests."""
    return list(_state.per_test.get(nodeid, []))


def netguard_active() -> bool:
    return socket.socket.connect is _guard_connect


# ---------------------------------------------------------------------------
# pytest hooks
# ---------------------------------------------------------------------------

def pytest_addoption(parser):
    parser.addoption(
        "--netguard-strict", action="store_true", default=False,
        help="Fail any test that ATTEMPTS an outbound call, not just deny it.",
    )


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "allow_outbound: test is permitted to attempt outbound calls under "
        "--netguard-strict (it is still denied unless "
        "CDSFL_ALLOW_LIVE_DISPATCH=1).",
    )
    config.addinivalue_line(
        "markers",
        "free_network: reaches only FREE external services (arXiv, Semantic "
        "Scholar, OpenAlex, Unpaywall, doi.org). No API key, no metered call, "
        "no paid model. Runs by default; the guard opens a host allow-list for "
        "the duration of the test only.",
    )
    if not _LIVE:
        install_netguard()


_network_up_cache: dict = {}


def _network_is_up() -> bool:
    """One cheap reachability probe per session, cached.

    Uses the real resolver directly, not the guarded one, so the answer does not
    depend on whether a window happens to be open.
    """
    if "up" not in _network_up_cache:
        try:
            _orig["getaddrinfo"]("export.arxiv.org", 443)
            _network_up_cache["up"] = True
        except Exception:  # noqa: BLE001
            _network_up_cache["up"] = False
    return _network_up_cache["up"]


def pytest_collection_modifyitems(config, items):
    """Skip `network`-marked tests while the guard is denying the network.

    A test that HONESTLY declares `@pytest.mark.network` is asking for the
    wire, and the guard is refusing to give it — leaving it selected would
    turn a correctly-labelled test into a spurious red. This is not an
    exclusion in the sense the fix was told to avoid: those tests were already
    outside every documented offline run (`-m "not network"` deselected exactly
    them), and they are one environment variable from running:

        CDSFL_ALLOW_LIVE_DISPATCH=1 python3 -m pytest bench/tests/ -m network

    `allow_outbound` opts out — that marker means "this test's subject IS the
    guard", so it must still run and see the denial.
    """
    if _LIVE:
        return
    skip = pytest.mark.skip(
        reason=f"netguard: outbound calls denied by default; "
               f"set {OPT_IN_ENV}=1 to run network tests"
    )
    for item in items:
        # `free_network` is NOT gated: it reaches only _FREE_HOSTS, which cost
        # nothing. `network` still means "this may cost money" and stays gated.
        if item.get_closest_marker("free_network"):
            continue
        if item.get_closest_marker("network") and not item.get_closest_marker(
            "allow_outbound"
        ):
            item.add_marker(skip)


def pytest_unconfigure(config):
    if not _LIVE:
        uninstall_netguard()


# ─────────────────────────────────────────────────────────────────────────────
# THE TREE WATCHER — which test file was running when the tree changed.
#
# ★ ENTRY B192. On 2026-11-13, 2 documents were rewritten at 06:27 during a
# 04:10-to-07:30 suite run and THE WRITER WAS UNIDENTIFIABLE. 4 separate
# explanations were each tested and refuted. A clean-tree measurement is only
# clean if every writer is accounted for, so an unattributable write means the
# next clean run can be spoiled the same way with no warning.
#
# ★ IT ATTRIBUTES BY TIME-SLICE, NOT BY CATCHING THE WRITER IN THE ACT. By the
# time a changed path is noticed the writing process has usually exited, and
# `lsof` on an already-closed file returns nothing. What IS knowable is which
# test file was executing in the interval the change appeared in, and that is
# what gets recorded.
#
# ★ PER TEST FILE, NEVER PER TEST, and the figure is measured rather than
# guessed: `git status --porcelain -uall` costs a mean of 0.1275 s here, so 933
# test files is 118.9 s -- about 0.0737 of a 1612 s board -- while 1 snapshot
# per test across roughly 15,400 tests would be 32.7 minutes and is refused.
#
# ★ OPT-IN, because +7.4 per cent on EVERY board is not free and his machine is
# a fixed resource. `CDSFL_WATCH_TREE=1` turns it on for the run that needs it.
#
# ★ AND IT CAN NEVER FAIL THE SUITE. Every call is wrapped: a watcher that
# breaks a board is worse than no watcher, and this one exists to explain a
# board rather than to gate it.
#: Derived from this file's own location, never typed: a hardcoded root
#: is the hazard `work_not_narrate.py` carries, where a producer reading
#: it in a sandbox measures the HOME checkout instead of the tree under
#: review.
_REPO_FOR_WATCH = pathlib.Path(__file__).resolve().parent.parent.parent
_WATCH_TREE = os.environ.get("CDSFL_WATCH_TREE") == "1"
_watch_state = {"last_file": None, "dirty": None, "events": []}


def _tree_dirty_set():
    """The set of paths git reports as changed, or None when it cannot tell."""
    try:
        r = subprocess.run(["git", "status", "--porcelain", "-uall"],
                           cwd=str(_REPO_FOR_WATCH), capture_output=True,
                           text=True, timeout=30)
        if r.returncode != 0:
            return None
        return {ln[3:].strip() for ln in r.stdout.splitlines() if len(ln) > 3}
    except Exception:                                          # noqa: BLE001
        return None


def _watch_checkpoint(nodeid):
    """Record any path that appeared since the previous checkpoint."""
    if not _WATCH_TREE:
        return
    try:
        this_file = (nodeid or "").split("::", 1)[0]
        if this_file == _watch_state["last_file"]:
            return
        now = _tree_dirty_set()
        before = _watch_state["dirty"]
        if before is not None and now is not None:
            for path in sorted(now - before):
                _watch_state["events"].append({
                    "path": path,
                    "appeared_while_running": _watch_state["last_file"],
                    "noticed_entering": this_file,
                })
        _watch_state["dirty"] = now
        _watch_state["last_file"] = this_file
    except Exception:                                          # noqa: BLE001
        return


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_protocol(item, nextitem):
    _state.current_nodeid = item.nodeid
    _watch_checkpoint(item.nodeid)
    # The free-host window is open ONLY for the duration of a test that
    # declares `free_network`, and closes in every exit path below.
    _is_free = item.get_closest_marker("free_network") is not None
    set_free_window(_is_free)
    if _is_free and not _network_is_up():
        # SKIP, NOT FAIL, WHEN THE WIRE IS DOWN (CC2, third-pass review
        # 2026-08-30). Enabling these tests by default made the suite
        # NETWORK-DEPENDENT: 2 of the 3 hard-fail with no network, so on a
        # plane, in an egress-less CI, or during an arXiv outage
        # `pytest bench/tests` went red and would read as a code defect. That
        # destroyed this file's founding property -- "it simulates a machine
        # with no network... and the suite stays green".
        #
        # Running when the wire is up and skipping with a stated reason when it
        # is down satisfies both the founder's ruling and that property. It is
        # NOT the old blanket skip: the default is to RUN.
        item.add_marker(pytest.mark.skip(
            reason="free_network: no route to the internet; these tests reach "
                   "arXiv and are skipped rather than failed"))
    try:
        yield
    finally:
        set_free_window(False)
        _state.current_nodeid = None


def _is_known_outbound(nodeid: str) -> bool:
    return any(key in nodeid for key in KNOWN_OUTBOUND)


@pytest.fixture(autouse=True)
def _netguard(request):
    """Fail-in-teardown under strict mode.

    Teardown, not the raise, is the reliable signal: several call sites
    (bench/immune_agents.py:5048 among them) catch bare `Exception`, so a
    raised guard error is swallowed and the test passes with the attempt
    invisible. 11 of the 62 measured offenders behaved exactly that way.
    """
    nodeid = request.node.nodeid
    before = len(_state.per_test.get(nodeid, []))
    yield
    if _LIVE:
        return
    strict = _STRICT or request.config.getoption("--netguard-strict", default=False)
    if not strict:
        return
    if _is_known_outbound(nodeid) or request.node.get_closest_marker("allow_outbound"):
        return
    after = _state.per_test.get(nodeid, [])
    if len(after) > before:
        new = after[before:]
        targets = sorted({f"{r['kind']}:{r['target']}" for r in new})
        pytest.fail(
            f"netguard(strict): this test attempted {len(new)} outbound "
            f"call(s) -> {', '.join(targets)}. Tests must be offline. Either "
            f"inject a fake at the call site, or — if the call is genuinely "
            f"the thing under test — mark it "
            f"`@pytest.mark.network` and `@pytest.mark.allow_outbound`.",
            pytrace=False,
        )


def _report_unsupported_done_entries(terminalreporter):
    """Name the DONE entries whose evidence failed this session.

    THE GAP THIS CLOSES. The DONE-evidence guard checks that each entry's named
    test file exists, contains a real asserting test, and is collected. It never
    checks that the test PASSES. On 2026-09-10 task V3 was DONE naming
    `test_note_lint_guard_2026-09-09.py`, that file went 10 of 10 red because task
    V1 had added a 6th guard to `hooks/pre-commit` while V3's fixture still built
    its repository with 4, and the guard stayed green. A completion claim stood on
    a wholly failing test for over an hour.

    This adds NO test runs. It reads outcomes the session already produced and
    maps them back to the entries that claim them, so a red suite says which
    completion claims it invalidates rather than only how many tests broke.
    """
    failed = [r.nodeid for r in
              terminalreporter.stats.get("failed", []) + terminalreporter.stats.get("error", [])]
    if not failed:
        return
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "scripts"))
        from task_list_markers import unsupported_done_entries
        hits = unsupported_done_entries(failed)
    except Exception as exc:  # pragma: no cover - never mask the real failures
        terminalreporter.write_line(
            f"  (could not map failures to task-list entries: {exc})")
        return
    if not hits:
        return
    terminalreporter.write_sep("=", "DONE ENTRIES WHOSE EVIDENCE FAILED")
    for ident, files in sorted(hits.items()):
        terminalreporter.write_line(
            f"  task {ident} is marked DONE and names: {', '.join(files)}")
    terminalreporter.write_line(
        "  A DONE marker naming a failing test is a completion claim with no "
        "support.\n  Repair the test or move the entry off DONE — do not leave both.")


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    #: ★ THE WATCHER'S OWN REPORT, entry B192. A ledger nobody reads is the
    #: same defect as no ledger, so the attribution is printed in the summary
    #: AND written beside the run. Silent when the watcher is off, so a normal
    #: board gains 0 lines.
    if _WATCH_TREE:
        try:
            _ev = _watch_state["events"]
            terminalreporter.write_sep("=", "TREE WATCHER (CDSFL_WATCH_TREE=1)")
            if not _ev:
                terminalreporter.write_line(
                    "  0 paths appeared during the run. The tree was not written "
                    "to by any test file in this session.")
            else:
                terminalreporter.write_line(
                    f"  {len(_ev)} path(s) appeared DURING the run, attributed to "
                    f"the test file that was executing:")
                for e in _ev:
                    who = e["appeared_while_running"] or "(before the first test)"
                    terminalreporter.write_line(f"    {e['path']}")
                    terminalreporter.write_line(f"        while running: {who}")
            _out = _REPO_FOR_WATCH / ".cdsfl_tmp" / "tree_watch.jsonl"
            _out.parent.mkdir(parents=True, exist_ok=True)
            with _out.open("a", encoding="utf-8") as _fh:
                _fh.write(json.dumps({"events": _ev}) + "\n")
            terminalreporter.write_line(f"  ledger: {_out}")
        except Exception as _wexc:                             # noqa: BLE001
            terminalreporter.write_line(f"  tree watcher report FAILED: {_wexc}")
    _report_unsupported_done_entries(terminalreporter)
    if _LIVE:
        terminalreporter.write_sep(
            "=", f"netguard DISABLED ({OPT_IN_ENV}=1) — live calls were permitted",
        )
        return
    if not _state.total:
        return
    tr = terminalreporter
    tr.write_sep("=", "netguard: outbound attempts denied")
    for nodeid in sorted(_state.per_test):
        counts: Dict[str, int] = {}
        for r in _state.per_test[nodeid]:
            key = f"{r['kind']}:{r['target']}"
            counts[key] = counts.get(key, 0) + 1
        known = " [known]" if _is_known_outbound(nodeid) else ""
        tr.write_line(
            f"  {nodeid}{known}  ->  "
            + ", ".join(f"{k} x{v}" for k, v in sorted(counts.items()))
        )
    strict = _STRICT or config.getoption("--netguard-strict", default=False)
    tail = (
        "STRICT WAS ACTIVE: every attempting test above is on the "
        "KNOWN_OUTBOUND list or carries @pytest.mark.allow_outbound."
        if strict
        else "Run with --netguard-strict to fail on attempts."
    )
    tr.write_line(
        f"{_state.total} attempt(s) across {len(_state.per_test)} test(s); "
        f"all denied. {tail}"
    )


def restore_modes_for_cleanup(root) -> None:
    """Make a pytest temp tree deletable, WITHOUT reaching outside it.

    Extracted from the autouse fixture on 2026-10-17 so a guard can CALL it
    rather than depend on test ordering to observe its teardown. A test that
    asserted on this by running after another test would prove nothing the
    moment the order changed.
    """
    try:
        for p in sorted(pathlib.Path(root).rglob("*"), reverse=True):
            # A SYMLINK IS SKIPPED, BECAUSE `Path.chmod` FOLLOWS IT OUT OF THE
            # SANDBOX. Found 2026-10-17 by execution: a new test symlinked the
            # repo's `scripts/` tree into `tmp_path`, and this teardown chmodded
            # 22 REAL REPO FILES to 600, stripping the execute bit git records as
            # 100755. The reach is not limited to the repo --
            # `test_desktop_mirrors_stay_current_2026-09-10` symlinks EVERY entry
            # of `Path.home()` into `tmp_path`, and
            # `test_canary_seeding_2026-08-28` symlinks the repository root, so
            # every run of those has been setting real files to 600 and real
            # directories to 700. The evidence is the pair of literals: the umask
            # here is 022, so anything created by a tool on this machine is 644,
            # yet `~/.zshrc`, `~/.gitconfig`, `~/AGENTS.md` and 361 of 400 tracked
            # scripts stand at exactly 600 and the repository root at exactly 700.
            #
            # SKIPPING LOSES NOTHING. `rm_rf` unlinks a symlink without reading
            # its target, so the target's permissions were never needed to delete
            # the tree -- which is all this fixture exists to make possible.
            if p.is_symlink():
                continue
            try:
                p.chmod(0o700 if p.is_dir() else 0o600)
            except OSError:
                pass
        if not pathlib.Path(root).is_symlink():
            pathlib.Path(root).chmod(0o700)
    except OSError:
        pass


@pytest.fixture(autouse=True)
def _restore_tmp_permissions_for_cleanup(request):
    """Give pytest back the permissions it needs to delete its own temp trees.

    MEASURED 2026-09-08: 4 `garbage-*` directories totalling 11 MB had accumulated
    under pytest's temp root, each holding directories at mode 000 or 600 that
    `rm_rf` could not traverse. Every affected run ends with a wall of
    `PytestWarning: (rm_rf) error removing ...`, which buries the actual pass/fail
    line -- the summary for one run was invisible behind 30 lines of it.

    The cause is legitimate: `test_vault_seal_is_safe_2026-09-07` and
    `test_sv_memory_unreadable_2026-08-26` chmod directories DOWN on purpose,
    because that is the condition under test. They simply never chmod back, and a
    helper function has no teardown to do it in.

    Contents checked before writing this: the leftovers hold fixture strings
    (`{"nested": "secret-1"}`), NOT real key material. So this is hygiene, not
    exposure.

    Teardown-only, so a test asserting on modes still sees them; this runs after.
    """
    yield
    tmp = request.node.funcargs.get("tmp_path") if hasattr(request.node, "funcargs") else None
    if tmp is None:
        return
    restore_modes_for_cleanup(tmp)


#: ★ THE CENSUS PRODUCER RUNS ONCE PER SESSION, NOT ONCE PER GUARD.
#: Added 2026-11-26 after it refused a commit board for the 2nd time.
#:
#: WHAT HAPPENED. `scripts/the_census_counts_what_the_reader_excludes_2026-11-04.py`
#: is executed by 2 DECLARED board guards with a BYTE-IDENTICAL invocation:
#:   - test_the_census_producer_actually_runs_2026-11-04.py, via a module-scoped
#:     `run` fixture, and
#:   - test_the_census_counts_only_his_writing_2026-11-04.py, INLINE inside a
#:     test at line 275.
#: Both pass `cwd=REPO, capture_output=True, text=True, timeout=600` and both
#: read only `returncode` and `stdout`. So a board pays for the same producer
#: TWICE, at a standalone cost measured at 313.2 s, and the 2nd payment buys
#: nothing.
#:
#: WHY RAISING THE TIMEOUT DID NOT WORK, and I tried it tonight. The budget was
#: lifted from 300 s to 600 s earlier the same day to match the sibling, on the
#: reasoning that 600 s leaves 1.92x headroom over 313.2 s. The board then timed
#: out ANYWAY at about 42 per cent, and -- exactly as guard A's own comment
#: records from the previous occurrence -- pytest was killed before printing its
#: summary, so the other failures went unnamed. A standalone measurement cannot
#: size a budget for a subprocess competing with 2500 other tests on 8 cores and
#: 8 GiB. Raising it again would be the treadmill entry B178 already names.
#:
#: WHY A SESSION FIXTURE IS THE FIX RATHER THAN A BIGGER NUMBER. It is the only
#: change that reduces the WORK instead of extending the allowance: 2 identical
#: executions become 1. It is behaviour-preserving, because both consumers want
#: the same command and the same 2 fields. And it is not autouse, so it costs
#: nothing for the 988 test files that never ask for it.
#:
#: ★ IT MUST NOT TURN A TIMEOUT INTO A PASS. On timeout the fixture RAISES, the
#: same as the inline call it replaces. A fixture that swallowed the timeout and
#: skipped would convert a refusal into silence, which is the vacuous-guard
#: fault this project has met repeatedly.
#: 4x, the SAME headroom `scripts/cdsfl_sv.py:COMMIT_TIMEOUT_HEADROOM` uses, and
#: cited rather than re-chosen so there is 1 multiplier in the project and not 2.
CENSUS_TIMEOUT_HEADROOM = 4
#: THE FLOOR IS DERIVED FROM A MEASUREMENT, not picked. 306.47 s is the producer's
#: real standalone cost, timed on 2026-11-26 with `/usr/bin/time -p`, exit 0 and
#: "ALL HELD: True". 4 x 306.47 = 1225.88, so the floor is 1226 s. Re-time the
#: producer and re-derive this if it is ever quoted again.
CENSUS_MEASURED_STANDALONE_S = 306.47
CENSUS_TIMEOUT_FLOOR = int(CENSUS_TIMEOUT_HEADROOM * CENSUS_MEASURED_STANDALONE_S) + 1
#: OUTSIDE the repository: a ledger inside the tree would be an untracked file
#: the board's own cleanliness guards can see, which is `a guard can write to
#: the live file it guards`.
CENSUS_LEDGER = pathlib.Path.home() / ".claude" / ".cdsfl_census_seconds"


def _record_census_seconds(elapsed: float) -> None:
    """Append this run's cost. NEVER raises: a ledger is a convenience."""
    try:
        CENSUS_LEDGER.parent.mkdir(parents=True, exist_ok=True)
        with CENSUS_LEDGER.open("a", encoding="utf-8") as f:
            f.write(f"{elapsed:.2f}\n")
    except Exception:                      # noqa: BLE001
        pass


def _census_budget(repo) -> int:
    """`max(FLOOR, 4 x the worst of the last 10 recorded runs)`.

    With no ledger the floor applies, exactly as `commit_timeout` does on a
    fresh checkout. An unreadable ledger also yields the floor -- the error
    path must never produce a SMALLER budget than the floor, because that would
    turn a missing file into a refused commit.
    """
    try:
        vals = [float(x) for x in
                CENSUS_LEDGER.read_text(encoding="utf-8").split()[-10:]]
    except Exception:                      # noqa: BLE001
        return CENSUS_TIMEOUT_FLOOR
    if not vals:
        return CENSUS_TIMEOUT_FLOOR
    return max(CENSUS_TIMEOUT_FLOOR,
               int(CENSUS_TIMEOUT_HEADROOM * max(vals)) + 1)


@pytest.fixture(scope="session")
def census_producer_run():
    """Execute the census producer ONCE per pytest session and share the result.

    Returns the CompletedProcess. Skips -- visibly -- when the producer or the
    corpus it reads is absent, which is what both existing guards already do;
    a test that passes on a missing corpus is the vacuous case.
    """
    import subprocess
    import sys

    repo = pathlib.Path(__file__).resolve().parents[2]
    producer = (repo / "scripts"
                / "the_census_counts_what_the_reader_excludes_2026-11-04.py")
    responses = pathlib.Path.home() / "Developer_Projects" / "Responses"
    if not producer.is_file():
        pytest.skip(f"producer absent: {producer}")
    if not responses.is_dir():
        pytest.skip(f"the Responses corpus is absent at {responses}")
    #: ★ THE BUDGET IS DERIVED, NOT TYPED, and the 600 it replaces refused a
    #: 4th commit board on 2026-11-26 AFTER the duplicate execution was removed.
    #:
    #: WHAT THE DEDUP DID AND DID NOT DO. Removing the 2nd execution is proven
    #: -- `pytest --setup-plan` reports this fixture set up exactly once across
    #: both guard files, with 7 consumers -- and it halved the TOTAL exposure.
    #: It does nothing for a SINGLE call that exceeds the budget, which is what
    #: happened: standalone the producer takes 306.47 s and exits 0, and under a
    #: 6000-test board on 8 cores 1 call still passed 600 s. I had written that
    #: paying the budget once instead of twice "buys 2x the headroom"; that is
    #: true of the total and irrelevant to 1 call breaching it, and it is
    #: recorded here because the sentence was wrong where it mattered.
    #:
    #: THE SHAPE IS THE PROJECT'S OWN, from `scripts/cdsfl_sv.py:commit_timeout`:
    #: `max(FLOOR, 4 x recorded)`, built after a fixed 60 s waiter killed every
    #: `sv --commit` once the guard set outgrew it. Its docstring states the
    #: principle this guard needed: *"A LARGER TYPED NUMBER WOULD ONLY MOVE THE
    #: DATE OF THE NEXT FAILURE"*. Raising 300 to 600 by hand earlier today was
    #: exactly that move, and it bought about 6 hours.
    #:
    #: AND A TIMEOUT HERE EXISTS TO CATCH A HANG, NOT TO ENFORCE A SPEED LIMIT.
    #: George ruled on 2026-11-10 that a commit takes as long as it takes and
    #: that a bound is only worth having for the case that never returns. A
    #: slow producer returns; a hung one does not.
    budget = _census_budget(repo)
    t0 = time.time()
    try:
        return subprocess.run([sys.executable, str(producer)], cwd=str(repo),
                              capture_output=True, text=True, timeout=budget)
    finally:
        _record_census_seconds(time.time() - t0)
