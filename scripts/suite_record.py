#!/usr/bin/env python3
"""The last full-suite measurement, recorded so `sv` can CITE it instead of re-running.

FOUNDER, 2026-09-20: *"sv normally takes minutes? Hopefully we aren't looking at
hours?"* It was looking at 23 minutes, because the SESSION STATE block quotes a
suite figure and I re-ran the whole suite to make that figure fresh. Nothing
required that. The A23 guard requires a suite figure to NAME A PRODUCER a reader
can re-run; it does not require the run to have happened during this `sv`.

So the full run writes a record here, and `sv` cites it: commit, date, counts,
exit code, wall clock, whether the tree was clean, and the exact command. The
figure then travels with its producer by construction rather than by my
remembering to paste one, which is `measured-rate-travels-with-its-script`
applied to the 1 number a post-compaction reader trusts most.

  record   -- parse a finished pytest log and write the record
  cite     -- print the sentence `sv` puts in the state block
  check    -- exit 3 if the record is older than HEAD (for launchers)

Writes only `resources/suite_record.json`, and only under `record`.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
RECORD = REPO / "resources" / "suite_record.json"
COMMAND = "python3 -m pytest bench/tests/ -q --netguard-strict"
#: A pytest tail is a list of `<count> <outcome>` tokens and a duration. It is
#: READ AS TOKENS rather than matched as a fixed sequence, and that is the
#: repair of 2026-09-20 rather than a style choice.
#:
#: THE DEFECT, found by an adversarial audit of the night's own commits and
#: reproduced before it was touched. The previous pattern hard-coded the order
#: `failed, passed, skipped, xfailed` and had NO GROUP FOR `error`. pytest
#: reports a fixture or teardown failure as a separate ERROR category printed
#: AFTER the passes, so `3 passed, 1 error in 0.17s` parsed as failed=0. record()
#: then derives `1 if failed else 0`, so a run pytest exited 1 on was recorded
#: GREEN -- and `gate()` would have released 4 paid seats against it. The same
#: rigidity read `8126 passed, 12 failed` as 0 failed, because the failed group
#: only matched BEFORE the passes.
#:
#: SO THE RULE IS NOW: read every token, and REFUSE on a token not in the table
#: below rather than silently scoring it 0. A count the parser cannot name is
#: exactly how this went wrong, and the next unmodelled outcome must be loud.
TOKEN = re.compile(r"(\d[\d,]*)\s+(failed|passed|skipped|xfailed|xpassed|"
                   r"errors?|deselected|warnings?|rerun|reruns)\b")
DURATION = re.compile(r"\bin ([\d.]+)s")
COUNT_WORD = re.compile(r"(\d[\d,]*)\s+([A-Za-z]+)")

#: An outcome that makes the run RED. `error` is here because its absence is
#: what defeated the spend gate.
RED_OUTCOMES = ("failed", "error", "errors")

#: Counted, reported, and not red.
GREEN_OUTCOMES = ("passed", "skipped", "xfailed", "xpassed", "deselected",
                  "warnings", "warning", "rerun", "reruns")

#: ★ THE SENTINEL A PARTIAL RUN WRITES, AND THE ONE DEFINITION OF IT.
#: `scripts/chunked_suite_2026-11-30.py` IMPORTS this name rather than spelling
#: its own copy, so the producer and this recorder cannot drift apart.
#:
#: THE DEFECT IT CLOSES, confirmed by execution on 2026-11-30 before this was
#: written. The chunked runner splits the suite into 83 pytest processes and
#: ends with a summed, pytest-shaped `CHUNKED AGGREGATE` tail. `parse()` takes
#: the LAST duration-and-token line, so that aggregate records correctly for a
#: COMPLETE run -- and equally correctly for a PARTIAL one. A run of chunks 80
#: to 83 under `CDSFL_CHUNK_ONLY` emits `48 passed in 45.00s`, which parsed as
#: failed=0 and derived exit code 0: 48 tests of about 18,400, recorded as a
#: GREEN FULL SUITE. The runner already printed `★ PARTIAL RUN ... must never be
#: recorded as one` and this recorder could not see it, so the warning was prose
#: addressed to a human while the machine recorded the opposite.
#:
#: WHY THAT MATTERS MORE THAN ITS SIZE. `bench/reference_runner_v3.py`'s
#: preflight REFUSES an experiment whose last full-suite record is not green, and
#: the only override is `RUNNER_SUITE_UNCHECKED=1`, which is forbidden here. So
#: this record is the single gate between a partially-verified harness and a run
#: whose result would have to be discarded. Re-running only the failing chunks is
#: the whole point of chunking, which puts this route on the ordinary path rather
#: than on an exotic one.
#:
#: REFUSING IS THE SAFE DIRECTION: this check only ever refuses MORE, never less,
#: and a refusal costs a re-run while a false green costs a discarded experiment.
PARTIAL_SENTINEL = "CDSFL_PARTIAL_RUN=1"
#: What a COMPLETE run writes, so the absence of the partial sentinel is a
#: positive statement rather than merely a missing string.
COMPLETE_SENTINEL = "CDSFL_PARTIAL_RUN=0"


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True,
                          text=True).stdout.strip()


def parse(log_text: str) -> dict:
    """Counts from a pytest tail. Returns {} when the log has no summary line.

    Raises SystemExit on a summary carrying an outcome word this parser does not
    model, because scoring an unknown token as 0 is precisely how a red suite
    was recorded green.
    """
    summary = None
    for line in log_text.splitlines():
        if DURATION.search(line) and TOKEN.search(line):
            summary = line              # the LAST such line is pytest's tail
    if summary is None:
        return {}

    # ★ ANNOTATED EXPLICITLY, 2026-11-02, and the 2 wider values are widened
    # DELIBERATELY below rather than by accident. The type checker reported 2
    # findings here -- a float and a list[str] assigned into a mapping it had
    # inferred as dict[str, int] -- and both were real: this record genuinely
    # holds 3 kinds of value. The counters stay int so `+=` below is checked
    # arithmetic rather than silenced, and the widening happens at 1 visible
    # point. `Any` was NOT used: it would make the checker pass by refusing to
    # look, which is the exact fault
    # bench/tests/test_a_clean_mypy_is_not_an_unchecked_one_2026-11-02.py exists
    # to catch. No behaviour changes: the returned mapping carries the same keys
    # and the same values as before.
    counts: dict[str, int] = {"passed": 0, "failed": 0, "skipped": 0,
                              "xfailed": 0, "xpassed": 0, "errors": 0,
                              "deselected": 0}
    for n, word in TOKEN.findall(summary):
        key = "errors" if word.startswith("error") else word
        if key in counts:
            counts[key] += int(n.replace(",", ""))

    # ANYTHING THE TABLE DOES NOT NAME IS LOUD, NOT SILENT.
    modelled = set(RED_OUTCOMES) | set(GREEN_OUTCOMES)
    unknown = sorted({w for _, w in COUNT_WORD.findall(summary)
                      if w.lower() not in modelled and w.lower() != "s"})
    if unknown:
        raise SystemExit(
            f"pytest summary carries outcome word(s) this parser does not "
            f"model: {unknown}. Refusing to record rather than scoring them 0 "
            f"-- an unmodelled count is how a red suite was recorded GREEN on "
            f"2026-09-19. Summary line: {summary.strip()!r}")

    # The record widens HERE, once, and says so.
    out: dict[str, object] = dict(counts)
    d = DURATION.search(summary)
    out["seconds"] = float(d.group(1)) if d else 0.0

    # ★ THE IDENTITIES, NOT JUST THE COUNT (2026-11-01). This record stored
    # `failed: 22` and nothing else, so a reader meeting `failed: 9` the next
    # night could not tell whether the 9 were a subset of the 22, 9 new ones, or
    # a swap -- and answering it took reading a prose report. That is the
    # "pin a set, not a count" defect, met for the 3rd time in one evening and
    # the 2nd time inside an instrument whose job is to report suite health.
    # pytest's own `short test summary info` block names every one of them.
    out["failed_tests"] = sorted({
        line.split(None, 1)[1].strip()
        for line in log_text.splitlines()
        if line.startswith(("FAILED ", "ERROR ")) and len(line.split(None, 1)) > 1})
    return out


def declares_itself_partial(log_text: str) -> bool:
    """Does this log state, in machine-readable form, that it is a partial run?

    Separated from `record` so a guard can EXECUTE the predicate against both
    the sentinel and a real log without writing a record -- `execute-do-not-grep`
    applied to the check whose failure mode is a false green.
    """
    return PARTIAL_SENTINEL in log_text


def record(log: pathlib.Path, exit_code: int | None, clean: bool | None) -> dict:
    log_text = log.read_text(encoding="utf-8", errors="replace")
    if declares_itself_partial(log_text):
        raise SystemExit(
            f"REFUSING to record {log}: it carries {PARTIAL_SENTINEL}, so the "
            f"run covered only part of the suite. Its summed tail is "
            f"pytest-shaped and would otherwise be recorded as a full-suite "
            f"result -- measured 2026-11-30, 4 of 83 chunks recorded as GREEN. "
            f"Run every chunk, or record nothing: the preflight that reads this "
            f"record is the gate between a partly-verified harness and a run "
            f"whose result must be discarded.")
    counts = parse(log_text)
    if not counts:
        raise SystemExit(f"no pytest summary line in {log}: nothing to record")
    if exit_code is None:
        m = re.search(r"PYTEST_EXIT=(\d+)", log_text)
        exit_code = int(m.group(1)) if m else (
            1 if (counts["failed"] or counts.get("errors")) else 0)
    if clean is None:
        clean = not _git("status", "--short")
    #: ★ THE COMMAND RECORDED IS THE ONE THAT RAN, 2026-11-30. This read
    #: `"command": COMMAND` unconditionally, so EVERY record claimed to come
    #: from the monolithic invocation whatever produced the log. That is the
    #: sole reason a chunked full-suite run could not be recorded: not that the
    #: run was unsound, but that the artefact would have misdescribed its own
    #: provenance. A log may now DECLARE its command and it is carried through;
    #: a log that declares none still records the constant, so every log in the
    #: archive records exactly as it did before.
    _declared = re.search(r"^CDSFL_RUN_COMMAND:[ \t]*(.+)$", log_text, re.M)
    out = {"command": (_declared.group(1).strip() if _declared else COMMAND),
           "commit": _git("rev-parse", "--short", "HEAD"),
           "when": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
           "exit_code": exit_code, "tree_clean_at_record_time": clean, **counts}
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    RECORD.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    return out


def cite() -> str:
    """The sentence `sv` writes. It NAMES THE COMMAND, which is what the guard wants."""
    if not RECORD.is_file():
        return ("No full-suite record exists yet. Run "
                f"`{COMMAND}` and record it with "
                "`python3 scripts/suite_record.py record --log <file>`.")
    r = json.loads(RECORD.read_text(encoding="utf-8"))
    state = "GREEN" if r["exit_code"] == 0 else f"{r['failed']} FAILED"
    tree = "" if r.get("tree_clean_at_record_time", True) else \
        " The tree was NOT clean when this was measured, so the figure belongs to the run and not cleanly to the commit."
    return (f"**The last full-suite measurement, {state}, at `{r['commit']}` on "
            f"{r['when'][:10]}: {r['passed']:,} passed, {r['failed']} failed, "
            f"{r['skipped']} skipped, {r['xfailed']} xfailed, {r['seconds']:.2f} s, "
            f"pytest exit code {r['exit_code']}**, from `{r['command']}`. Cited, not "
            f"re-run: `sv` does not re-measure an unchanged tree.{tree}")


def stale() -> tuple:
    """(is_stale, why). A record older than HEAD describes a tree that has moved."""
    if not RECORD.is_file():
        return True, "no full-suite record exists"
    r = json.loads(RECORD.read_text(encoding="utf-8"))
    head = _git("rev-parse", "--short", "HEAD")
    if r["commit"] == head:
        return False, f"recorded at HEAD ({head})"
    behind = _git("rev-list", "--count", f"{r['commit']}..HEAD")
    return True, (f"recorded at {r['commit']}, HEAD is {head}"
                  + (f", {behind} commit(s) later" if behind else ""))


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    # `nargs="?"` IS DELIBERATE, and it is the same repair panel_brief_validate.py
    # already carries. With a REQUIRED positional, argparse reports "the following
    # arguments are required: action" BEFORE it reaches an unrecognised flag, so
    # `--fix-timestamps` -- a flag this script does not have -- came back as a
    # missing-argument error rather than "unrecognized arguments". A script that
    # silently accepts a retired flag and does nothing with it is the defect the
    # repository guard exists to catch, so the positional is made optional and the
    # absence is reported here instead of by argparse.
    ap.add_argument("action", nargs="?", choices=("record", "cite", "check"))
    ap.add_argument("--log", type=pathlib.Path, help="a finished pytest output file")
    ap.add_argument("--exit-code", type=int)
    ap.add_argument("--clean", action="store_true", help="assert the tree was clean")
    a = ap.parse_args(argv)
    if a.action is None:
        ap.print_usage(sys.stderr)
        print("suite_record.py: error: an action is required "
              "(record, cite or check)", file=sys.stderr)
        return 2
    if a.action == "record":
        if not a.log:
            raise SystemExit("record needs --log <pytest output file>")
        out = record(a.log, a.exit_code, True if a.clean else None)
        print(json.dumps(out, indent=2))
        return 0
    if a.action == "cite":
        print(cite())
        return 0
    is_stale, why = stale()
    print(("STALE: " if is_stale else "CURRENT: ") + why)
    return 3 if is_stale else 0


if __name__ == "__main__":
    sys.exit(main())


#: A hostname that CANNOT EXIST but still matches the tripwire's suffix rule
#: (`h == d or h.endswith("." + d)`), so probing costs no real lookup of a real
#: service. In the normal case the tripwire raises before any DNS is attempted.
_TRIPWIRE_PROBE_HOST = "cdsfl-tripwire-probe.api.openai.com"
#: A proxy intercepts the connection, so the CLIENT resolves the PROXY and the
#: paid host never reaches `getaddrinfo` at all -- the tripwire is never asked.
_PROXY_VARS = ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy",
               "ALL_PROXY", "all_proxy")


#: The dispatch routes that pass through THIS PROCESS's `socket.getaddrinfo`,
#: read from `bench/experiment_11_orchestrator.py:dispatch`. `codex_exec` runs
#: `codex exec` as a SUBPROCESS, which no in-process patch can see. Any api not
#: named here is treated as outside the tripwire, the direction that does not
#: spend. `claude_cli` is not a paid route and callers do not pass it.
_TRIPWIRE_COVERED_APIS = frozenset({"openrouter", "deepseek", "google"})
#: The values that mean "off" for an override variable. `os.environ.get(name)`
#: is truthy for "0", so `RUNNER_SUITE_UNCHECKED=0` AUTHORISED a paid dispatch
#: on a red record until 2026-12-06.
_FALSY = ("", "0", "00", "false", "no", "off", "none")


def live_proxies() -> list[str]:
    """Every proxy the HTTP client would honour, by the client's OWN rule.

    httpx and requests call `urllib.request.getproxies()`, which matches ANY
    environment variable whose lower-cased name ends `_proxy` and, on macOS and
    Windows with none set, reads the SYSTEM proxy configuration. The 6 exact
    names this module used to check missed `Https_Proxy`. Ticket
    frx:7eeae8effc55. `no_proxy` is an exclusion list, not a proxy.
    """
    import os
    import urllib.request
    found = [k for k, v in os.environ.items()
             if v and k.lower().endswith("_proxy") and k.lower() != "no_proxy"]
    found += [k + " (getproxies)" for k, v in urllib.request.getproxies().items()
              if v and k != "no"]
    return sorted(set(found))


def _paid_probe_hosts() -> list[str]:
    """One name that cannot exist under EVERY paid host the tripwire lists.

    The probe used to test `api.openai.com` alone, so a resolver refusing that
    1 host and resolving the other 12 read as "impossible". Raises on a failed
    import, and the caller fails closed.
    """
    import pathlib
    bench = str(pathlib.Path(__file__).resolve().parent.parent / "bench")
    if bench not in sys.path:
        sys.path.insert(0, bench)
    from live_dispatch_policy import PAID_HOSTS
    return ["cdsfl-tripwire-probe." + h for h in sorted(PAID_HOSTS)]


def paid_dispatch_is_impossible(paid_apis=None) -> tuple[bool, str]:
    """Is a paid dispatch physically UNREACHABLE in this process? PROBED, not trusted.

    ★ WHY THIS EXISTS. `gate()`'s docstring states its whole justification: "A
    ROUND WITH 0 PAID SEATS IS NOT GATED ... where nothing is spent there is
    nothing to protect." The runner's call site at
    `bench/reference_runner_v3.py:18827` counts `paid_seats` from the CONFIG'S
    MODEL LABELS, so B20's dry-run arm reports 4 paid seats while its wrapper
    installs the transport-layer tripwire before the runner runs, in the same
    process, so nothing can bill. That count is of INTENT, not of POSSIBILITY.

    ★ THE FIRST VERSION TRUSTED A MARKER AND A FREE PANEL BROKE IT THE SAME DAY.
    It returned True whenever `socket.getaddrinfo` carried
    `_cdsfl_paid_tripwire`. `functools.wraps` COPIES `__dict__`, so ANY later
    wrapper of the resolver -- a retry shim, a tracer, a vendored client's own
    patch -- inherits that marker while refusing nothing. Reproduced here
    directly: with such a wrapper installed the gate believed billing impossible
    while `api.openai.com` RESOLVED. **That was a billing hole, and it was mine.**
    Found by the `fable` seat in round `cy_and_gates_2026-12-01` and confirmed by
    an independent falsifier before this repair was written.

    SO THE MARKER IS NOW ONLY A FAST PATH, AND THE REFUSAL IS PROBED. A marker
    can be copied; a refusal cannot be faked. That is `execute-do-not-grep`
    applied to the gate itself.

    ★ IT COSTS NO NETWORK IN THE NORMAL CASE. The probe runs only when the
    marker claims a tripwire, and a working tripwire raises on the hostname
    before attempting any lookup. Where the marker is absent the function
    returns immediately. Where the marker is present and the behaviour is
    permissive -- the hole -- the call falls through to a lookup of a name that
    cannot exist, so no real service is contacted even then.

    ★ AND A PROXY DEFEATS THE TRIPWIRE ENTIRELY, which the same seat found. With
    `HTTPS_PROXY` set the client resolves the PROXY, so a paid host never
    reaches `getaddrinfo` and the tripwire is never asked. No proxy is set on
    this machine today, so the route is LATENT here -- but latent is not absent,
    and billing may not be called impossible while one is configured.
    """
    import os
    try:
        import socket
        gai = socket.getaddrinfo
        if not getattr(gai, "_cdsfl_paid_tripwire", False):
            return False, ""
        #: ★ THE ROUTES MUST BE KNOWN AND ALL IN-PROCESS. ChatGPT and Codex
        #: carry `codex_exec` as their secondary route; the tripwire's own
        #: RuntimeError on the openrouter primary is caught by the runner, which
        #: then escalates to `codex exec`, outside the patch. `None` means the
        #: caller did not say, and unknown is not a licence to spend. Ticket
        #: frx:844f741ac86e.
        if paid_apis is None:
            return False, ("the tripwire marker is set, but the caller named no "
                           "dispatch routes, so a subprocess route cannot be "
                           "ruled out")
        _outside = sorted({str(a) for a in paid_apis if a} - _TRIPWIRE_COVERED_APIS)
        if _outside:
            return False, (f"the tripwire marker is set, but route(s) {_outside} "
                           f"run outside this process, where the in-process "
                           f"tripwire cannot refuse them")
        live_proxy = live_proxies()
        if live_proxy:
            return False, (f"the tripwire marker is set, but {live_proxy[0]} is "
                           f"configured, so a paid host is resolved by the proxy "
                           f"and never reaches the tripwire")
        try:
            _hosts = _paid_probe_hosts()
            for _i, _h in enumerate(_hosts):
                try:
                    gai(_h, 443)
                except RuntimeError as exc:
                    if "PAID DISPATCH" in str(exc):
                        if _i == len(_hosts) - 1:
                            raise
                        continue            # refused: probe the next host
                    raise
                return False, (f"the marker is set but {_h} was NOT refused, so "
                               f"the tripwire does not cover every paid host")
        except RuntimeError as exc:
            if "PAID DISPATCH" in str(exc):
                return True, (f"the paid-dispatch tripwire is installed AND was "
                              f"probed on all {len(_hosts)} paid hosts: it refuses "
                              f"each at the transport layer, every named route is "
                              f"in-process and no proxy is configured, so no seat "
                              f"can bill")
            return False, (f"the resolver raised {type(exc).__name__} rather than "
                           f"the tripwire's own refusal, so the marker is not "
                           f"evidence of a working tripwire")
        except Exception as exc:                                   # noqa: BLE001
            return False, (f"the marker is set but the call fell through to a "
                           f"real lookup ({type(exc).__name__}), so the tripwire "
                           f"is not refusing")
        return False, ("the marker is set but a paid host RESOLVED, so the "
                       "tripwire is not refusing -- the marker was copied")
    except Exception:                                              # noqa: BLE001
        #: FAIL CLOSED HERE, unlike the gate's other paths: an error in this
        #: probe must not be read as "billing is impossible", because that is
        #: the direction that spends money.
        return False, ""


def gate(*, spend: str, override_env: str, paid_seats: int = 1,
         out=None, err=None, paid_apis=None) -> None:
    """Refuse a PAID dispatch when the last full-suite record is not green.

    FOUNDER, 2026-09-20, as item 2 of 3: the launchers should consult the suite
    record before dispatching. Written once and called from both spending
    launchers -- `bench/confer_maths_panel_2026-09-05.py` and
    `reference_runner_v3.run_preflight` -- because 2 copies of a rule drift, and
    a drifted gate is worse than no gate: it reads as protection that is not
    there.

    THE ASYMMETRY IS THE DESIGN. STALE is normal -- every commit ages the record,
    so refusing on age would refuse nearly every dispatch and the gate would be
    switched off inside a week. RED is a positive statement that something is
    broken. MISSING is neither, and unknown is not a licence to spend.

    A ROUND WITH 0 PAID SEATS IS NOT GATED, and that is the rule working rather
    than bending. This gate's whole justification is that unknown is not a
    licence to SPEND; where nothing is spent there is nothing to protect, and a
    free cc2-and-fable round is exactly how the project's own Section P
    condition is discharged. Refusing it would mean a red suite could block the
    review that closes the entry that turns the suite green -- which is not a
    guard, it is a deadlock. Found 2026-09-20 on the gate's first day, when
    `test_closure_outpaced_discovery_on_the_latest_full_day` was red precisely
    because task A8 was waiting on a free Section P review.

    Raises SystemExit(2) on red, missing or unreadable, unless `override_env` is
    set in the environment or `paid_seats` is 0, in which case it says so and
    returns.
    """
    import os
    out = out or sys.stdout
    err = err or sys.stderr
    try:
        is_stale, why = stale()
        state = json.loads(RECORD.read_text(encoding="utf-8")) if RECORD.is_file() else None
    except Exception as exc:                                       # noqa: BLE001
        print(f"{spend}: suite record unreadable ({type(exc).__name__}: {exc}); "
              f"that is a failed lookup, not a green suite", file=err)
        state, is_stale, why = None, True, "the record could not be read"

    if state is not None and state.get("exit_code") == 0:
        print(f"    suite: GREEN at {state['commit']} — {state['passed']:,} passed, "
              f"{state['failed']} failed" + (f"  [{why}]" if is_stale else ""), file=out)
        return

    _no_spend_possible, _why_no_spend = paid_dispatch_is_impossible(paid_apis)
    if paid_seats == 0 or _no_spend_possible:
        told = (f"exit code {state['exit_code']}, {state.get('failed', '?')} failed"
                if state else "no record exists")
        reason = ("has 0 paid seats" if paid_seats == 0 else
                  f"names {paid_seats} paid seat(s) but {_why_no_spend}")
        print(f"{spend}: the suite record is NOT green ({told}), but this round "
              f"{reason}, so there is no spend to protect. Proceeding.",
              file=err)
        return

    if os.environ.get(override_env, "").strip().lower() not in _FALSY:
        told = (f"exit code {state['exit_code']}, {state.get('failed', '?')} failed"
                if state else "no record exists")
        print(f"{spend}: the suite record is NOT green ({told}); dispatching anyway "
              f"because {override_env} is set", file=err)
        return

    print(f"{spend}: REFUSED — the last full-suite record is not green.", file=err)
    if state is None:
        print(f"  no full-suite record exists at {RECORD}", file=err)
    else:
        print(f"  recorded at {state['commit']} on {state['when'][:10]}: "
              f"{state.get('failed', '?')} failed, {state.get('passed', 0):,} passed, "
              f"pytest exit code {state['exit_code']}", file=err)
    print(f"  currency: {why}", file=err)
    print(f"  fix the suite, then: {COMMAND} | tee /tmp/suite.log ; "
          f"python3 scripts/suite_record.py record --log /tmp/suite.log", file=err)
    print(f"  to dispatch anyway, deliberately: {override_env}=1", file=err)
    raise SystemExit(2)
