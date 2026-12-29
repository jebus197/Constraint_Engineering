#!/usr/bin/env python3
"""Six-model paid panel: does the mathematical model need new mathematics?

Founder-authorised 2026-09-05. Roster: CC1 (the operator, participating with its
own position and synthesising the range), Codex, ChatGPT and DeepSeek on paid
routes, CC2 and Fable on the Max subscription.

NO COMPELLED CONVERGENCE. Each seat returns an independent verdict and its
strongest falsification. Disagreement is preserved as information rather than
smoothed into consensus.

A DISCLOSURE THAT BELONGS IN THE DISPATCHER, NOT ONLY THE BRIEF. The Codex and
ChatGPT seats currently share weights, route and system prompt. The designed
contrast between them -- Codex carrying OpenAI's own agent prompt via `codex
exec`, ChatGPT bare via OpenRouter -- was lost at Run 6 when the Codex seat moved
to OpenRouter to eliminate a 45-to-80-minute-per-round fallback. Recorded in
`project_model_panel_config.md` as "Not yet resolved". Measured 2026-09-05: 5 of
8 differentiating dimensions survive (phenotype, capability fingerprint, delivery
parameters, context budget, temperature); 3 do not (model_id, route, system
prompt). The panel is therefore closer to 4 distinct conditions than 5, and the
brief says so to the seats themselves.
"""
from __future__ import annotations
import concurrent.futures, json, os, sys, threading as _threading, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from experiment_11_orchestrator import (  # noqa: E402
    call_claude_cli, call_deepseek, call_moonshot, call_openrouter)
import panel_sandbox  # noqa: E402
_PANEL_SANDBOX_CWD: str | None = None

#: seat name -> its OWN sandbox. Added 2026-09-11.
#:
#: THE SEATS SHARED ONE WRITABLE DIRECTORY AND RAN IN IT CONCURRENTLY, which
#: destroys the independence the whole `pr` protocol rests on: "run WITHOUT
#: compelled convergence so each model returns an independent verdict". Measured
#: in round 10, and it is not a theoretical risk -- the fable seat's reply
#: describes the `.zenodo.json` identity tier that the cc2 seat had just
#: invented, and reports "my first (background) run reported 33/640 from a stale
#: .pyc (old repo_paths.py with no declared tier)". Fable reviewed cc2's edited
#: tree, not the tree under review. Agreement between seats was therefore not
#: evidence of anything, and `seat_proposals.diff` mixed both seats' edits with
#: no attribution.
#:
#: COST, MEASURED BEFORE CHANGING IT: 6.53 s and 606 MB per copy on this machine.
#: For a 2-seat round that is 13 s against a 15-to-25-minute panel, which is not
#: a reason to keep a broken control.
_SEAT_SANDBOXES: "dict[str, str]" = {}
_SEAT_SANDBOX_LOCK = _threading.Lock()

#: seat name -> [{attempt, path, built}], every tree the seat ever ran in.
#:
#: FOUNDER RULING (j), 2026-09-17, on the round-17 defect: a seat that timed out
#: retried IN THE SAME SANDBOX the timed-out attempt had been editing for half an
#: hour, so 14 of the 19 files it left had no reply behind them. Each attempt now
#: gets its own copy, and each copy is recorded here and harvested at the end --
#: *"the results do not end up simply being discarded, as has happened in the
#: recent past."*
_SEAT_ATTEMPTS: "dict[str, list]" = {}


def harvest_and_retain(seat_attempts: dict, logs_dir, repo, reap: "bool | None" = None) -> dict:
    """Take the results out of every attempt's copy, and KEEP the copies.

    FOUNDER RULING (j), 2026-09-17: *"Take care when a panel review or an
    experiment completes however that the sandbox does not simply get
    automatically deleted and that the results do not end up simply being
    discarded, as has happened in the recent past."*

    The line this replaces destroyed every copy on the way out. The diffs had
    been harvested, but a diff is not a file: a seat that wrote a new script, a
    data file or a figure lost the artefact itself, and round 15 lost even the
    diff to a decode error. So every attempt's tree is harvested into the run's
    own log directory -- whole files, not only diffs -- and the copies are then
    KEPT unless `PANEL_REAP_SANDBOXES=1` says otherwise.
    `panel_sandbox.release` refuses to remove a copy whose harvest did not
    complete, whatever that variable says.

    Separate from the dispatcher so the other runners the founder named -- *"all
    future panel reviews and experiments (both paid and simulated)"* -- can call
    the same rule instead of writing a second one.
    """
    if reap is None:
        reap = os.environ.get("PANEL_REAP_SANDBOXES", "").strip().lower() in ("1", "true", "yes")
    logs_dir = Path(logs_dir)
    manifest, kept, taken = [], [], 0
    for name, attempts in seat_attempts.items():
        for a in attempts:
            if not os.path.isdir(a["path"]):
                manifest.append({"seat": name, "attempt": a["attempt"],
                                 "sandbox": a["path"], "exists": False,
                                 "harvested": False,
                                 "note": "the copy was already gone"})
                continue
            m = panel_sandbox.release(
                Path(a["path"]), Path(repo),
                logs_dir / "sandbox_harvest" / name / f"attempt-{a['attempt']}",
                reap=reap)
            m.update({"seat": name, "attempt": a["attempt"]})
            manifest.append(m)
            taken += m.get("bytes", 0)
            if m.get("exists"):
                kept.append(a["path"])
    out = {"reap_requested": reap, "kept": kept, "harvest_bytes": taken,
           "per_attempt": manifest}
    logs_dir.mkdir(parents=True, exist_ok=True)
    (logs_dir / "sandbox_manifest.json").write_text(json.dumps(out, indent=2),
                                                    encoding="utf-8")
    print(f"    harvested {taken} byte(s) of seat-written files into "
          f"{logs_dir / 'sandbox_harvest'}")
    if kept:
        print(f"    {len(kept)} sandbox copy/copies KEPT, not deleted. They are listed in "
              f"{logs_dir / 'sandbox_manifest.json'}.")
        print("    To remove them when you are finished with them: re-run with "
              f"PANEL_REAP_SANDBOXES=1, or rm -rf {' '.join(kept)}")
    return out


def fresh_sandbox_for_attempt(name: str, attempt: int) -> "str | None":
    """The working directory attempt `attempt` of seat `name` runs in.

    Attempt 1 keeps the copy built before dispatch, so a round with no retry
    costs nothing extra (a copy is 6.53 s and 606 MB, measured). Every later
    attempt gets a NEW copy of the canonical tree, so a retry starts from the
    repository rather than from the wreckage of the attempt that timed out.
    """
    with _SEAT_SANDBOX_LOCK:
        seen = _SEAT_ATTEMPTS.setdefault(name, [])
        if attempt <= 1 and _SEAT_SANDBOXES.get(name):
            path = _SEAT_SANDBOXES[name]
            if not any(a["attempt"] == attempt for a in seen):
                seen.append({"attempt": attempt, "path": path, "built": False})
            set_panel_cwd(path)
            return path
    # `own_round` CLOSES THE RETRY HOLE: this call clones the LIVE tree, which by
    # retry time holds any co-seat reply that has already landed. Proven by
    # execution 2026-10-08 -- see `panel_sandbox.coseat_survivors`.
    path = str(panel_sandbox.build(_REPO, blind_of=_BLIND_OF,
                                   blind_text=_blind_text_for(_BLIND_OF),
                                   own_round=_logs_dir().name))  # outside the lock: 6.53 s
    with _SEAT_SANDBOX_LOCK:
        _SEAT_SANDBOXES[name] = path
        _SEAT_ATTEMPTS.setdefault(name, []).append(
            {"attempt": attempt, "path": path, "built": True})
    set_panel_cwd(path)
    print(f"    {name} attempt {attempt} confined to a FRESH copy: {path}", flush=True)
    return path


def confine_this_thread(name: str) -> "str | None":
    """Set THIS thread's panel cwd to `name`'s own sandbox, and return it.

    EXTRACTED 2026-09-11 so the guard can CALL it. `test_panel_sandbox_2026-09-07`
    asserted that the literal string `set_panel_cwd(_PANEL_SANDBOX_CWD)` appeared
    in `dispatch`'s source. Giving each seat its OWN sandbox renamed the argument
    and the test went red while the behaviour was correct and stronger than
    before -- the third source-text guard broken by a correct refactor in a
    single day. `execute-do-not-grep`: a test that reads source proves only that
    the source describes itself.

    THE THREAD PART IS THE WHOLE POINT and is not incidental. `_PANEL_CWD_TLS` is
    a `threading.local()` and this runs inside a `ThreadPoolExecutor`, so a value
    set on the main thread is invisible here. The first attempt at the founder's
    confinement ruling failed silently for exactly that reason: main logged
    "seats confined to a copy", every worker passed cwd=None, and the seats ran
    in the live repository.
    """
    cwd = _SEAT_SANDBOXES.get(name) or _PANEL_SANDBOX_CWD
    if cwd:
        set_panel_cwd(cwd)
    return cwd
from experiment_11_orchestrator import set_panel_cwd  # noqa: E402
from experiment_11_orchestrator import accept_reply_or_work  # noqa: E402
from experiment_11_orchestrator import set_tool_log_sink  # noqa: E402
from experiment_11_orchestrator import login_kept  # noqa: E402
from openrouter_tools import (  # noqa: E402
    TOOL_SPECS as _VERIFY_TOOLS, call_openrouter_with_tools)
import build_experiment_tools as _ACCESS_TOOLS  # noqa: E402

#: THE SEATS COULD NOT READ THE THING THEY WERE REVIEWING. Found 2026-09-20,
#: mid-round, by reading a seat's own reply rather than its summary.
#:
#: The panel gave its seats 5 tools -- sympy_verify, z3_verify, pytest_run,
#: ruff_check, mypy_check -- and NOT ONE of them reads a file or runs a Python
#: script. The brief for that round asked seats to read the revised model's
#: specification, execute `CDSFL_revised_core.py`, and search `bench/logs/` for
#: paired repair states. All 3 were structurally impossible, and the seats spent
#: their budget discovering it: cx ran `pytest_run` against 4 standalone scripts
#: and got `no tests ran` 4 times, then reported "Most substantive package
#: claims remain UNVERIFIED in this seat". 2 of 3 paid seats hit the iteration
#: cap having executed almost nothing.
#:
#: WHY IT WENT UNNOTICED. Every seat was verified before dispatch to MAKE tool
#: calls -- 8 of 8 for DeepSeek via OpenRouter, 1 of 1 for Kimi, and so on --
#: and not one check asked WHICH tools. A seat calling a tool it cannot use is
#: still calling a tool, so the pre-flight passed while the capability it was
#: standing in for was absent. The CLI seats were unaffected: cc2 and fable
#: reach the tree through Bash, which is why the archive shows them at 2,754 and
#: 2,530 tool calls against cx's 48.
#:
#: THE UNION, because both halves are load-bearing: the symbolic verifiers that
#: make a claim decidable, and the access tools that let a seat reach the
#: artefact under review. `pytest_run` and `run_pytest` are near-duplicates and
#: both are kept -- a seat picking either gets a working tool, which is the
#: opposite of the failure above.
TOOL_SPECS = list(_VERIFY_TOOLS) + list(_ACCESS_TOOLS.TOOL_SPECS)

_REPO = Path(__file__).resolve().parent.parent
_env = _REPO / ".env"
if _env.is_file():
    for _l in _env.read_text().splitlines():
        _l = _l.strip()
        if not _l or _l.startswith("#") or "=" not in _l:
            continue
        if _l.startswith("export "):
            _l = _l[len("export "):].lstrip()
        _k, _, _v = _l.partition("=")
        os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))

# THE MODULE MUST BE IMPORTABLE. Task A22, 2026-09-11.
#
# This block used to run at IMPORT: it read `sys.argv[1]`, required a BRIEF.md
# beside it, and raised SystemExit(2) when either was missing. So NOTHING could
# import this file -- not a test wanting to inspect one function, not a tool,
# not a reader. The guard for the per-seat sandboxes had to set `sys.argv` and
# `PANEL_BRIEF_UNCHECKED=1` around its import to get in, which is a test working
# around the code rather than testing it.
#
# IT IS THE SAME IMPORT-TIME-SIDE-EFFECT CLASS as `compose_all_2026-08-23.py`,
# fixed under task A2 the day before: a module-level read of a file that need not
# exist, taking down every importer with it. It is also why `--help` on this
# dispatcher printed `no BRIEF.md in .../bench/logs/--help` instead of usage.
#
# WHAT IS PRESERVED EXACTLY: running it still requires the argument and the
# brief, still exits 2, and still prints the same messages. `resolve_brief()` is
# called from `main()`, so the behaviour of an actual run is unchanged -- and
# `bench/tests/test_panel_dispatcher_imports_2026-09-11.py` holds both halves.
LOGS = None
BRIEF = None
PROMPT = ""


def _logs_dir():
    """The run's log directory, or a legible error if the brief is unresolved.

    A22 MOVED THE BINDING OUT OF IMPORT TIME, and this is the price: `LOGS` is
    None until `resolve_brief()` runs, so code that used to find it already
    bound now gets None. Reached through a bare `LOGS / name` that produced
    `TypeError: unsupported operand type(s) for /: 'NoneType' and 'str'` -- a
    message that says nothing about what to do. Two tests found it within the
    hour; the diagnostic is the fix, not the binding.
    """
    if LOGS is None:
        raise RuntimeError(
            "the run directory is not resolved yet: call resolve_brief() "
            "(main() does) before using anything that reads the log directory")
    return LOGS


def resolve_brief(argv=None) -> None:
    """Bind LOGS, BRIEF and PROMPT from the command line. Called by main()."""
    global LOGS, BRIEF, PROMPT
    argv = list(sys.argv if argv is None else argv)
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print("usage: confer_maths_panel_2026-09-05.py <log-dir-name>",
              file=sys.stderr)
        raise SystemExit(0 if len(argv) > 1 else 2)
    LOGS = _REPO / "bench" / "logs" / argv[1]
    BRIEF = LOGS / "BRIEF.md"
    if not BRIEF.is_file():
        print(f"no BRIEF.md in {LOGS}", file=sys.stderr)
        raise SystemExit(2)
    PROMPT = BRIEF.read_text(encoding="utf-8")

# `import json as _json` STOOD HERE and is removed rather than left dead: the
# gate below was its only consumer, and it no longer parses the ledger itself.
# Measured before removing: 0 references to `_json` anywhere in this file and 0
# modules importing it from here. `json` is already imported plainly on line 24
# for anything that needs it, so no capability is lost.
import hashlib as _hashlib
import subprocess as _subprocess
import os as _os
from pathlib import Path as _Path
_ONLY = _os.environ.get("PANEL_ONLY", "")
#: Rounds this dispatch must be BLIND to, comma-separated. Panel review runs in
#: star topology -- each seat answers blind, then a joint round follows once the
#: blind replies are in -- and a sandbox is a whole-repository clone, so a blind
#: round stops being blind the moment an earlier round's replies are harvested
#: into the tree. Recorded as unfixed on 2026-10-03 ("ROUND 2 WAS NOT BLIND WITH
#: RESPECT TO ROUND 1"); it recurred on 2026-10-05 and is now purged and VERIFIED
#: by `panel_sandbox.build(..., blind_of=...)`, which refuses the sandbox rather
#: than returning one that merely looks blind.
_BLIND_OF = tuple(x for x in _os.environ.get("PANEL_BLIND_OF", "").split(",") if x.strip())

#: THE JOINT ROUND'S DECLARED PARENTS. A joint round's brief is NOT byte-identical to
#: the blind briefs -- it carries their replies -- so it cannot be grouped by brief
#: hash and must name what it follows. Enforced in `_refuse_if_topology_is_skipped`.
_JOINT_OF = tuple(x for x in _os.environ.get("PANEL_JOINT_OF", "").split(",") if x.strip())


#: SECONDS BETWEEN THE STARTS OF 2 SEATS THAT SHARE ONE SUBSCRIPTION.
#:
#: 20 is measured, not chosen: above the 18.7 s establishment collision that is
#: the only genuinely simultaneous co-failure in the record, and below the 26.7 s
#: shortest first-seat duration over 91 archived 2-seat rounds, which is the
#: point where a stagger starts losing to strict serialisation (SymPy reduces the
#: condition to `s <= d1`; z3 returns unsat on any counterexample). See the long
#: block at the dispatch site for the full derivation and the founder's ruling.
#:
#: 0 RESTORES STRICT SERIALISATION. It is kept reachable deliberately: the
#: dispatcher's own comment admits the contention hypothesis was never tested by
#: running a panel both ways, and that test needs both directions to exist.
DEFAULT_STAGGER_S = 20.0


def run_seat_group(shared, independent, dispatch_fn, stagger_s):
    """Dispatch every seat, holding shared-subscription seats `stagger_s` apart.

    SEPARATED FROM `main` SO A GUARD CAN EXECUTE IT. The behaviour under test is
    a TIMING property -- do 2 seats on one subscription overlap, and do their
    starts sit far enough apart -- and a test that reads this file's source
    cannot see a timing property at all. `execute-do-not-grep`.

    `stagger_s == 0` serialises the shared group, which is the behaviour that
    stood from 2026-10-05 until the founder's ruling of 2026-10-08. Seats on
    other routes always run concurrently, unchanged in either mode.
    """
    def _run_serial():
        return [dispatch_fn(n, m, r) for n, m, r in shared]

    def _after(delay, n, m, r):
        if delay > 0:
            print(f"    {n}: staggered start in {delay:.0f}s", flush=True)
            time.sleep(delay)
        return dispatch_fn(n, m, r)

    stagger_group = list(shared) if stagger_s > 0 else []
    serial_group = [] if stagger_s > 0 else list(shared)
    workers = max(1, len(list(independent)) + len(stagger_group)
                  + (1 if serial_group else 0))
    out = []
    with login_kept(), concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futs = []
        if serial_group:
            futs.append(pool.submit(_run_serial))
        for i, (n, m, r) in enumerate(stagger_group):
            futs.append(pool.submit(_after, i * stagger_s, n, m, r))
        for n, m, r in independent:
            futs.append(pool.submit(dispatch_fn, n, m, r))
        for f in concurrent.futures.as_completed(futs):
            got = f.result()
            out.extend(got if isinstance(got, list) else [got])
    return out


#: WALL-CLOCK CEILING FOR ONE claude_cli SEAT ATTEMPT, overridable per run.
#:
#: THE DEFAULT BELOW IS THE PANEL'S OWN, so every other caller and every archived
#: run is unchanged. What is new is that a single round can raise it without editing
#: shared code: `call_claude_cli` has roughly 20 callers across this repository,
#: most of them historical confer scripts taking the 300 s function default, and
#: changing that default to serve one panel round would reach all of them.
#:
#: WHY AN OVERRIDE AT ALL -- FOUNDER'S RULING, 2026-10-07: *"The models should be
#: given the time they need to deliver a full response."*
#:
#: AND THE MEASUREMENT THAT SIZES IT, which corrects a figure given to him the
#: same morning. 2426 s was reported as "the measured 95th percentile of observed
#: work"; it was a percentile of durations that INCLUDE attempts killed at the
#: cap, which is circular -- those attempts are right-censored and their true
#: durations are longer than recorded. Kaplan-Meier over 137 attempts, 128
#: completions and 9 censored, computed by hand and by statsmodels to identical
#: values: median 700.7 s, 90th percentile 1728.1 s, 95th percentile 2939.4 s.
#: So 1800 s sits just above the 90th percentile and kills roughly 1 attempt in
#: 10 while it is still working. Producer:
#: `scripts/the_cap_was_measured_on_censored_data_2026-10-08.py`.
#:
#: THIS IS NOT "RAISE THE CAP AND HOPE", and the dispatcher's own record of a
#: 3600 s raise reverted within the hour on 2026-10-06 stands: a longer clock
#: lets a DEGRADED route churn, because the per-call rate is identical whether a
#: seat is working or failing and retrying (20.455 s against 20.816 s per call).
#: The clock cannot separate those 2 states and a bigger number does not help.
#: The real repair is to consume the CLI's stream-json output incrementally so the
#: CALL COUNT is observable mid-flight -- measured 2026-10-08, the tool-log sink
#: does not exist until the subprocess returns, so no progress signal exists
#: today. Until that is built, the override is for a seat KNOWN to be working:
#: use it when a co-seat has completed the same brief, which establishes the route
#: is healthy and the brief is answerable.
#: ★ RAISED 1800 -> 5400 ON 2026-12-13, DERIVED FROM THE RECORD RATHER THAN
#: GUESSED. His instruction that day put every free seat on MAX reasoning effort
#: and warned that max is slower. Measured over 373 successful free-seat attempts
#: in `bench/logs/*/[cc2|fable].json`: median 769.3 s, mean 906.9 s, p90 1554.7 s,
#: and a MAXIMUM of 4475.3 s -- already 2.49x the old default, so seats were
#: being killed at 1800 s before any effort change. 5400 s covers the observed
#: maximum with headroom.
#:
#: THE HONEST LIMIT: those 373 attempts ran at the CLI's default effort, which he
#: states is MEDIUM. Nothing in this project has measured how much slower max is,
#: so 5400 is headroom over a MEDIUM-effort maximum and may still be short. The
#: first max-effort round is the measurement; watch it under `cy` and re-derive
#: this number from it rather than raising it again by feel.
DEFAULT_SEAT_TIMEOUT_S = 5400


def _seat_timeout_seconds() -> int:
    """Read PANEL_SEAT_TIMEOUT_S, or DEFAULT_SEAT_TIMEOUT_S when unset.

    A malformed or non-positive value RAISES rather than falling back, for the
    reason `_stagger_seconds` gives: a scheduling control that silently ignores
    its own input is a control the caller cannot rely on.
    """
    raw = _os.environ.get("PANEL_SEAT_TIMEOUT_S")
    if raw is None or raw.strip() == "":
        return DEFAULT_SEAT_TIMEOUT_S
    try:
        val = int(float(raw))
    except ValueError:
        raise SystemExit(
            f"PANEL_SEAT_TIMEOUT_S={raw!r} is not a number of seconds.")
    if val <= 0:
        raise SystemExit(
            f"PANEL_SEAT_TIMEOUT_S={raw!r} must be positive.")
    return val


def _stagger_seconds() -> float:
    """Read PANEL_STAGGER_S, or DEFAULT_STAGGER_S when it is unset.

    A malformed or negative value RAISES rather than falling back to the default.
    Falling back would make `PANEL_STAGGER_S=-1` or `PANEL_STAGGER_S=abc` run a
    staggered panel while the caller believed it had asked for something else,
    and a scheduling control that silently ignores its own input is the shape
    this project has already paid for more than once.
    """
    raw = _os.environ.get("PANEL_STAGGER_S")
    if raw is None or raw.strip() == "":
        return DEFAULT_STAGGER_S
    try:
        val = float(raw)
    except ValueError:
        raise SystemExit(
            f"PANEL_STAGGER_S={raw!r} is not a number. Use seconds, or 0 to "
            f"serialise the shared-subscription seats.")
    if val < 0:
        raise SystemExit(
            f"PANEL_STAGGER_S={raw!r} is negative. Use 0 to serialise.")
    return val


def _blind_text_for(rounds):
    """Distinctive phrases from the named rounds' replies.

    A PATH PURGE ALONE IS NOT BLINDNESS, and assuming it was is the error this
    exists to stop. Measured 2026-10-05: after purging every path containing the
    round id, the sandbox still carried the other seat's whole verdict through
    `Panel_FULL_RECORD_Fingerprint_Ladder_2026-10-05.md` and
    `The_Blockers_Were_Shown_As_Settled_2026-10-05.md`, neither of which is named
    for the round. The purge reported 0 survivors and the seat could read
    everything. Phrases are taken from the replies themselves so the check cannot
    drift from what was actually said.
    """
    out = []
    for r in rounds:
        d = _REPO / "bench" / "logs" / str(r).strip()
        if d.is_dir():
            out.extend(panel_sandbox.round_fingerprints(d))
    return tuple(out)
# 6 SEATS, AND GEMINI IS BACK (founder ruling, 2026-09-20). Verbatim: *"There is
# no reason why you shouldn't include Gemini! Gemini has traditionally been
# present for most of the project. If you dropped it in a runner for the
# experiments, or in a panel review process, then that is clearly an error on
# your part."* It was absent from this table while the project instructions
# listed it, so the instructions described a panel that had not been running.
#
# THE 2 OPENAI SEATS NO LONGER SHARE A MODEL. Both were `openai/gpt-5.5`: 1
# architecture wearing 2 labels, 4 architectures reported as 5. His ruling,
# verbatim: *"we just run with a normal recent version of ChatGPT and with a
# separate instance of Codex 5.3 from this point on, until project completion. We
# mark the potential confound, state our reasons for this choice, and ensure that
# this choice stick through all future paid panel reviews and experiments."*
#
# THE CONFOUND, MARKED AS HE ASKED. Codex 5.3 and ChatGPT 5.5 are different
# MODELS, not the same weights under different operating conditions, so a
# difference between these 2 seats cannot be attributed to conditions alone. The
# reason for accepting it: the alternative was 2 identical seats, which measure
# nothing, and a system-prompt injection scheme whose premise runway 0C.59
# retracted on 2026-09-02.
_ALL = [
    ("cx",    "openai/gpt-5.3-codex",          "openrouter"),  # PAID -- Codex, a distinct model
    ("cgpt",  "openai/gpt-5.5",                "openrouter"),  # PAID -- ChatGPT mainline
    ("ge",    "google/gemini-3.1-pro-preview", "openrouter"),  # PAID -- RESTORED 2026-09-20
    ("ds",    "deepseek/deepseek-v4-pro",      "openrouter"),  # PAID -- MOVED OFF
    #   DeepSeek's own API 2026-09-20, keeping the SAME model. Founder: "No model
    #   gets a free pass on tool use ... Including Kimi and Deepseek?" Measured,
    #   and it is the SERVING and not the model: deepseek-v4-pro on DeepSeek's
    #   direct API made a structured tool call in 0 of 8 replies, Wilson
    #   [0.00%, 32.44%]; the identical model through OpenRouter made one in 8 of
    #   8, Wilson [67.56%, 100.00%]. Fisher exact p = 1.554002e-04, scipy and an
    #   mpmath hypergeometric tail agreeing exactly, chi-square with Yates
    #   p = 4.652582e-04.
    #
    #   THE DIRECT API REFUSES TO BE COMPELLED: tool_choice="required" returns
    #   400 "Thinking mode does not support this tool_choice" on both
    #   deepseek-v4-pro and deepseek-flash. Through OpenRouter the same model
    #   honours both "auto" and "required".
    #
    #   WHAT THE SEAT WAS DOING INSTEAD, and it is worse than not logging: asked
    #   to use a tool it either answered from reasoning in LaTeX, or emitted the
    #   literal text `<run_python> ... </run_python>` as its FINAL ANSWER --
    #   unexecuted code presented as a result. That is why the archive shows 0
    #   recorded tool calls across 8 DeepSeek replies. Not a logging hole.
    #
    #   The orchestrator's ModelConfig already carried this as the SECONDARY
    #   route; this promotes it to primary for the panel seat only.
    ("cc2",   "opus",                          "claude_cli"),  # Max, free
    ("fable", "fable",                         "claude_cli"),  # Max, free
    ("kimi",  "kimi-k3",                       "moonshot"),    # PAID -- the founder's
    #   OWN Moonshot credits, NOT OpenRouter. Founder, 2026-09-20: "Why not use
    #   the Kimi K3 credits I already paid for rather than burn more of my
    #   OpenAI credits?" The repository already reached Kimi at
    #   `moonshotai/kimi-k3` through OpenRouter, which is a proven route and the
    #   wrong one: it spends OpenRouter credit on a model whose credits are
    #   already bought. Direct endpoint measured, not assumed -- api.moonshot.ai
    #   authenticates and serves kimi-k3; api.moonshot.cn returns 401.
    #
    #   ITS FINDINGS ARE QUARANTINED, on the founder's instruction, because the
    #   seat is an untested quantity in this harness. See QUARANTINED_SEATS.
    #
    #   IT IS THE ONLY NON-DETERMINISTIC SEAT: kimi-k3 refuses any temperature
    #   but 1, measured as `400 invalid temperature: only 1 is allowed for this
    #   model`, while every other seat runs pinned at 0.0.
]

#: Seats whose findings are held separately rather than mixed into the panel's
#: result. Founder, 2026-09-20, adding Kimi: *"But quarantine its findings
#: specifically, as it is clearly an untested quantity."* Quarantine is not
#: exclusion -- the seat runs, its reply is recorded in full, and its findings
#: are reported -- it means they are not counted as corroboration for anything
#: another seat found, because an untested instrument agreeing with a tested one
#: is not independent evidence until the instrument itself has a track record.
QUARANTINED_SEATS = {"kimi"}

#: RAISED FROM 10 TO 16 on 2026-09-20, after measuring the first round rather
#: than guessing. 3 of the 4 paid seats hit the cap: cx at 10 iterations with
#: `max_iterations_harvested`, ge at 10, ds at 10; only cgpt finished, in 5.
#: And they hit it having executed almost nothing useful, because the seats had
#: no tool that reads a file or runs a script -- cx spent 4 iterations running
#: `pytest_run` against standalone scripts and got `no tests ran` each time.
#:
#: The cap is raised WITH the tool fix, not instead of it. A seat that can read
#: the artefact needs more turns to do real work; a seat that cannot needs none.
#:
#: 16 IS COUNTED, NOT ROUNDED. What this brief asks of a seat: 3 turns to read
#: the specification, 1 to run the reference core, 3 for the package's own check
#: scripts, 5 for the symbolic and z3 checks of the derivations it is asked to
#: falsify, 2 for the appendix and the live gate, and 2 to search the archive for
#: paired repair states. Cost scales worse than linearly because the whole
#: history is re-sent each turn: measured against live OpenRouter pricing, the
#: worst case across the 4 paid seats is 1.64 pounds at 10, 3.56 at 16 and 5.23
#: at 20. 16 buys the work; 20 buys 4 spare turns for 1.67 pounds.
#: ★ RAISED 16 -> 24 ON HIS AUTHORISATION, 2026-10-31, AND THE DATA COULD NOT
#: NAME THE TARGET. Measured over the 30 archived remote-seat replies that
#: record an iteration count: 23 stopped with `max_iterations_harvested` and
#: only 7 finished naturally, so 0.766667 were CUT OFF, Wilson [0.590717,
#: 0.882076]. The demand is RIGHT-CENSORED at whatever the cap was at the time
#: -- 3 observations pile up at the old 10 and 20 at 16, and even 1 of the 7
#: "natural" finishes used all 16 -- so a mean or a max over these numbers
#: measures the CAP and not the demand. A Kaplan-Meier over the same data,
#: treating a natural finish as the event, gives S(16) = 0.750000 and never
#: reaches 0: three quarters of seats would still be working when the cap
#: fires, and the upper tail is unresolved. THEREFORE 24 IS NOT DERIVED FROM
#: THE DATA, and saying otherwise would be the flattering-measure failure this
#: project has recorded repeatedly. It is chosen to buy UNCENSORED
#: OBSERVATIONS at a cost inside his standing approval.
#:
#: WHY THE CLOCK DOES NOT BOUND THIS. `timeout=300` is per HTTP REQUEST, not
#: per dispatch: 1 capped reply elapsed 496.4 s across its 16 round trips, so
#: the total is unbounded by that timeout. The binding constraint is COST, at a
#: median 9.76 s per iteration and 17 of 23 capped replies finishing well
#: inside the per-request clock.
#:
#: COST, AND MY FIRST FIGURE FOR IT WAS WRONG. I initially fitted a straight
#: line through 2 SUPERSEDED anchors (0.99 GBP at 6, about 2.00 at 10) and got
#: 5.54 at 24. This file already carried better ones, measured against live
#: OpenRouter pricing: 1.64 at 10, 3.56 at 16, 5.23 at 20, and it states why
#: the curve bends -- the whole history is re-sent each turn. A quadratic
#: through those 3 points fits them EXACTLY in both NumPy and SymPy, agreeing
#: to 6.4e-15, and is a clean through-origin form:
#:     cost(n) = 0.00975 n^2 + 0.0665 n
#: so the worst case across the 4 paid seats is 3.5600 at 16, 5.2300 at 20,
#: 7.2120 at 24 and 12.1120 at 32. His spend approval of 2026-09-20 was "up to
#: 10 pounds, cheaper better". 24 costs 7.2120, which is inside it. 32 costs
#: 12.1120 and is therefore EXCLUDED BY THE APPROVAL ITSELF rather than by any
#: judgement of mine -- which is the opposite of what my linear fit implied.
#:
#: CONFIRMED BY THE SECONDARY FALSIFIER. NumPy and SymPy are the PRIMARY route
#: here and agree to 6.4e-15. Checked independently in Wolfram Language --
#: `f[n_] := 39/4000 n^2 + 133/2000 n` evaluated over {10, 16, 20, 24, 32} --
#: which returns {1.64, 3.56, 5.23, 7.212, 12.112}: it reproduces all 3
#: committed anchors and agrees with the projections at 24 and 32. Computed with
#: Wolfram Language (attribution required by its terms, and by
#: `bench/wolfram_standard.py`). This is the first Wolfram cross-check in 40
#: work turns, which the FFAFP gate had been reporting as a standing omission.
#:
#: FREE SEATS ARE UNAFFECTED. cc2 and fable dispatch through `call_claude_cli`
#: and never reach the OpenRouter tool loop, so this constant changes nothing
#: until a PAID dispatch is authorised, which is separately gated.
#:
#: Producer: scripts/the_tool_cap_is_censoring_the_seats_2026-10-31.py
PANEL_TOOL_ITERATIONS = 24
# PANEL_ONLY re-dispatches a SUBSET, so a briefing defect that broke 2 seats does
# not cost a second full paid round for the 3 that worked.

#: THE FREE SEATS. Both ride the founder's Max subscription, so a round using only
#: these 2 costs nothing however many turns it takes.
FREE_SEATS = frozenset({"cc2", "fable"})

#: WHY THE DEFAULT CHANGED, and it is the founder's ruling rather than a
#: preference. Verbatim, 2026-09-28: *"There should be no paid dispatches without
#: my express authorisation. You should make sure this is the case going forward.
#: If the answers are useful however we should use them."*
#:
#: THE DEFECT THIS REPLACES. With `PANEL_ONLY` unset this line selected ALL 6
#: seats, 5 of them paid, so the SAFE path required remembering an environment
#: variable and the EXPENSIVE path was the default. On 2026-09-22 that omission
#: dispatched 5 paid seats on a round the founder had asked to be free; they were
#: killed 2m39s in, after the spend had begun. The existing guard
#: `TestNoPaidSeatWasDispatched` detects that AFTERWARDS, which is a receipt and
#: not a brake.
#:
#: WHY A LEDGER RATHER THAN ANOTHER ENVIRONMENT VARIABLE. An env var is something
#: this assistant can set for itself, so a guard resting on one guards nothing it
#: is meant to guard against. The ledger is a COMMITTED file: spending money
#: requires an entry naming the round and quoting the founder's authorisation, so
#: an unauthorised dispatch requires forging his words in a file that appears in
#: `git diff` and in review. The enforcement is auditability, not cleverness, and
#: this comment states the limit plainly rather than implying the guard is
#: unbypassable.
#:
#: NOTHING IS REMOVED. Paid dispatch remains available by exactly the same route
#: it always had, with an authorisation recorded alongside it.
#: THE PATH IS EXTRACTED FROM THE CANONICAL READER, NEVER SPELT AGAIN HERE.
#: THE DEFECT THIS REPLACES, measured 2026-09-28 by execution. This line used to
#: read `_Path(__file__).resolve().parent / "paid_dispatch_authorisations.json"`,
#: a SECOND spelling of a path the reader module already owns -- and the wrong
#: one. `bench/paid_dispatch_authorisations.json` does not exist; the committed
#: ledger is `bench/directives/universal/paid_dispatch_authorisations.json`, so
#: `is_file()` returned False and all 7 authorised rounds were refused. Repointing
#: the path alone did not help either: the real file is a MAPPING with
#: `authorisations[].rounds[]` and `founder_verbatim[]`, and the parser below
#: demanded a flat list, so it answered "not a list of entries" for all 7.
#:
#: WHY DELEGATE RATHER THAN PARSE AGAIN. `bench/paid_dispatch_authorisations.py`
#: is the reader, and its own docstring gives the reason: "The authorisation list
#: is a money constraint; 2 copies that could drift is exactly the shape to
#: avoid." This gate WAS the second copy. It now calls that module, so there is 1
#: parser and 1 path, and a schema change cannot green one while breaking the
#: other. 3 test files already read the ledger through the same module.
import paid_dispatch_authorisations as _paid_ledger  # noqa: E402  (bench is on sys.path, line 27)

#: Bound at import for the callers and messages that reference it. `_ledger_path()`
#: is the LIVE lookup, so the gate and the reader can never disagree about which
#: file is being consulted.
PAID_LEDGER = _paid_ledger.AUTHORISATIONS

#: Minimum length of the founder's own words an entry must carry. An entry that
#: merely names a round authorises nothing.
_MIN_QUOTE_CHARS = 20


def _ledger_path() -> _Path:
    """Where the authorisation ledger lives, asked of the reader every time."""
    return _paid_ledger.AUTHORISATIONS


def _founder_quote(entry: dict) -> str:
    """The founder's own words from a ledger entry, longest first.

    The committed schema records them as `founder_verbatim`, a LIST of his
    quotations. `founder_authorisation` is accepted as a single-string spelling of
    the same field so that no existing entry stops being readable.
    """
    words = entry.get("founder_verbatim") or entry.get("founder_authorisation") or ""
    if isinstance(words, str):
        quotes = [words]
    elif isinstance(words, (list, tuple)):
        quotes = [str(w) for w in words]
    else:
        quotes = []
    quotes = [q.strip() for q in quotes if str(q).strip()]
    return max(quotes, key=len) if quotes else ""


def _paid_is_authorised(round_name: str) -> tuple[bool, str]:
    """Is a paid dispatch authorised for this round? Returns (ok, reason).

    EVERY FAILURE IS A REFUSAL. Missing file, unreadable file, wrong schema,
    unnamed round and an entry without the founder's words all return False. A
    guard that degrades to no guard is the defect this project keeps recording.
    """
    ledger = _ledger_path()
    if not ledger.is_file():
        return False, f"no authorisation ledger at {ledger}"
    try:
        entry = _paid_ledger.authorisation_for(round_name)
    except (ValueError, OSError) as exc:
        return False, f"authorisation ledger unreadable: {exc}"
    except (AttributeError, TypeError) as exc:
        # The reader expects a mapping with an `authorisations` list. Anything
        # else -- a bare list, a string, a number -- lands here and REFUSES
        # rather than raising through into a dispatch.
        return False, (
            f"authorisation ledger is not a mapping with an 'authorisations' "
            f"list ({type(exc).__name__}: {exc})"
        )
    if entry is None:
        return False, f"no ledger entry for round {round_name!r}"
    quote = _founder_quote(entry)
    if len(quote) < _MIN_QUOTE_CHARS:
        return False, (
            f"ledger entry for round {round_name!r} carries no founder "
            f"authorisation quote (at least {_MIN_QUOTE_CHARS} characters required)"
        )
    return True, f"authorised for round {round_name!r}: {quote[:80]}"


def select_models(only: str, round_name: str) -> list[tuple[str, str, str]]:
    """The seats this run may dispatch.

    An empty `only` selects the FREE seats, never the whole panel. A request that
    names a paid seat is refused unless the ledger authorises this round.
    """
    if not only:
        return [m for m in _ALL if m[0] in FREE_SEATS]
    wanted = [w.strip() for w in only.split(",") if w.strip()]
    chosen = [m for m in _ALL if m[0] in wanted]
    paid = [m[0] for m in chosen if m[0] not in FREE_SEATS]
    if not paid:
        return chosen
    ok, reason = _paid_is_authorised(round_name)
    if not ok:
        raise SystemExit(
            f"REFUSED: PANEL_ONLY names paid seat(s) {', '.join(paid)} and {reason}.\n"
            f"  Paid dispatch needs an entry in {_ledger_path()} whose\n"
            f"  'authorisations' list carries an object with this round in its\n"
            f"  'rounds' list and the founder's words in 'founder_verbatim', e.g.\n"
            '    {"authorisations": [{"id": "...", "date": "YYYY-MM-DD",\n'
            '       "rounds": ["<log-dir-name>"],\n'
            '       "founder_verbatim": ["<his words, 20+ characters>"]}]}\n'
            "  This is the founder's ruling of 2026-09-28, not a transport limit."
        )
    print(f"    PAID DISPATCH AUTHORISED -- {reason}")
    return chosen


#: Bound by `main()` once the run directory is known, because the ledger keys on
#: the round name. Kept importable at module level so the 37 callers that read
#: `MODELS` are unaffected when no run is in progress.
#: PAID SEATS DO NOT EXIST AT MODULE LEVEL (panel seat's finding, 2026-09-28,
#: reproduced here by execution). The previous binding honoured `PANEL_ONLY`
#: verbatim, so `PANEL_ONLY=cx,cgpt` plus a bare `import` yielded a MODELS list
#: carrying 2 paid seats that NO ledger check had seen -- `select_models` is only
#: reached through `main()`, so any importer dispatching from module state walked
#: straight past the gate. The ledger can only authorise a ROUND, and at import
#: time no round exists, so at import time no paid seat can be authorised.
#: `main()` rebinds through `select_models` (which can refuse) before any
#: dispatch, so nothing a real run may legitimately do is removed.
MODELS = [m for m in _ALL if m[0] in FREE_SEATS] if not _ONLY else [
    m for m in _ALL if m[0] in _ONLY.split(",") and m[0] in FREE_SEATS
]

# THE PANEL HAS NEVER RUN UNDER THE CDSFL SCHEMA. Measured 2026-09-07: of the 37
# dispatchers that call `call_claude_cli`, **0** call the registry composer, and
# this one carried a 3,015-character hand-written system prompt instead. Meanwhile
# 28 of them load `bench/directives/universal/cdsfl_core_formal.md` -- 28,183
# characters, the formal schema itself, covering constraint classification and
# precedence, the P-pass loop, the proportionality gate, the corroboration model,
# extended P-pass as a DAG, the survival predicate, epistemic marking, and (§10)
# Sufficiency Assessment and Convergence Declaration.
#
# CC1 first reported "8 of 37 compose the schema, Wilson [11.4%, 37.2%]". That was
# a SUBSTRING match on "cdsfl_registry", and those files reference it to load a
# TARGET MODULE, not to compose directives. The true figure is 0 of 37, Wilson
# [0.0%, 9.4%]. `compose()` is the experiment runners' mechanism for per-model
# directive composition; it is not what a review panel needs.
#
# ADDITIVE, STRICTLY. The schema is PREPENDED and every rule below is kept: none
# of "no compelled convergence", the additive standard, the one-shot notice or
# "tools decide, not votes" appears in the formal document (checked: 0 occurrences
# each), and the one-shot rule is what stopped fable returning a holding note.
# Removing any of them to make room would be the subtractive failure the additive
# standard forbids. Cost: the seat prompt goes from ~3.0K to ~31.2K characters,
# about 7,800 tokens, which is the schema doing its job rather than overhead.
from wolfram_standard import panel_clause as _wolfram_clause  # noqa: E402
#: ★ B261, 2026-12-11: THE PANEL WAS THE ONE SURFACE THAT NEVER RECEIVED THE
#: 4-LAYER REVIEW PROTOCOL. `build_interaction_pattern("four_layer")` returns a
#: packet whose constraint class is HARD and whose first line reads "Combined
#: 4-Layer Review Protocol (MANDATORY for this round)" -- and 8 experiment runners
#: already deliver it, while the panel dispatcher did not. Driven before the edit:
#: the SYSTEM assembly contained 0 occurrences of `interaction_pattern`,
#: `four_layer`, `build_interaction_pattern` and `situation`, so every seat was
#: judged against a protocol it had never been shown.
#:
#: ADDITIVE AND NOTHING IS REMOVED: 1880 characters are appended to a prompt the
#: module's own comment already prices at about 31.2K, and no existing clause is
#: touched. It does NOT change when any gate refuses, so the pre-panel rule for
#: live-gate changes does not apply -- the standing goal's panel round comes
#: AFTER the batch.
from cdsfl_registry.composer import build_interaction_pattern as _four_layer  # noqa: E402

_SCHEMA_DOC = _REPO / "bench" / "directives" / "universal" / "cdsfl_core_formal.md"
_SCHEMA = _SCHEMA_DOC.read_text(encoding="utf-8")

SYSTEM = (
    _SCHEMA + "\n\n" +
    _four_layer("four_layer").text + "\n\n" +      #: B261, see the import above
    "You are on a six-seat review panel for CDSFL, a research framework that uses "
    "structured Popperian falsification and a multi-model panel to find defects in "
    "STEM artefacts. Biological component names are ANALOGY ONLY -- module names, "
    "not biology.\n\n"
    "NAME THINGS BY THEIR FORMAL NAME. Use the identifier, function or file as it "
    "appears in the code, the term as docs/GLOSSARY.md defines it, or the standard "
    "software-engineering term for the construct. DO NOT COIN A LABEL. A coined "
    "label reads as project vocabulary to the next reader and is nobody's agreed "
    "term: measured 2026-10-05, one seat's phrase 'release valve' spread from a "
    "single comment to 12 identifier sites and 10 comments while appearing 0 times "
    "in the glossary. If no formal name exists, describe the mechanism in full "
    "rather than naming it, and say that you are doing so.\n\n"
    "CDSFL's founding principle is TOOLS DECIDE, NOT VOTES. A finding is confirmed "
    "when a tool independently re-executes a falsifier, never by model agreement. "
    "Hold yourself to it: prefer a claim you can check to one that sounds right. "
    "Where you assert a mathematical result, DERIVE it.\n\n"
    "NO COMPELLED CONVERGENCE. Return YOUR verdict and YOUR strongest falsification. "
    "Do not attempt to agree with the other seats. Disagreement is preserved as "
    "information.\n\n"
    # ★ THE DISAGREEMENT SECTION REACHES EVERY SEAT BY CONSTRUCTION (2026-11-30).
    # The sentence above states the POLICY -- disagreement is preserved -- and
    # never asked a seat to WRITE a labelled section. Section P5 is measured over
    # the archive by `carries_disagreement`, which requires a SECTION about
    # disagreeing with a non-empty body, and the only place that was ever asked
    # for was each round's HAND-WRITTEN BRIEF.
    #
    # MEASURED 2026-11-30: 274 of 283 archived replies carry one, and the 9 that
    # do not are spread over 6 rounds between 2026-11-22 and 2026-11-26 whose
    # briefs mention disagreement only 1 to 3 times in passing. Those 9 replies
    # run from 1,130 to 34,472 characters, so the seats were not silent -- they
    # were never asked for the section. Every one is recorded with its cause in
    # `bench/directives/universal/section_p_shortfalls.json`.
    #
    # This is the same argument the founder made on 2026-10-02 about the 3
    # formal standards: "These principles should be mechanically written into
    # all panel dispatches and not just this single dispatch." There is 1 brief
    # builder PER ROUND, so a requirement placed in a builder reaches exactly 1
    # round; a requirement placed here reaches all of them.
    "AND SAY WHERE YOU DISAGREE, UNDER THAT HEADING. Your reply must carry a "
    "section headed WHERE I DISAGREE, naming what you disagree with -- another "
    "seat, CC1's analysis, the brief's own framing, or the measurement -- and "
    "why. If you genuinely disagree with nothing, say what would have changed "
    "your verdict instead; an empty section, or one reading \"none\", is not a "
    "disagreement and is recorded as a shortfall.\n\n"
    "You are expected to declare the reasoning SOUND where it is. This panel is not "
    "scored on finding faults, and a clean verdict backed by derivation is as useful "
    "as a refutation.\n\n"
    "Do not pad. Every word is read."
    # THE ADDITIVE STANDARD REACHES EVERY SEAT BY CONSTRUCTION (2026-09-07).
    # It had been pasted into ONE brief, on 2026-08-31, and into no standing
    # file and no system prompt -- so the rule governing whether work is
    # additive was itself an addition wired to nothing. Here it cannot be
    # omitted by whoever writes the next brief.
    "\n\n" "THE ADDITIVE STANDARD (founder, standing). Work is additive: it adds to the reliability, functionality, accuracy, robustness and stated aims of the project. NEVER disable or remove a feature -- removal ONLY when something better renders it redundant, and 'better' means a COMMITTED MEASUREMENT showing the replacement dominates on a named property. A judgement that something is better is not evidence that it is. Symmetrically: an addition that nothing reaches is not additive either -- every new flag, gate or entry point must be wired to a caller and executed by a test. Measured over this project's own record since 2026-08-01: 11 confirmed defects were additions that did nothing, and 0 were removals of something needed."

    # SIMPLEST SUFFICIENT AND COMPOSABILITY, added 2026-10-02 on the founder's
    # instruction, and his instruction was that they go in the DISPATCHER rather
    # than in one brief: "These principles should be mechanically written into
    # all panel dispatches and not just this single dispatch." Measured when he
    # asked: "additive" appeared 7 times in this file and "simplest sufficient"
    # and "composab" 0 times each, so 2 of the 3 standards reached no seat.
    # Guarded by bench/tests/test_panel_carries_the_three_standards_2026-10-02.py.
    "\n\n" "THE SIMPLEST SUFFICIENT SOLUTION (founder, standing). Default to the simplest solution that is SUFFICIENT -- sufficient meaning it actually discharges the requirement, not that it is small. The exception is prose, graphics and UX, where richer expression may be what serves the task. A fix that is more elaborate than the problem requires is not a better fix; it is more surface to go wrong, and this project has shipped additions nothing reached 11 times."
    "\n\n" "COMPOSABILITY, AND IT IS NOT 'BOTH FIXES CAN COEXIST' (founder, verbatim, 2026-10-02). \"Composability doesn't mean composing two solutions just because they can be composed. It means this principle should be applied where two composed solutions demonstrably provide a better, more robust and/or more efficient solution than either fix in isolation. Where a single fix out performs a composed one, that fix should continue to be preferred. In all cases any fix should also take the first two conditions fully into consideration also.\" So: compose ONLY on a demonstrated advantage over each fix alone, and the demonstration is a measurement, not a judgement. If one fix alone performs as well, prefer it. And a composed fix must still satisfy the additive standard and the simplest-sufficient standard -- it does not get an exemption from either by virtue of being a synthesis."
    # THE SEAT GETS ONE TURN (2026-09-07). Diagnosed after fable spent 647 s,
    # made 0 tool calls, and returned "I'll hold until the completion
    # notification" -- a reply only reachable in a multi-turn session.
    # `claude -p` is one-shot: the turn that ends IS the answer. Nothing we
    # sent corrected that belief, because the prompt never said so.
    "\n\n"
    "THIS IS A ONE-SHOT DISPATCH. You will NOT be re-invoked and there is no "
    "later turn. Do not end your turn waiting for a background task or a "
    "notification: whatever you have written when the turn ends IS your answer. "
    "Do not start the full test suite -- it takes over 8 minutes and you will "
    "lose the budget waiting. Run targeted tests instead. If you run short of "
    "time, WRITE YOUR FINDINGS SO FAR. A partial answer carrying evidence is "
    "worth everything; a holding note is worth nothing."
    # THE WOLFRAM STANDARD REACHES EVERY SEAT BY CONSTRUCTION (Question 11,
    # 2026-09-17). Seats run with `--setting-sources ""`, so .claude/CLAUDE.md,
    # where the standard lived, never reached them: the audit read this SYSTEM
    # at 29,924 characters and found "wolfram", "Out[" and "UNVERIFIED" 0 times.
    # The words follow the POLICY the launcher applies -- under the default
    # `serial` the seat is told to use Wolfram as the second falsifier and given
    # a queuing gate; under `deny` it is told not to, and given a refusing one.
    # A seat is never told one thing while the launcher does another.
    "\n\n" + _wolfram_clause()

    # ★ EVERY SEAT TRIAGES ITS OWN FINDINGS. Founder instruction 2026-11-26,
    # and it begins as a QUESTION he asked with a question mark: *"the models in
    # the panel review and our experiments should be able to accurately generate
    # their own severity rating (as you claimed they already do?)"*
    #
    # MEASURED BEFORE THIS CLAUSE EXISTED, and the answer was NO. The output
    # contract of the 2026-11-26 batch brief had 6 numbered fields and not 1 was
    # a severity; both brief builders contained the string "severity" exactly
    # once each, and in both cases it was a comment naming a different brief's
    # FILENAME. So no seat had ever been asked. Severity reached the ticket store
    # on 198 of 3726 tickets = 0.053140, and every one of those was stamped by
    # CC1 after reading a reply, never by the seat that found the defect.
    #
    # IT GOES IN THE DISPATCHER, not in a brief, for the reason his 2026-10-02
    # instruction already gave about the 3 standards: 1 brief builder exists PER
    # ROUND, hand-authored, so a requirement placed in a builder reaches exactly
    # 1 round. Here it cannot be omitted by whoever writes the next brief.
    #
    # THE FORMAT IS A LITERAL MARKER WITH NAMED FIELDS, not a shape to be
    # recognised. A parser that infers severity from a seat's prose is a text
    # classifier over a living record, which this project measured on 2026-11-23
    # as wrong on 3 of 22 items in BOTH directions.
    + "\n\n"
    "TRIAGE EVERY FINDING YOU RETURN, in your own judgement, using the exact "
    "line format below -- 1 line per finding, at the END of your reply, after "
    "your prose. The fields are read by a parser that matches the literal "
    "marker and the named keys; it does NOT read your prose, so a finding with "
    "no TRIAGE line arrives untriaged and someone else has to guess at it.\n"
    "  TRIAGE | <short title> | severity=CRITICAL|NON_CRITICAL | "
    "escalate=NONE|SAFETY|LEGAL_ETHICAL|IRREDUCIBLE|SPEC_OR_PERFORMANCE|FUNDAMENTAL "
    "| why=<at least 12 characters>\n"
    "SEVERITY is HOW MUCH IT MATTERS and has 2 values with no middle: CRITICAL "
    "or NON_CRITICAL. There is deliberately no third value, because the ABSENCE "
    "of a triage line already carries the 'not yet judged' meaning a middle "
    "value would compete with. Judge it on consequence if the defect were left "
    "in place, not on how hard it was to find.\n"
    "ESCALATE names WHOSE DECISION IT IS, and the default is NONE. NONE means "
    "the assistant settles it without the founder, which is what the founder "
    "asked for: his words, 2026-11-26, are that the work landing on his desk "
    "should be MINIMAL. Use a category other than NONE only where 1 of these 5 "
    "genuinely applies: SAFETY, a negative impact on core system safety; "
    "SPEC_OR_PERFORMANCE, a negative impact on the system's performance or its "
    "core objectives and specification; LEGAL_ETHICAL, a legal or ethical "
    "issue; IRREDUCIBLE, genuinely computationally irreducible -- no tool, "
    "script or derivation could settle it; FUNDAMENTAL, a fundamental change in "
    "how CDSFL works as a whole. A hard or contested judgement is NOT one of "
    "the 5 and is not grounds to escalate: difficulty is the panel's job. If "
    "you are unsure, write NONE and say in your prose why you hesitated."
)


def dispatch(name, model_id, route):
    # SET THE SANDBOX CWD ON *THIS* THREAD (2026-09-06). `_PANEL_CWD_TLS` is a
    # `threading.local()`, and this function runs inside a ThreadPoolExecutor, so a
    # value set on the main thread is invisible here -- each worker reads its own,
    # which is None. Proven: main sees the path, both pool workers see None.
    #
    # That is why the first attempt at founder ruling 35's second half FAILED
    # SILENTLY: main logged "seats confined to a copy", every worker passed
    # cwd=None, and the seats ran in the live repository. cc2 caught it by running
    # `pwd`, and fable had already written a file into the canonical tree.
    _seat_cwd = confine_this_thread(name)
    """EVERY SEAT GETS TOOLS. Founder ruling 2026-09-05: "Tool use is at the core
    of what CDSFL is."

    The first dispatch of this panel used the tool-FREE OpenRouter and DeepSeek
    paths, so 3 of 5 seats could only reason. That inverts the founding principle
    -- a seat that cannot execute cannot decide by execution, and the panel
    degenerates toward exactly the model agreement CDSFL exists to reject.

    `bench/openrouter_tools.py` was built for precisely this (Exp 40 item 1E.11)
    and its own docstring says so: the non-Anthropic seats "have no tool execution
    unless the host wires structured function-calling". It was built and not used.

    Tools offered: sympy_verify, z3_verify, pytest_run, ruff_check, mypy_check.
    Every tool call made by a `claude_cli` or `openrouter` seat is recorded in
    the seat's JSON, so the claim "this panel used tools" is checkable rather
    than asserted. The `deepseek` branch is the remaining gap: it is passed
    TOOL_SPECS but returns only text, so its n_tool_calls is still structurally
    0 and must be read as "not recorded", never as "ran nothing".
    """
    t0 = time.time()
    tool_log = []
    try:
        if route == "claude_cli":
            # 900s, NOT the 300s default. THE PROJECT ALREADY LEARNED THIS AND I
            # DID NOT CARRY IT ACROSS. experiment_11_orchestrator.py:136 sets
            # `timeout=900,  # WP4a: 300->900s to prevent CC2 timeout cascade`
            # for exactly this seat. This dispatcher took the function default
            # instead, so on 2026-09-06 the cc2 seat failed 3 attempts at 300s
            # each -- 900s of wall clock producing nothing -- on a brief that
            # fable completed in 237s. The seat did not fail on merit; it ran out
            # of clock while executing the tool work the brief demanded, and the
            # seat that was asked to DEFEND the proposal was the one lost.
            # 1800s, raised from 900 on 2026-09-07: BOTH seats hit the 900 s wall
            # with 0 chars on a brief that asked them to run archive-scanning
            # work. The clock, not the task, was the binding constraint.
            #
            # 1800s RETAINED. A raise to 3600 was made and REVERTED within the
            # hour on 2026-10-06, and the reversal is recorded because the
            # reasoning that produced it was wrong in an instructive way.
            #
            # WHAT WAS CLAIMED: that the 1800 s clock was the binding constraint on
            # the cc2 seat, inferred from a timed-out attempt that had made 88 tool
            # calls at a measured 20.455 s per call while still working.
            #
            # WHAT REFUTED IT, the same night: the identical brief then completed in
            # 1020.0 s with 2581 words, having made 49 tool calls at 20.816 s per
            # call. 49 calls is what the brief actually needs, and 1800 s leaves 76%
            # headroom over the 1020 s it took. The clock was never binding.
            #
            # WHAT WAS ACTUALLY HAPPENING, and it is a diagnostic signature worth
            # keeping. The per-call RATE was stable across all 3 attempts -- 20.455
            # and 20.816 s per call -- so the seat was never slowed down. The call
            # COUNT changed: 88 and still unfinished during the founder's reported
            # network outages at about 04:22 and 05:03, against 49 to a complete
            # answer once the link was stable. A seat on a degraded route keeps
            # issuing tool calls at its normal speed and never converges, because
            # the calls themselves are failing and being retried. fable, for
            # comparison, answered in 751.2 s with 50 calls at 15.024 s per call.
            #
            # SO A LONGER TIMEOUT IS THE WRONG LEVER AND WOULD HAVE MADE IT WORSE:
            # it lets a degraded round churn for an hour instead of 30 minutes. The
            # remedy for a dead or degraded route is to detect it BEFORE the brief
            # is sent -- `_refuse_if_a_seat_is_not_alive`, which established the
            # route in 5.91 s -- and to re-dispatch when it recovers, which
            # `scripts/panel_round_watchdog_2026-10-06.py` does.
            #
            # THE CONTENTION HYPOTHESIS BELOW IS NOT REFUTED EITHER, and the earlier
            # version of this comment wrongly said it was. Those 2 failures happened
            # while the seats were serialised, but they also happened during network
            # outages, so they are not a clean test of contention. The block below
            # still correctly describes itself as uninterventional.
            # THE SUBSTANCE TEST WAS BUILT AND NEVER PASSED HERE.
            # accept_reply_or_work (experiment_11_orchestrator.py:781) exists for
            # exactly this and takes the sandbox path: it accepts a SHORT reply
            # only when real work sits beside it, and rejects a holding note.
            # Without it a 168-character "I'll hold until..." was recorded as
            # ok=True and counted as a seat that answered. max_retries=2 bounds
            # the cost.
            # THE TOOL-CALL COUNTER WAS 0 BY CONSTRUCTION, NOT BY MEASUREMENT.
            # 2026-09-07. `tool_log` is initialised empty and, on this branch,
            # was never assigned again -- only the `openrouter` branch below
            # ever set it. So `n_tool_calls` read 0 for cc2 and fable on every
            # panel ever run here, however much work the seats actually did,
            # while the docstring above promised the opposite: "Every tool call
            # made by every seat is recorded in the seat's JSON, so the claim
            # 'this panel used tools' is itself checkable rather than asserted."
            # It was not checkable. It was 0 with no way to be anything else.
            #
            # Concretely, fable.json of 2026-09-06 23:01 carries n_tool_calls 0
            # beside a reply quoting verbatim `pwd` output and a real sandbox
            # path -- unreadable as either proof or fabrication, because the
            # only field that could tell them apart was hard-wired to 0.
            #
            # BUILT AND UNWIRED, again, and this file NAMES that shape 40 lines
            # below about `set_panel_cwd`: "carried this at HIGH ... describing
            # the confinement half as unbuilt when in fact it was built and
            # unwired -- the project's most repeated failure shape." The sibling
            # mechanism, in the same file, had the same defect at the same time.
            #
            # `set_tool_log_sink` (experiment_11_orchestrator.py:331) is thread-
            # local, which is what makes it safe under the ThreadPoolExecutor
            # below, and setting it also switches the CLI from --output-format
            # text to stream-json, which is the ONLY format carrying tool_use
            # blocks. Pattern copied from confer_panel_2026-08-28.py:173, the 1
            # of 37 dispatchers that had it right.
            _sink = _logs_dir() / f"{name}.tools.json"
            # A STALE SINK WOULD BE READ AS THIS RUN'S (cc2, 2026-09-07). Two
            # dispatches into the same LOGS directory -- exactly what a
            # PANEL_ONLY re-dispatch does -- would otherwise report the earlier
            # run's tool calls as belonging to this one.
            _sink.unlink(missing_ok=True)
            set_tool_log_sink(str(_sink))
            try:
                resp = call_claude_cli(
                    model_id, SYSTEM, PROMPT,
                    timeout=_seat_timeout_seconds(), max_retries=2,
                    #: ★ MAX REASONING EFFORT ON EVERY FREE SEAT, HIS INSTRUCTION
                    #: 2026-12-13: their default is MEDIUM and he requires max for
                    #: all upcoming and future panel runs. Overridable for a
                    #: deliberate comparison, never silently: `PANEL_EFFORT`.
                    #: Set HERE rather than in `call_claude_cli`'s default because
                    #: that function has 54 callers, 2 of them experiment runners,
                    #: and raising their effort would confound a run rather than
                    #: improve it.
                    effort=(_os.environ.get("PANEL_EFFORT") or "max").strip().lower(),
                    accept=accept_reply_or_work(_seat_cwd or str(_REPO)),
                    # RULING (j): a retry gets a tree of its own, never the one
                    # the timed-out attempt was halfway through editing.
                    on_attempt=lambda n, _s=name: fresh_sandbox_for_attempt(_s, n),
                )  # native Bash
            finally:
                set_tool_log_sink(None)
            # Read the sink BACK into the seat record. The reference dispatcher
            # leaves it in a side file, which keeps n_tool_calls wrong in the
            # record a reader actually opens.
            if _sink.is_file():
                try:
                    tool_log = json.loads(_sink.read_text(encoding="utf-8")).get("calls", [])
                except (OSError, ValueError) as _e:  # noqa: BLE001
                    print(f"  [{name}] tool log unreadable: {_e}", flush=True)
        elif route in ("deepseek", "moonshot"):
            # NO SEAT IS INVISIBLE (founder, 2026-09-20: "No model gets a free
            # pass on tool use"). Both direct-API routes return TEXT, so before
            # today their tool calls had nowhere to go: the archive shows
            # DeepSeek at 0 recorded calls across 8 replies while the OpenRouter
            # seats recorded 5 of 9 and 5 of 7. `record` is passed here and read
            # straight into `tool_log`, so these seats count toward the Section P
            # condition P3 on the same footing as every other route.
            _calls: list = []
            _fn = call_deepseek if route == "deepseek" else call_moonshot
            # KIMI NEEDS LONGER THAN THE 300 s DEFAULT. Round 1 of this review
            # lost the seat entirely to `APITimeoutError: Request timed out`
            # after 904.5 s with 0 tool calls, on a brief of about 2,900 tokens
            # with a 16-iteration tool budget. The short probe that verified the
            # route used a 1-line question and answered in seconds, so it
            # measured the route and not the workload -- which is exactly the
            # gap between "the seat works" and "the seat can do this job".
            _timeout = 1500 if route == "moonshot" else 300
            resp = _fn(model_id, SYSTEM, PROMPT, tools=TOOL_SPECS,
                       record=_calls, timeout=_timeout,
                       max_tool_iters=PANEL_TOOL_ITERATIONS)
            tool_log = _calls
        else:
            # TOOL BUDGET RAISED AT THE CALL SITE, not in the shared default
            # (founder's spend approval, 2026-09-20: up to 10 pounds, cheaper
            # better). MAX_TOOL_ITERATIONS is 6 and every other caller keeps it.
            # A round-trip can carry SEVERAL tool calls, so 6 is less tight than
            # it reads -- but this brief asks a seat to run 4 separate check
            # scripts and verify a collapse both symbolically and numerically,
            # and a seat that runs out mid-verification returns an UNCHECKED it
            # could have answered. Estimated worst case at 10: about 2 pounds
            # for the round, against 0.99 at 6.
            r = call_openrouter_with_tools(model_id, SYSTEM, PROMPT,
                                           tools=TOOL_SPECS, max_tokens=32768,
                                           timeout=300, max_iterations=PANEL_TOOL_ITERATIONS)
            resp = r.get("final_text", "")
            tool_log = r.get("tool_calls", [])
            # WHY THE SEAT RECORD CARRIES THIS (audit finding, 2026-09-20).
            # The tool budget was raised from 6 to 10 iterations the same night,
            # and the comment justifying it named the risk exactly: "a seat that
            # runs out mid-verification returns an UNCHECKED it could have
            # answered". `call_openrouter_with_tools` RETURNS the field that
            # answers whether that happened, and it was being discarded -- so a
            # seat cut off at the cap was recorded identically to one that
            # finished, and the raise could never be evaluated.
            stopped_reason = r.get("stopped_reason")
            tool_iterations = r.get("iterations")
        ok = bool(resp and resp.strip())
        out = {"model": name, "route": route, "ok": ok, "chars": len(resp or ""),
               "tool_calls": tool_log, "n_tool_calls": len(tool_log),
               "stopped_reason": locals().get("stopped_reason"),
               "tool_iterations": locals().get("tool_iterations"),
               "elapsed_s": round(time.time() - t0, 1), "response": resp or "",
               # ABSOLUTE, not just a duration. `elapsed_s` cannot
               # answer his completion-barrier question: 2 seats with
               # equal durations may finish 20 s apart under the
               # stagger, and it is the GAP that the round waits out.
               "t_start_epoch": t0, "t_end_epoch": time.time(),
               # RULING (j): "recording the attempt number in the reply". A
               # reader can now tell which tree a verdict was measured in.
               "attempts": list(_SEAT_ATTEMPTS.get(name, []))}
    except Exception as e:  # noqa: BLE001
        # READ THE SINK ON THE FAILURE PATH TOO (cc2, 2026-09-08, SS-2b).
        # The previous fix kept the counter KEYS here but not the counter VALUE.
        # `tool_log` is only assigned after `call_claude_cli` RETURNS, so when it
        # raises -- a timeout, every attempt rejected, a vanished cwd -- this arm
        # reported n_tool_calls=0 while the sink on disk held the real count.
        # Measured by the seat that found it: "RESULT C all-attempts-rejected:
        # ok=False n_tool_calls=0 (sink on disk says 13)".
        #
        # That is the counter reading 0 EXACTLY WHEN A SEAT FAILS, which is the
        # case this panel actually hit on 2026-09-06 and again on 2026-09-07 --
        # so the original "0 by construction" defect survived, in the one branch
        # where the evidence matters most, inside the commit that repaired it.
        if not tool_log:
            try:
                _s = _logs_dir() / f"{name}.tools.json"
                if _s.is_file():
                    tool_log = json.loads(_s.read_text(encoding="utf-8")).get("calls", [])
            except (OSError, ValueError):
                pass
        out = {"model": name, "route": route, "ok": False,
               "error": f"{type(e).__name__}: {e}",
               "tool_calls": tool_log, "n_tool_calls": len(tool_log),
               "elapsed_s": round(time.time() - t0, 1), "response": "",
               # ON THE FAILURE PATH TOO. A seat that times out is
               # precisely the one that sets the barrier, so omitting
               # it here would blind the measurement to its own worst
               # case -- the same defect shape as the tool counter
               # that read 0 exactly when a seat failed.
               "t_start_epoch": t0, "t_end_epoch": time.time(),
               "attempts": list(_SEAT_ATTEMPTS.get(name, []))}
    _reply_path = _logs_dir() / f"{name}.json"
    # EVERY ATTEMPT IS KEPT, not just the one that happened to succeed.
    _preserve_prior_attempt(_reply_path)
    _preserve_prior_attempt(_logs_dir() / f"{name}.tools.json")
    _reply_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    # A seat that hit the cap says so ON THE CONSOLE LINE, not only in the
    # JSON, because the console line is what an operator reads during a round.
    _stopped = out.get("stopped_reason")
    _cut = f" STOPPED={_stopped}" if _stopped and _stopped != "finish" else ""
    print(f"  [{name}] ok={out['ok']} chars={out.get('chars', 0)} "
          f"tools={out.get('n_tool_calls', 'native')} {out['elapsed_s']}s{_cut}"
          + (f" ERR={out.get('error')}" if not out["ok"] else ""), flush=True)
    return out


def _validate_brief_or_refuse() -> None:
    """Refuse a brief that does not meet the format, BEFORE any seat is paid.

    MOVED INSIDE main() 2026-09-09, within an hour of being written at module
    level, because the full suite went red at 4 tests. Two test files IMPORT this
    module to read its real `SYSTEM` string -- executing it rather than grepping
    it, which is the project's own rule -- and stage a stub BRIEF.md purely to get
    past the file-exists check. They never dispatch. A validation running at
    import punished INSPECTION, which is not the thing that costs money.

    The guard belongs at the point of spend. main() is the only path to a paid
    seat, so this is both the correct place and the one that leaves the tests
    honest: neither was edited to accommodate it.

    4 of the 6 seats are PAID since 2026-09-20 (cx, cgpt, ge, ds; cc2 and fable
    run on the Max subscription), and the record holds a case where a briefing
    defect broke 2 seats and forced a re-dispatch. Measured when this was wired: all 49
    archived briefs would be refused, failing 1 to 7 of the checks, mean 2.4 --
    the spread being what shows the rule discriminates rather than rejecting
    uniformly.
    """
    sys.path.insert(0, str(_REPO / "scripts"))
    try:
        from panel_brief_validate import validate as _validate
        from panel_brief_validate import check_declared_figures as _figures
    except Exception as exc:
        print(f"panel: brief validator unavailable ({exc}); refusing rather than "
              f"dispatching unchecked", file=sys.stderr)
        raise SystemExit(2)
    problems = _validate(PROMPT)
    # DECLARED FIGURES ARE RE-EXECUTED BEFORE DISPATCH (2026-09-10). The
    # round-4 brief said gamma was 0.451 when it was 0.415413, crossing a
    # GAMMA_BANDS boundary, and both seats spent part of their round on it.
    # The 7 shape checks cannot see a wrong number; this can.
    problems += _figures(PROMPT)
    if not problems:
        return
    if os.environ.get("PANEL_BRIEF_UNCHECKED"):
        print(f"panel: brief has {len(problems)} unmet check(s), dispatching anyway "
              f"because PANEL_BRIEF_UNCHECKED is set", file=sys.stderr)
        return
    #: ★ THE SEAT COUNTS ARE READ FROM THE LIVE ROSTER, NOT TYPED. Until
    #: 2026-11-30 this line printed the literal "3 of the 5 seats are paid" on
    #: EVERY refusal, whatever the round's roster was. A free 2-seat round
    #: refused on a brief defect was told 3 of its seats were paid, and the
    #: reader went looking for a seat-constraint mechanism that was already
    #: working correctly. A typed number inside a live message is a stored
    #: verdict outvoting a live predicate, and the cost here was paid in
    #: attention rather than in money.
    #:
    #: `MODELS` is rebound by `main()` through `select_models` before any
    #: dispatch, so by the time this runs it IS the round's roster.
    _roster = list(MODELS)
    _paid_here = [n for n, _m, _r in _roster if n not in FREE_SEATS]
    _seats = (f"{len(_paid_here)} of this round's {len(_roster)} seat(s) "
              f"{'is' if len(_paid_here) == 1 else 'are'} paid"
              + (f" ({', '.join(_paid_here)})" if _paid_here else
                 ", so nothing is spent on the re-dispatch"))
    print(f"panel: REFUSED — {BRIEF} fails {len(problems)} required check(s); "
          f"{_seats}:", file=sys.stderr)
    for p in problems:
        print(f"  - {p}", file=sys.stderr)
    print("  format: bench/directives/universal/panel_brief_template.md", file=sys.stderr)
    print("  to dispatch anyway, deliberately: PANEL_BRIEF_UNCHECKED=1", file=sys.stderr)
    raise SystemExit(2)


def _refuse_if_the_suite_state_is_unknown() -> None:
    """Refuse to spend money against a harness whose last suite run was RED.

    FOUNDER, 2026-09-20, approving this as item 2 of 3: the launchers should
    check the suite record before dispatching.

    THE CASE FOR IT IS THIS PROJECT'S OWN RECORD. On 2026-09-05 a panel round
    ran with 16 of 17 tool calls erroring, and the errors were read as results.
    On 2026-09-10 a round-4 brief carried a gamma figure that was wrong in its
    3rd decimal and 2 seats spent part of their round on it. Both were paid.
    A suite that is RED is the cheapest available warning that the harness the
    seats are about to reason over does not currently do what it says.

    STALENESS IS A WARNING, NOT A REFUSAL, and the distinction matters. Every
    commit makes the record 1 commit older, so refusing on staleness would
    refuse almost every dispatch and be switched off within a week. A RED
    record, by contrast, is a positive statement that something is broken.
    A MISSING record is neither red nor green; it is unknown, and unknown is
    not a licence to spend, so it refuses.

    Override, deliberately and visibly: PANEL_SUITE_UNCHECKED=1.
    """
    sys.path.insert(0, str(_REPO / "scripts"))
    paid_n = len([m for m in MODELS if m[2] != "claude_cli"])
    try:
        import suite_record
    except Exception as exc:                                       # noqa: BLE001
        print(f"panel: the suite gate is unavailable ({type(exc).__name__}: {exc}); "
              f"refusing rather than dispatching {paid_n} paid seats unchecked",
              file=sys.stderr)
        raise SystemExit(2)
    suite_record.gate(spend=f"panel ({paid_n} of {len(MODELS)} seats paid)",
                      override_env="PANEL_SUITE_UNCHECKED", paid_seats=paid_n)


def panel_stale_ok(environ=None) -> bool:
    """True only when PANEL_STALE_OK carries a value that is not falsy.

    Read as `bool(strip())` until 2026-12-06, so `PANEL_STALE_OK=0` overrode the
    C1 refusal (frx:9c6575cb000e). A function and not an inline expression so a
    test can drive the values.
    """
    import os as _os_
    env = _os_.environ if environ is None else environ
    return (env.get("PANEL_STALE_OK", "").strip().lower()
            not in ("", "0", "00", "false", "no", "off", "none"))


def _load_aliveness():
    """Load the dated aliveness module. importlib because the filename carries a date."""
    import importlib.util, sys as _sys
    _p = Path(__file__).resolve().parent / "seat_aliveness_2026-10-06.py"
    spec = importlib.util.spec_from_file_location("cdsfl_seat_aliveness", _p)
    m = importlib.util.module_from_spec(spec)
    _sys.modules["cdsfl_seat_aliveness"] = m   # dataclasses need this registered
    spec.loader.exec_module(m)
    return m


def _probe_caller(model_id, route, prompt, timeout):
    """A 0-argument caller for 1 seat, over the SAME route the round will use.

    Reusing the dispatcher's own call functions is the point: a probe that took a
    different path would establish the liveness of something other than the route
    about to carry the brief.
    """
    room = _load_aliveness().ROOM_TOKENS          # a model that thinks first needs room for that too

    def _call() -> str:
        if route == "claude_cli":
            return call_claude_cli(model_id=model_id, system_prompt=None,
                                   user_prompt=prompt, max_tokens=room,
                                   timeout=timeout, max_retries=1)
        if route in ("deepseek", "moonshot"):
            _fn = call_deepseek if route == "deepseek" else call_moonshot
            return _fn(model_id, None, prompt, max_tokens=room, timeout=timeout,
                       max_retries=1)
        return call_openrouter(model_id, None, prompt, max_tokens=room,
                               timeout=timeout, max_retries=1)
    return _call


def _rounds_owing_a_joint_round() -> list:
    """Rounds with 2+ landed replies, not joint themselves, with no joint partner.

    DERIVED rather than declared, so the check cannot be defeated by forgetting to
    write an entry -- which is the failure it exists to prevent. A round's own
    `topology.json` is believed first where it exists; before that file existed
    the only available signal is the round NAME, so the result is an UPPER bound
    on the omission and is documented as one in the producer.
    """
    # ★ THE DEBT BINDS FROM THE DATE THE RULING CREATED IT, 2026-10-06.
    #
    # Derived over the WHOLE archive this returns 80 rounds going back to August,
    # and refusing today's work because of an August round is not a control -- it
    # is a control that guarantees its own override, which is worse than none.
    # The founder's ruling is what created the obligation
    # (*"it should be built into all confer round machinery going forward"*), so
    # "going forward" is read literally and dated. The historical rate is not
    # hidden by this: 15 of 99 paired, 0.151515, Wilson [0.094023, 0.235041], is
    # measured and reported by
    # `scripts/the_joint_round_was_almost_never_run_2026-10-08.py` over the full
    # archive. What binds is the forward half.
    RULING_DATE = "2026-10-06"
    import re as _re

    def _dated_on_or_after(name):
        m = _re.search(r"(20\d\d-\d\d-\d\d)", name)
        if not m:
            m2 = _re.search(r"(20\d\d)(\d\d)(\d\d)T", name)
            if not m2:
                return False      # undated rounds are all pre-ruling in this archive
            return f"{m2.group(1)}-{m2.group(2)}-{m2.group(3)}" >= RULING_DATE
        return m.group(1) >= RULING_DATE

    markers = ("joint", "star", "_r2", "round2")
    logs = _REPO / "bench" / "logs"
    if not logs.is_dir():
        return []
    seats = ("cc2", "fable", "cx", "ge", "cgpt", "ds", "kimi")
    rounds, declared_joint_of = {}, set()
    for d in sorted(logs.iterdir()):
        if not d.is_dir() or not (d / "BRIEF.md").is_file():
            continue
        landed = []
        for n in seats:
            f = d / f"{n}.json"
            if not f.is_file():
                continue
            try:
                j = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            if isinstance(j, dict) and j.get("ok") and (j.get("chars") or 0) > 0:
                landed.append(n)
        kind = None
        t = d / "topology.json"
        if t.is_file():
            try:
                rec = json.loads(t.read_text(encoding="utf-8"))
                kind = rec.get("kind")
                # ★ A DECLARATION DISCHARGES NOTHING UNTIL THE ROUND ANSWERS.
                # MEASURED 2026-10-14: `topology.json` is written AT DISPATCH,
                # before any seat replies, so a round killed 30 s after launch
                # discharged its parent for ever. CC1's own joint round for
                # `his_rulings_2026-10-13` was killed with 0 replies and the
                # parent left the owed set. Producer:
                # `scripts/the_joint_debt_is_discharged_by_a_directory_2026-10-14.py`.
                if len(landed) >= 2:
                    declared_joint_of.update(rec.get("joint_of") or [])
            except Exception:
                pass
        rounds[d.name] = (landed, kind)
    out = []
    names = list(rounds)
    for name, (landed, kind) in rounds.items():
        if len(landed) < 2:
            continue
        if kind == "joint" or any(m in name for m in markers):
            continue
        if name in declared_joint_of:
            continue
        stem = name.replace("_blind", "").replace("blind_", "").split("_2026")[0][:18]
        # ★ AND NEITHER DOES A DIRECTORY NAME. Same measurement: a sibling whose
        # name carries a marker and this round's stem discharged the debt while
        # holding 0 replies. The registry's own rule says the debt is discharged
        # "by running the joint round" -- so the partner must have REPLIES.
        if any(o != name and any(m in o for m in markers) and stem in o
               and len(rounds[o][0]) >= 2
               for o in names):
            continue
        if not _dated_on_or_after(name):
            continue
        out.append(name)
    return sorted(out)


def _refuse_if_a_joint_round_is_owed() -> int:
    """No NEW blind round while an earlier blind round still owes its joint half.

    THE DEFICIENCY, found by the founder on 2026-10-08: *"you don't seem to have
    been running recent panels under star topology, blind run first?"* Measured by
    `scripts/the_joint_round_was_almost_never_run_2026-10-08.py`: 15 of 99 rounds
    with 2 or more landed replies have a joint round, 0.151515, Wilson [0.094023,
    0.235041]; since his 2026-10-06 ruling that the topology be unskippable, 1 of
    5, Wilson [0.036224, 0.624465].

    WHY THIS CHECK AND NOT A STRICTER ONE. A blind round cannot be refused for
    lacking a joint round AT THE MOMENT IT LANDS -- the joint round does not exist
    yet, by construction. The enforceable form is a DEBT: opening a new blind round
    while owing one is the failure that actually occurred, 4 times in 2 days. This
    check is therefore about the operator's queue, not about any single round.

    IT IS DELIBERATELY NOT SKIPPABLE BY FORGETTING. `PANEL_SKIP_TOPOLOGY` still
    overrides it, because an explicit override is a decision and a silent omission
    is not -- that distinction is the whole point of the founder's ruling.
    """
    if _os.environ.get("PANEL_SKIP_TOPOLOGY"):
        print("    joint-round debt check SKIPPED because PANEL_SKIP_TOPOLOGY is set",
              flush=True)
        return 0
    reg = (_REPO / "bench" / "directives" / "universal" / "joint_round_debt.json")
    if not reg.is_file():
        # FAIL CLOSED on a missing registry would refuse every round for a reason
        # unrelated to topology; fail LOUD instead and let the suite's own guard
        # catch an absent registry.
        print("    joint-round debt: no registry at "
              f"{reg.relative_to(_REPO)} -- not checked", flush=True)
        return 0
    try:
        entries = json.loads(reg.read_text(encoding="utf-8")).get("entries", {})
    except Exception as exc:  # noqa: BLE001
        print(f"    REFUSED: the joint-round debt registry is unreadable: "
              f"{type(exc).__name__}: {exc}", flush=True)
        return 4
    # ★ THE DEBT IS DERIVED FROM THE ARCHIVE, NOT READ FROM A HAND-KEPT LIST.
    #
    # A registry of OWED rounds has the identical weakness to the thing it
    # replaces: it only refuses what somebody remembered to write down, and the
    # failure being fixed here IS a failure of remembering. So the owed set is
    # COMPUTED -- every round with 2 or more landed replies that is not itself a
    # joint round and has no joint partner -- and the registry holds only the
    # EXCEPTIONS, which are claims a human made and can be audited.
    #
    # Producer for the same computation, with the rate and its interval:
    # `scripts/the_joint_round_was_almost_never_run_2026-10-08.py`.
    excused = {r for r, v in entries.items()
               if str(v.get("status", "")).upper() in ("SUPERSEDED", "DISCHARGED")}
    owed = sorted(r for r in _rounds_owing_a_joint_round() if r not in excused)
    # An entry explicitly marked OWED is owed even if the derivation misses it.
    owed = sorted(set(owed) | {r for r, v in entries.items()
                               if str(v.get("status", "")).upper() == "OWED"})
    if not owed:
        print(f"    joint-round debt: 0 owed across {len(entries)} recorded "
              f"round(s)", flush=True)
        return 0
    if _JOINT_OF:
        # ★ A DECLARED JOINT ROUND MUST CARRY ITS PARENT'S REPLIES, AND UNTIL
        # 2026-10-14 THIS GATE TOOK THE OPERATOR'S WORD FOR IT.
        #
        # `bench/star_topology_2026-10-06.py` already fixed this inference for the
        # round KIND -- its docstring reads "THE ROUND KIND MUST NOT BE INFERRED
        # FROM THE DECLARATION IT REQUIRES" -- and `round_kind` detects jointness
        # by finding 240 contiguous characters of another round's reply inside the
        # brief. The debt gate never adopted that rule, so `PANEL_JOINT_OF` alone
        # let a blind brief through as the joint half and clear the debt.
        #
        # MEASURED 2026-10-14 on CC1's own brief: it POINTED at
        # `bench/logs/his_rulings_2026-10-13/cc2/` and `fable/` -- directories
        # that do not exist, the replies being `cc2.json` and `fable.json` -- so a
        # seat following it would have found nothing and improvised. 2 of 6 rounds
        # carrying a recorded kind declare `joint` while `round_kind` detects
        # `blind`. Producer:
        # `scripts/the_joint_debt_is_discharged_by_a_directory_2026-10-14.py`.
        #
        # WHY REFUSE RATHER THAN WARN. A seat cannot be relied on to go and read a
        # sibling directory, and nothing in the harness checks that it did. Text
        # inside the brief is the only form of exposure that is verifiable after
        # the fact, which is the same reason `round_kind` measures it.
        try:
            import importlib.util as _ilu
            import pathlib as _pathlib
            # RESOLVED FROM THIS FILE, NOT FROM `_REPO`. The star module is a
            # SIBLING of this one, so its location is a fact about this file and
            # not about where the repository root happens to point. The first
            # version used `_REPO` and its own guard test caught it.
            _spec = _ilu.spec_from_file_location(
                "_star_debt",
                _pathlib.Path(__file__).resolve().parent
                / "star_topology_2026-10-06.py")
            _star = _ilu.module_from_spec(_spec)
            _spec.loader.exec_module(_star)
            _logs_root = _REPO / "bench" / "logs"
            _me = _logs_dir().name
            _quoted = set(_star.quotes_other_rounds(_logs_root, _me))
            _unquoted = [r for r in _JOINT_OF if r not in _quoted]
        except Exception as _exc:              # pragma: no cover - never silent
            print(f"    REFUSED: the joint-round quotation check could not run: "
                  f"{_exc!r}", flush=True)
            return 6
        if _unquoted:
            print(f"    REFUSED: this round declares PANEL_JOINT_OF but its brief "
                  f"does not QUOTE the parent round(s) it names.", flush=True)
            for _r in _unquoted:
                print(f"      {_r}: no 240-character span of its landed replies "
                      f"appears in this brief", flush=True)
            print("    A joint round exposes each seat to the other seat's actual "
                  "WORDS.\n"
                  "    Pointing at a path is not exposure: nothing checks that the "
                  "seat read it,\n"
                  "    and a sibling directory may not even exist under the name "
                  "given.\n"
                  "    Embed the parent's replies in BRIEF.md verbatim, then "
                  "re-dispatch.", flush=True)
            return 7
        print(f"    joint-round debt: {len(owed)} owed, and this IS a joint round "
              f"carrying its parent's replies verbatim -- proceeding", flush=True)
        return 0
    print(f"    REFUSED: {len(owed)} blind round(s) still owe a joint round, and "
          f"this is a new BLIND round:", flush=True)
    for r in owed:
        print(f"      {r}", flush=True)
    print("    Run the joint round for one of them (PANEL_JOINT_OF=<round>), or "
          "record in the registry which later round supersedes it.", flush=True)
    print("    to dispatch anyway, deliberately: PANEL_SKIP_TOPOLOGY=1", flush=True)
    return 5


def _write_topology_record() -> Path:
    """Persist this round's topology declaration beside its replies.

    An environment variable steers a run and leaves no evidence of having done
    so. This writes what was declared, so the archive can be audited for the one
    failure the pre-dispatch check is structurally unable to see: a blind round
    with no joint round ever following it.

    Deliberately written BEFORE dispatch, so a round that crashes or is killed
    still records what it intended. A record written afterwards would be missing
    from exactly the runs most worth auditing.
    """
    kind = "joint" if _JOINT_OF else "blind"
    rec = {
        "round": _logs_dir().name,
        "kind": kind,
        "blind_of": list(_BLIND_OF),
        "joint_of": list(_JOINT_OF),
        "seats": [n for n, _m, _r in MODELS],
        "paid_seats": [n for n, _m, _r in MODELS if n not in FREE_SEATS],
        "stagger_s": _stagger_seconds(),
        "brief_sha256": _hashlib.sha256(
            (BRIEF.read_bytes() if BRIEF and BRIEF.is_file() else b"")).hexdigest(),
    }
    out = _logs_dir() / "topology.json"
    out.write_text(json.dumps(rec, indent=2, sort_keys=True) + "\n",
                   encoding="utf-8")
    print(f"    topology recorded: {kind} round, blind_of={list(_BLIND_OF) or 'none'}, "
          f"joint_of={list(_JOINT_OF) or 'none'}, stagger={rec['stagger_s']:.0f}s "
          f"-> {out.name}", flush=True)
    return out


def _refuse_if_a_seat_is_not_alive(models) -> int:
    """Ask every seat to print Ready! before the brief is built or sent.

    THE FOUNDER'S ASK, 2026-10-06: *"perhaps we should build a simple 'aliveness
    test', where the models get up to 3 attempts, by simply asking it to print
    'Ready!'"*

    MEASURED THE SAME NIGHT, which is why it runs HERE rather than after the
    sandboxes: the cc2 seat consumed 2423.7 seconds and returned 0 words because
    the network had dropped. Everything between this line and the dispatch --
    6.53 seconds and 606 MB of sandbox per seat, the brief build, the whole reply
    window -- was spent to discover a fact a 1-word probe establishes in seconds.

    A DEAD SEAT REFUSES THE ROUND; IT IS NEVER DROPPED FROM THE ROSTER, because
    skipping a model is benching it and that is forbidden. The watchdog then
    retries cheaply, which is the composition the founder asked for.

    Returns 0 to proceed, or a non-zero exit code.
    """
    if _os.environ.get("PANEL_SKIP_ALIVENESS"):
        print("    aliveness probe SKIPPED because PANEL_SKIP_ALIVENESS is set",
              flush=True)
        return 0
    try:
        AL = _load_aliveness()
    except Exception as exc:  # noqa: BLE001
        # A probe that cannot be LOADED has not passed. Same trap as the POST.
        print(f"    REFUSED: the aliveness probe could not be loaded: "
              f"{type(exc).__name__}: {exc}", flush=True)
        return 2
    callers = {n: _probe_caller(m, r, AL.PROBE_PROMPT, AL.DEFAULT_TIMEOUT_S)
               for n, m, r in models}
    print(f"    aliveness probe: asking {len(callers)} seat(s) to print "
          f"{AL.PROBE_TOKEN.capitalize()}!, up to {AL.DEFAULT_ATTEMPTS} attempts "
          f"each, serialised", flush=True)
    results = AL.probe_roster(callers, attempts=AL.DEFAULT_ATTEMPTS,
                              timeout=AL.DEFAULT_TIMEOUT_S)
    for n, r in results.items():
        print(f"      {n}: {'ALIVE' if r.alive else 'NO ANSWER'}  "
              f"({r.elapsed_s}s, {r.detail})", flush=True)
    refusal = AL.refusal_for(results)
    if refusal:
        print(refusal, flush=True)
        print("    to dispatch anyway, deliberately: PANEL_SKIP_ALIVENESS=1",
              flush=True)
        return 3
    return 0


def _load_star():
    """Load the dated star-topology module. importlib because of the date in the name."""
    import importlib.util, sys as _sys
    _p = Path(__file__).resolve().parent / "star_topology_2026-10-06.py"
    spec = importlib.util.spec_from_file_location("cdsfl_star_topology", _p)
    m = importlib.util.module_from_spec(spec)
    _sys.modules["cdsfl_star_topology"] = m
    spec.loader.exec_module(m)
    return m


def _refuse_if_topology_is_skipped(models) -> int:
    """Blind round first, joint round second — checked, not remembered.

    THE FOUNDER'S RULING, 2026-10-06: *"I didn't just state it as a 'preference', I
    stated that it should be built into all confer round machinery going forward so
    it couldn't be skipped."*

    IT RUNS BEFORE THE ALIVENESS PROBE because it reads local files and costs no
    network. A round that must be refused should be refused for free.

    2 checks, and the grouping key for the first is the BRIEF ITSELF. Rounds asking
    the same question have a byte-identical BRIEF.md, so sha256 over the brief finds
    the siblings with nothing for an operator to label or forget. A sibling that
    holds a LANDED reply and is not named in PANEL_BLIND_OF is a refusal, because its
    reply is reachable from this seat's sandbox copy of the tree.

    Returns 0 to proceed, or a non-zero exit code.
    """
    if _os.environ.get("PANEL_SKIP_TOPOLOGY"):
        print("    star topology check SKIPPED because PANEL_SKIP_TOPOLOGY is set",
              flush=True)
        return 0
    try:
        ST = _load_star()
    except Exception as exc:  # noqa: BLE001
        print(f"    REFUSED: the star-topology check could not be loaded: "
              f"{type(exc).__name__}: {exc}", flush=True)
        return 2
    logs_root = _logs_dir().parent
    round_name = _logs_dir().name
    roster = [n for n, _m, _r in models]

    # THE KIND IS DETECTED, NOT DECLARED. Reading it off `PANEL_JOINT_OF` meant that
    # forgetting the variable silently downgraded a joint round to the blind check --
    # which then passed trivially, because a joint brief is never byte-identical to a
    # blind brief and so has no siblings. The gate the founder asked to be unskippable
    # was skippable by omission, which is the commonest way a control is skipped.
    # `round_kind` decides from what the brief CONTAINS: a brief carrying another
    # round's reply verbatim is a joint brief.
    kind = ST.round_kind(logs_root, round_name).upper()
    if kind == "JOINT":
        quoted = ST.quotes_other_rounds(logs_root, round_name)
        declared = {x.strip() for x in (_JOINT_OF or ()) if str(x).strip()}
        undeclared = [q for q in quoted if q not in declared]
        if undeclared:
            print("REFUSED: this brief quotes the replies of round(s) "
                  f"{undeclared}, so it is a JOINT round and must declare what it "
                  "follows.\n"
                  f"  this round: {round_name}\n"
                  f"  declared  : {sorted(declared) or '(nothing)'}\n"
                  f"  Re-run with: PANEL_JOINT_OF={','.join(quoted)}", flush=True)
            print("    to dispatch anyway, deliberately: PANEL_SKIP_TOPOLOGY=1",
                  flush=True)
            return 4
        refusal = ST.check_joint_round(logs_root, round_name, _JOINT_OF, roster)
    else:
        refusal = ST.check_blind_round(logs_root, round_name, _BLIND_OF)
    if refusal:
        print(refusal, flush=True)
        print("    to dispatch anyway, deliberately: PANEL_SKIP_TOPOLOGY=1",
              flush=True)
        return 4
    sibs = ST.sibling_rounds_on_the_same_question(logs_root, round_name)
    print(f"    star topology: {kind} round; {len(sibs)} answered sibling(s) on the "
          f"same brief, all declared", flush=True)
    return 0


def _preserve_prior_attempt(path):
    """Move an existing reply aside before a re-dispatch overwrites it.

    THE FOUNDER'S RULING, 2026-10-06: *"We need to ensure all failures are
    recorded, both here in the review rounds and more formally in the registry in
    both the simulated and real experimental branches ... The purpose of recording
    failures is that a researcher should be able to retrace all their steps to
    understand exactly what happened."*

    WHAT WAS LOST, MEASURED. On 2026-10-06 the fable seat's first joint dispatch
    returned 0 words after 435.9 s and 19 tool calls, ending in
    `BrokenPipeError: [Errno 32] Broken pipe`. The re-dispatch OVERWROTE
    `fable.json`, and the surviving file records `attempts: [{"attempt": 1}]` with
    `ok: true` -- so the round's own artefacts assert a clean single-attempt
    success and the failure is gone. Its only traces were an incidental mention in
    `seat_proposals.diff` and an unversioned scratch log. A researcher retracing
    that round would find no evidence the first dispatch ever happened.

    THIS IS THE SAME CLASS AS THE 2026-10-03 SHORTFALL recorded in
    section_p_shortfalls.json, whose cause had to be reconstructed from matched
    elapsed times because nothing else survived. A retry that erases what it
    replaces makes the next such reconstruction impossible.

    The prior file becomes `<stem>.attempt<N>.json`, which no reader mistakes for a
    seat: `star_topology.landed_seats` skips any stem containing a dot, and
    `panel_condition_compliance.SEATS` is a fixed tuple looked up by exact name.
    The mirror copies whole directories, so preserved attempts reach the tracked
    record like everything else.

    Returns the path it moved the file to, or None if there was nothing to move.
    """
    path = Path(path)
    if not path.is_file():
        return None
    n = 1
    while True:
        # `.json.txt`, NOT `.json`. THE SUFFIX IS LOAD-BEARING and the first
        # version got it wrong: a preserved `fable.attempt1.json` was counted as a
        # reply by the Section P guard while the compliance script did not count
        # it, and the 2 populations diverged by exactly 1 (145 against 144). The
        # project already has the convention -- `experimental_notes/evidence/`
        # stores seat-written code as `.py.txt` and briefs as `.md.txt` precisely
        # so an archival copy stays out of the scanners that walk live artefacts.
        dest = path.with_name(f"{path.stem}.attempt{n}{path.suffix}.txt")
        if not dest.exists():
            break
        n += 1
    path.rename(dest)
    print(f"    preserved the prior attempt as {dest.name} "
          f"(a re-dispatch must not erase what it replaces)", flush=True)
    return dest


def stamp_brief_at_dispatch(brief, prompt: str) -> str:
    """Stamp every artefact the brief names with its state AS DISPATCHED.

    ★ B125's FIRST HALF, WIRED AT DISPATCH AND NOT IN A BRIEF BUILDER.
    His accepted recommendation: the brief QUOTES THE STATE of every file it
    references, so a seat's reading is attributable to the bytes it actually
    read. `scripts/stamp_the_brief_artefacts_2026-11-06.py` has produced exactly
    that table since 2026-11-06.

    MEASURED 2026-11-12: of 17 archived JOINT briefs, 17 name an artefact and
    **0** carry the stamp, Wilson 95% [0.000000, 0.184318]. The stamper was an
    addition reaching nothing, which the additive standard forbids on its own,
    independently of B125. The existing guard's own text predicted it: "a stamp
    that reaches no brief cannot be composed with anything."

    WHY AT DISPATCH RATHER THAN IN A BUILDER. A builder stamps only briefs IT
    wrote. Briefs are also authored by hand -- the severity joint brief of this
    date was -- and those reached dispatch unstamped. Dispatch is the only
    placement that makes "every file it references" true rather than aspirational.

    IT RETURNS THE TEXT THE SEATS MUST RECEIVE, which is the half that is easy to
    get wrong: `PROMPT` is bound from the brief by `resolve_brief` long before
    this runs, so writing the file without rebinding PROMPT would put the stamp
    on disk and send the seats the UNSTAMPED text -- a cosmetic fix wearing a
    real one's name. The caller assigns the return value back to PROMPT.

    IT IS IDEMPOTENT BY GUARD, NOT BY THE STAMPER. Measured 2026-11-12: calling
    `insert_stamp` twice adds the table twice, so the heading check below is
    load-bearing rather than an optimisation.

    IT NEVER BLOCKS A DISPATCH, and it says so when it fails rather than staying
    quiet. A guard that refuses on its own malfunction is the shape this project
    keeps having to withdraw, and an absent stamp is visible in the brief itself,
    so a loud warning plus a dispatch is honest where a silent skip would not be.
    """
    if not brief or not brief.is_file():
        return prompt
    try:
        body = brief.read_text(encoding="utf-8", errors="replace")
        if "ARTEFACT STAMPS AT DISPATCH" in body:
            print("    artefact stamp: already present, left as it is", flush=True)
            return body
        import importlib.util as _siu
        _sp = _siu.spec_from_file_location(
            "_brief_stamp",
            _REPO / "scripts" / "stamp_the_brief_artefacts_2026-11-06.py")
        _sm = _siu.module_from_spec(_sp)
        _sp.loader.exec_module(_sm)
        stamped = _sm.insert_stamp(body, _REPO)
        if stamped and stamped != body:
            brief.write_text(stamped, encoding="utf-8")
            n = len(_sm.named_artefacts(body, _REPO))
            print(f"    artefact stamp: {n} named artefact(s) stamped into the "
                  f"brief at dispatch; the seats receive the stamped text "
                  f"({len(stamped):,} chars)", flush=True)
            return stamped
        print("    artefact stamp: the brief names no resolvable artefact, so "
              "nothing was stamped", flush=True)
        return body
    except Exception as exc:                       # pragma: no cover - never silent
        print(f"    artefact stamp: NOT APPLIED -- {exc!r}. The brief goes out "
              f"UNSTAMPED and a seat's reading will not be attributable to the "
              f"bytes it read. Dispatching anyway rather than refusing.",
              flush=True)
        return prompt



#: ★ THE BATCH SOURCE SET, AND IT IS WHAT MAKES C1 SUFFICIENT RATHER THAN A THIRD
#: OF AN ANSWER. Measured 2026-12-05: a brief's named-artefact stamps covered
#: 16 of 48 changed source paths = 0.333333, Wilson [0.216768, 0.474599], and the
#: 32 it missed included the 2 files whose edits caused the error C1 was built to
#: catch. A table of artefacts the brief HAPPENS TO NAME cannot answer "did work
#: happen after the freeze"; a digest over the whole changed source set can.
#:
#: GENERATED PATHS ARE EXCLUDED BY NAME, not by judgement, and the exclusion is
#: the load-bearing part: a digest over the WHOLE tree would move on every board,
#: every ticket write and every log line, so it would refuse every dispatch and be
#: switched off within a day. That is the shape this project records as `a guard
#: can write to the live file it guards`.
_BATCH_EXCLUDE = ("bench/logs/", ".cdsfl_tmp/", "bench/tickets/",
                  "experimental_notes/seat_evidence/", ".pytest_cache/")
BATCH_ROW_NAME = "<batch source set>"


def batch_source_digest():
    """(digest16, file count) over the batch's changed SOURCE paths, or (None, 0).

    Derived from `git status --porcelain`, so it is the batch as version control
    sees it rather than a list anybody typed.

    ★ IT SHARES `suite_record._porcelain_records` SINCE 2026-12-08, AND THE COPY
    IT REPLACED WAS BLIND IN 3 MEASURED WAYS. The `line[3:]` parse over the
    line-oriented format was defeated by:

      1. An untracked DIRECTORY, which git collapses to a single `?? dir/` row.
         `dir/` is not a file, so it hashed as ABSENT and every edit to every
         file inside it was invisible.
      2. A staged RENAME, reported as `R  new -> old`, so the path became the
         literal string `new -> old`, resolved to nothing, and hashed ABSENT --
         with the same consequence.
      3. A path containing a SPACE or a non-ASCII byte, which git QUOTES in that
         format.

    All 3 were found by the free seat `fable` in round
    `batch_the_seven_fixes_2026-12-05` and all 3 were REPRODUCED against this
    live module on 2026-12-08 before this repair was written: the digest did not
    move for an edit inside an untracked directory, nor for an edit to a staged
    rename. `_porcelain_records` uses `--porcelain=v1 -z -uall`, which expands
    untracked directories, emits raw unquoted bytes, and carries the rename's
    original path in a second NUL-separated field. `scripts/suite_record.py`
    already recorded that this function was blind on 4 of 5 of its cases and
    deferred the repair with a stated precondition -- "its consumers are not
    traced" -- which is now discharged: `main()` is the only live caller, and 5
    board guards plus 1 producer pin this surface.

    ★ THE 2 EXCLUSION LISTS STAY DIFFERENT, DELIBERATELY. Only the PARSER is
    shared. `_BATCH_EXCLUDE` keeps `bench/logs/` and
    `experimental_notes/seat_evidence/`, which `SOURCE_EXCLUDE` must not have:
    the panel's list stops a BRIEF being refused by its own logging, the suite's
    stops a STITCH being refused by a run's own output.
    `test_a_partial_suite_cannot_be_recorded_2026-11-30.py` asserts exactly that
    asymmetry, so adopting the suite's list here would turn that guard red and
    would make every dispatch refuse itself.

    ★ A CLEAN TREE IS NOW DERIVED, NOT UNKNOWN. This returned `(None, 0)` both
    when git FAILED and when nothing had changed, and `stale_stamps` reads None
    as COULD NOT BE DERIVED. So a brief frozen against a clean tree could never
    be refused however much work followed it -- C1's hole in the permissive
    direction. An empty changed set now hashes to the digest of the empty
    accumulator, which compares equal while the tree stays clean and DIFFERS as
    soon as anything changes. `(None, 0)` is reserved for a genuine git failure,
    which is what that value honestly means.
    """
    try:
        import importlib.util as _iu
        _spec = _iu.spec_from_file_location(
            "_sr_for_batch", _REPO / "scripts" / "suite_record.py")
        _sr = _iu.module_from_spec(_spec)
        _spec.loader.exec_module(_sr)
        records = _sr._porcelain_records(_REPO)
    except Exception:
        #: git unavailable, or the parser could not be loaded. UNKNOWN, and the
        #: caller must say so rather than report a clean tree.
        return None, 0
    #: ★ INDEX-FLAGGED PATHS ARE ADDED, 2026-12-09, seat `fable`, joint round.
    #: `git status` does not report an edit to a path carrying the
    #: skip-worktree or assume-unchanged bit, so both were blind routes: driven
    #: against this function in a scratch repository, the digest did not move.
    #: `git ls-files -v` marks them -- a lower-case tag is assume-unchanged, `S`
    #: is skip-worktree -- and each flagged path is hashed whether or not it
    #: differs, because that question is exactly the one git will not answer.
    try:
        _flagged = _subprocess.run(["git", "ls-files", "-v", "-z"],
                                   cwd=str(_REPO), capture_output=True,
                                   check=True).stdout.split(b"\0")
        for _row in _flagged:
            if len(_row) > 2 and (_row[:1].islower() or _row[:1] == b"S"):
                records = list(records) + [_row[2:].decode("utf-8", "surrogateescape")]
    except Exception:                                              # noqa: BLE001
        return None, 0                 # git could not answer: UNKNOWN, not clean
    paths = [rel for rel in records
             if rel and not rel.startswith(_BATCH_EXCLUDE)]
    acc = _hashlib.sha256()
    #: ★ HEAD IS IN THE DIGEST, ADDED 2026-12-08, AND BOTH FREE SEATS FOUND THE
    #: HOLE INDEPENDENTLY. The digest covers paths that DIFFER FROM HEAD, so
    #: COMMITTING work between freezing a brief and dispatching it REMOVES that
    #: work from the digest and the bound reports CLEAN. `cc2` demonstrated it as
    #: route R1 and `fable` as blind routes 1 and 2 -- the second needing only
    #: SOME OTHER file to be committed, not the batch itself. Both rated it
    #: CRITICAL and both declined to apply the fix for the same sound reason: it
    #: changes the value a clean tree hashes to. Ticket pf:caa6c4e85bd7.
    #:
    #: WHAT IS PRESERVED IS THE PROPERTY, NOT THE VALUE. `0 changed paths` is
    #: still a DERIVED answer rather than an unknown one -- it is now the digest
    #: of HEAD alone instead of the empty accumulator -- so `(None, 0)` still
    #: means only that git could not answer. An unreadable HEAD hashes as the
    #: literal NO-HEAD rather than returning None, because a repository with no
    #: commits yet is a known state and not a failed lookup.
    try:
        _head = _subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(_REPO),
                                capture_output=True, text=True,
                                check=True).stdout.strip() or "NO-HEAD"
    except Exception:                                              # noqa: BLE001
        _head = "NO-HEAD"
    acc.update(b"HEAD:" + _head.encode() + b"\n")
    counted = 0
    for rel in sorted(set(paths)):
        f = _REPO / rel
        if f.is_file():
            acc.update(rel.encode() + b":"
                       + _hashlib.sha256(f.read_bytes()).hexdigest().encode() + b"\n")
        elif f.is_dir():
            #: ★ A DIRECTORY ROW IS WALKED, NOT HASHED AS ABSENT, 2026-12-09,
            #: seat `fable`. `-uall` expands an untracked directory but NOT a
            #: nested repository, which stays 1 `?? dir/` row, and an untracked
            #: symlink to a directory is 1 row too. Both hashed as the constant
            #: ABSENT, so every edit behind them was invisible -- measured.
            #: `.git` is skipped: its churn is not source. Links below the top
            #: are not followed, so a cycle cannot hang a dispatch.
            acc.update(rel.encode(errors="surrogateescape") + b":DIR\n")
            for _top, _dirs, _files in _os.walk(str(f)):
                _dirs[:] = sorted(d for d in _dirs if d != ".git")
                for _name in sorted(_files):
                    _g = _Path(_top) / _name
                    try:
                        _h = _hashlib.sha256(_g.read_bytes()).hexdigest()
                    except OSError:
                        _h = "UNREADABLE"
                    acc.update(str(_g.relative_to(f)).encode(errors="surrogateescape")
                               + b":" + _h.encode() + b"\n")
        else:
            acc.update(rel.encode() + b":ABSENT\n")
        counted += 1
    #: 0 changed paths is a DERIVED answer -- the digest of the empty
    #: accumulator -- not an unknown one. See the docstring's last paragraph.
    return acc.hexdigest()[:16], counted


def freeze_batch_row(brief, prompt: str) -> str:
    """Write the `<batch source set>` row into the brief, and return the text.

    ★ THE MISSING WRITER. `BATCH_ROW_NAME` was defined on 2026-12-05 and READ by
    `stale_stamps`, and NOTHING IN THE LIVE TREE EVER WROTE IT -- measured
    2026-12-08 by grepping every tracked `.py`: the only writers were inside
    `experimental_notes/seat_evidence/`, which is a seat's sandbox copy and not
    this tree. So C1's batch half, which the comment above calls "what makes C1
    sufficient rather than a third of an answer", was a CONSUMER WITH NO
    PRODUCER -- the additive standard's symmetric clause arriving from the other
    side, the same shape as a reader parsing a durations table the board never
    emitted. Every round since 2026-12-05 was bounded by its NAMED artefacts
    only, which is the 16-of-48 coverage = 0.333333, Wilson
    [0.216768, 0.474599], that the batch row exists to replace.

    ★ IT ALSO CLOSES THE CASE OF A BRIEF THAT NAMES NOTHING. `stamp_block`
    returns "" when no named artefact resolves, so no table was written at all,
    and `stale_stamps` returns [] when the heading is absent -- a brief naming no
    artefact escaped C1 ENTIRELY. That is the same permissive false negative as
    the heading-without-rows case closed on 2026-12-05, one level up: 0 ROWS and
    NO TABLE both looked like CLEAN. This writes a table carrying the batch row
    even when there is nothing else to stamp.

    ★ IDEMPOTENT, like its sibling, and for the same measured reason: calling
    the stamper twice appends the table twice, so the presence check is
    load-bearing rather than an optimisation.

    ★ IT NEVER BLOCKS A DISPATCH. A guard that refuses on its own malfunction is
    the shape this project keeps having to withdraw. A missing row is visible in
    the brief, so a loud warning plus a dispatch is honest where a silent skip
    is not.
    """
    if not brief or not brief.is_file():
        return prompt
    #: ★ A LOCAL IMPORT, MATCHING `brief_freeze_time` BELOW, AND IT IS NOT
    #: STYLE. `_dt` is NOT a module-level name here -- the only `import datetime
    #: as _dt` in this file is inside that sibling function. Writing `_dt` at
    #: module scope compiled cleanly under `py_compile` and would have raised
    #: NameError at run time, caught by this function's own `except Exception`
    #: and reported as "NOT WRITTEN" -- so the repair would have silently done
    #: nothing while printing a plausible reason. Found by importing the module
    #: and asking for the attribute, not by reading.
    import datetime as _dt
    try:
        body = brief.read_text(encoding="utf-8", errors="replace")
        #: ★ A ROW TEST, NOT A SUBSTRING TEST, corrected 2026-12-08. This read
        #: `if BATCH_ROW_NAME in body`, a substring search over the WHOLE brief,
        #: and it FIRED ON THE BRIEF'S OWN PROSE: the batch brief of
        #: 2026-12-08 quotes the literal `BATCH_ROW_NAME = "<batch source set>"`
        #: while discussing the mechanism, so the writer returned early and the
        #: batch half of C1 never bound on the round that was reviewing it. A
        #: mention is not a row, exactly as a substring is not a call.
        import re as _re0
        _rowpat0 = _re0.compile(
            r"^\|\s*`" + _re0.escape(BATCH_ROW_NAME)
            + r"`\s*\|\s*`[0-9a-f]{16}`\s*\|", _re0.M)
        if _rowpat0.search(body):
            print("    batch row: already present as a parsable row, left as it is",
                  flush=True)
            return body
        digest, n = batch_source_digest()
        if digest is None:
            print("    batch row: NOT WRITTEN -- the batch source set could "
                  "not be derived (git unavailable). C1 covers this brief's "
                  "NAMED artefacts only. Dispatching anyway rather than "
                  "refusing.", flush=True)
            return body
        row = (f"| `{BATCH_ROW_NAME}` | `{digest}` | {n} changed source "
               f"path(s) | {_dt.datetime.now(_dt.timezone.utc).isoformat(timespec='seconds')} |")
        lines = body.splitlines()
        #: append after the LAST row of the existing stamp table, so the row
        #: lands inside the table `stale_stamps` parses rather than after it.
        import re as _re
        rowpat = _re.compile(r"^\|\s*`[^`]+`\s*\|\s*`[0-9a-f]{16}`\s*\|")
        last = max((i for i, l in enumerate(lines) if rowpat.match(l)),
                   default=None)
        if last is not None:
            lines.insert(last + 1, row)
            where = "appended to the existing stamp table"
        else:
            #: no table at all -- a brief naming no resolvable artefact. Create
            #: a minimal one so the brief is still frozen.
            block = [
                "## ARTEFACT STAMPS AT DISPATCH",
                "",
                "This brief names no resolvable artefact, so there is nothing "
                "per-file to stamp. The row below is the digest of the whole "
                "changed SOURCE set at dispatch, which is what C1 compares "
                "against to decide whether work happened after the freeze.",
                "",
                f"{FREEZE_LINE}"
                f"{_dt.datetime.now(_dt.timezone.utc).isoformat(timespec='seconds')}",
                "",
                "| artefact | sha256 (first 16) | scope | frozen (UTC) |",
                "|---|---|---|---|",
                row,
                "",
            ]
            #: after the title line when there is one, else at the very top
            at = 1 if lines and lines[0].startswith("#") else 0
            lines[at:at] = [""] + block if at else block + [""]
            where = "written as a new stamp table (the brief names no artefact)"
        out = "\n".join(lines) + ("\n" if body.endswith("\n") else "")
        brief.write_text(out, encoding="utf-8")
        print(f"    batch row: {where}; {n} changed source path(s) digested "
              f"as {digest}", flush=True)
        return out
    except Exception as exc:                       # pragma: no cover - never silent
        print(f"    batch row: NOT WRITTEN -- {exc!r}. C1 covers this brief's "
              f"NAMED artefacts only. Dispatching anyway rather than refusing.",
              flush=True)
        return prompt


FREEZE_LINE = "FROZEN AT "


def brief_freeze_time(brief):
    """The single instant this brief was frozen, read from the brief itself.

    Returns an aware `datetime`, or None when the brief records none. None means
    C2 CANNOT BE EVALUATED, and the caller refuses -- an unknown freeze instant
    cannot rule out a finding that arrived after it, and unknown is not a licence
    to dispatch a brief that may be missing an essential fix.

    ★ WHY A DEDICATED LINE AND NOT THE STAMP TABLE'S `modified (UTC)` COLUMN.
    That column records when each ARTEFACT last changed, which is a different
    quantity from when the BRIEF was frozen: an artefact untouched for a week
    carries a week-old time, and the maximum over the column is the newest FILE
    edit, not the freeze. Reading it as a freeze instant would be the recorded
    class `a figure can answer a different question`.

    ★ AND NOT THE BRIEF FILE'S OWN mtime. A touch that changes nothing moves
    mtime, and this project already settled that for the same reason in
    `test_the_spoken_copy_is_not_older_than_its_record_2026-11-13.py`. A
    re-stamp that genuinely re-freezes writes a new FROZEN AT line; a `touch`
    does not.
    """
    if not brief or not brief.is_file():
        return None
    import datetime as _dt
    import re as _re2
    body = brief.read_text(encoding="utf-8", errors="replace")
    m = _re2.search(r"^FROZEN AT\s+(\S+)\s*$", body, _re2.M)
    if not m:
        return None
    try:
        got = _dt.datetime.fromisoformat(m.group(1))
    except ValueError:
        return None
    if got.tzinfo is None:
        got = got.replace(tzinfo=_dt.timezone.utc)
    return got


def brief_ticket_rows_at_freeze(brief):
    """The ticket-store row count recorded when this brief was frozen, or None.

    None means C2 cannot be evaluated and the caller refuses. A recorded -1
    means the store was unreadable at freeze time, which is also unusable.
    """
    if not brief or not brief.is_file():
        return None
    import re as _re3
    m = _re3.search(r"^TICKET ROWS AT FREEZE\s+(-?\d+)\s*$",
                    brief.read_text(encoding="utf-8", errors="replace"), _re3.M)
    if not m:
        return None
    n = int(m.group(1))
    return None if n < 0 else n


def _ticket_first_row_index():
    """tid -> the index of its FIRST row in the append-only store.

    The store is append-only JSONL, so a ticket's first row is the moment it
    arrived. This is the signal C2 decides on, because `created` is absent on
    most tickets -- 25 of the 28 that declare they block B20 carry none.
    """
    import json as _json2
    f = _REPO / "bench" / "tickets" / "tickets.jsonl"
    first = {}
    with f.open("r", encoding="utf-8", errors="replace") as fh:
        for i, line in enumerate(fh):
            line = line.strip()
            if not line:
                continue
            try:
                tid = _json2.loads(line).get("tid")
            except Exception:                                      # noqa: BLE001
                continue
            if tid and tid not in first:
                first[tid] = i
    return first


def _ticket_qualifying_since_row_index(live):
    """tid -> the row at which its CURRENT unbroken run of qualifying began.

    ★ THE TICKET'S FIRST ROW IS NOT WHEN THE JUDGEMENT ARRIVED (fable seat,
    2026-12-07). Every mutation appends a full snapshot row, and `propose`
    writes a ticket with an empty severity and empty `blocks`; `set_severity`
    and `set_blocks` each append a LATER row. Measured on the store at 8693
    rows: all 28 live CRITICAL tickets with a non-empty `blocks` were labelled
    in a later row than their first, by 2 to 2028 rows. Keyed on the first row,
    a finding filed before the freeze and judged run-invalidating after it was
    admitted -- the suppressed essential finding C2 exists to refuse.

    A row qualifies when its snapshot is live, CRITICAL and carries a non-empty
    `blocks`. A non-qualifying row resets the run, so a ticket that was
    cleared and re-labelled after the freeze counts from the re-labelling.
    This index is never below the first-row index, so the refusal set can only
    WIDEN relative to the first-row rule.
    """
    import json as _json3
    f = _REPO / "bench" / "tickets" / "tickets.jsonl"
    since = {}
    with f.open("r", encoding="utf-8", errors="replace") as fh:
        for i, line in enumerate(fh):
            line = line.strip()
            if not line:
                continue
            try:
                d = _json3.loads(line)
            except Exception:                                      # noqa: BLE001
                continue
            tid = d.get("tid") if isinstance(d, dict) else None
            if not tid:
                continue
            ok = (d.get("status", "") in live
                  and str(d.get("severity") or "").upper() == "CRITICAL"
                  and bool(str(d.get("blocks") or "").strip()))
            if not ok:
                since.pop(tid, None)
            elif tid not in since:
                since[tid] = i
    return since


def reopen_required(brief):
    """C2: qualifying findings that ARRIVED after this brief was frozen.

    ★ C2, THE RIGOUR GUARD, AND UNTIL 2026-12-07 IT HAD NO EXECUTING MECHANISM
    AT ALL. Both free seats found that independently in round
    `batch_the_seven_fixes_2026-12-05`. `cc2`: "C2 cannot be reached by any code
    I found. Nothing in the dispatcher reopens a batch." `fable`: "C2 is
    UNDECIDED. I found no code path that implements it; its only trigger is the
    bounded party's own judgement." Ticket `frx:d9409333bee4`.

    ★ WHY THAT MATTERED MORE THAN A MISSING FEATURE. The written bound is C1 plus
    C2, and the z3 result quoted in `stale_stamps` -- `sat` for a suppressed
    essential finding under C1 ALONE, `unsat` under C1 and C2 together -- is a
    statement about the PAIR. With C2 unimplemented the proof did not transfer to
    the system: what ran was C1 alone, the arm the solver says CAN suppress an
    essential fix. That is the additive standard's symmetric failure, an addition
    nothing reaches, and here it was load-bearing in a safety argument.

    ★ IT KEYS ON ROW INDEX, NOT ON `created`, AND THE FIRST VERSION OF THIS
    FUNCTION DID THE WRONG THING. Keyed on `created` it reported 25 qualifying
    findings against a brief frozen one second earlier, because only 1782 of
    3838 tickets carry a `created` instant and 25 of the 28 that declare they
    block B20 carry none -- 0.892857, Wilson [0.728041, 0.962882],
    Clopper-Pearson [0.717736, 0.977335], measured 2026-12-07. A C2 built that
    way refuses every dispatch for ever, and a gate that always refuses is a
    gate that gets switched off -- the same reasoning that makes C1's exclusion
    list load-bearing rather than tidiness. The store is APPEND-ONLY JSONL, so a
    ticket's FIRST ROW INDEX is its arrival, exactly, with no missing values and
    nothing a field edit can move.

    ★ WHAT QUALIFIES, AND WHY THE JUDGEMENT HALF IS SAFE. A live ticket with
    `severity == CRITICAL` and a non-empty `blocks`, first appearing at or after
    the recorded row count. Both labels are RECORDED facts, and `set_severity`
    and `set_blocks` each refuse a reason under 12 characters, so neither can be
    applied silently. The judgement half -- deciding a defect is run-invalidating
    -- WIDENS this set when a label is ADDED in error, costing an extra round
    and nothing else; but an OMITTED label loses the fix outright, refuted by
    both free seats with z3 on 2026-12-05 and re-derived 2026-12-08. 402 of 668
    live tickets carry no severity, so the unlabelled case is the common one
    and never loses a fix. That asymmetry is why C2 is safe to mechanise on a
    label while C1 may not be.

    ★ IT FAILS CLOSED on an absent row count or an unreadable store, because both
    leave open the possibility of a suppressed essential finding.

    Returns (rows, why).
    """
    at_freeze = brief_ticket_rows_at_freeze(brief)
    if at_freeze is None:
        return [], ("this brief records no usable TICKET ROWS AT FREEZE count, "
                    "so C2 cannot tell whether a run-invalidating finding "
                    "arrived after it was frozen; re-stamp the brief to record "
                    "one")
    import importlib.util as _ilu
    import sys as _sys3
    try:
        _spec = _ilu.spec_from_file_location(
            "_c2_ticket_store", _REPO / "bench" / "ticket_store.py")
        _ts = _ilu.module_from_spec(_spec)
        _sys3.modules["_c2_ticket_store"] = _ts
        _spec.loader.exec_module(_ts)
        _store = _ts.TicketStore()
        _live = getattr(_ts, "LIVE", frozenset({"OPEN"}))
        _tickets = list(_store._by_tid.values())
        _first = _ticket_first_row_index()
        _since = _ticket_qualifying_since_row_index(_live)
    except Exception as exc:                                       # noqa: BLE001
        return [], (f"the ticket store could not be read "
                    f"({type(exc).__name__}: {exc}), so C2 cannot be evaluated; "
                    f"unknown is not a licence to dispatch")
    rows = []
    for tk in _tickets:
        if getattr(tk, "status", "") not in _live:
            continue
        if (getattr(tk, "severity", "") or "").upper() != "CRITICAL":
            continue
        if not (getattr(tk, "blocks", "") or "").strip():
            continue
        #: THE ROW THE LABEL ARRIVED AT, not the row the ticket did. Absent
        #: means the loaded state qualifies and no row says since when, which
        #: is unknown and therefore refused.
        idx = _since.get(tk.tid)
        if idx is None or idx >= at_freeze:
            rows.append((tk.tid, tk.kind,
                         "row ?" if idx is None else
                         f"row {idx} (ticket first seen at row "
                         f"{_first.get(tk.tid, '?')})",
                         tk.severity, tk.blocks, str(tk.title)[:90]))
    return rows, ""


def panel_reopen_ok(environ=None):
    """True only when PANEL_REOPEN_OK carries a value that is not falsy.

    Same shape as `panel_stale_ok`, and for the same recorded reason:
    `bool(strip())` made `PANEL_REOPEN_OK=0` an override (frx:9c6575cb000e).
    """
    import os as _os2
    env = _os2.environ if environ is None else environ
    return (env.get("PANEL_REOPEN_OK", "").strip().lower()
            not in ("", "0", "00", "false", "no", "off", "none"))


def stale_stamps(brief):
    """Stamped artefacts whose CONTENT has changed since the brief was frozen.

    ★ C1, THE CHURN BOUND, AND IT IS THE HALF I CANNOT INFLATE. His instruction
    of 2026-12-05, after catching the failure it closes: a panel runs AFTER an
    agreed batch, not in the middle of or before it. His words of 2026-11-21,
    which the per-turn line had silently dropped the first clause of: *"after
    every meaningful batch of work, you should always run your fixes by a free
    panel to check them"*.

    ★ WHAT WENT WRONG, MEASURED. On 2026-12-05 the 7-fixes brief was frozen at
    18:44:17 and the last finding of that batch landed at 19:02:11 -- 1074 s =
    17.90 min of FIND work AFTER the brief that was meant to carry it. 5 of 9
    findings were absent from it. Separately the canonical tree was edited at
    0.694526 and 0.781342 of the way through a running round. The existing
    detector caught only the second of those, printed it to stdout, and nothing
    read the file it wrote.

    ★ WHY A DIGEST AND NOT AN MTIME. A touch that changes nothing moves mtime,
    which this project already established in
    `test_the_spoken_copy_is_not_older_than_its_record_2026-11-13.py` by giving
    that guard a CONTENT time rather than a file time. A digest answers the
    question actually asked -- did the bytes a seat will be told about change
    since they were recorded -- and cannot be tripped by a no-op touch.

    ★ WHY THIS AND NOT A SEVERITY JUDGEMENT. Every term of the written FFAFP
    bound is one the orchestrator judges itself: whether a defect would make B20
    invalid, whether severity is CRITICAL, whether it blocks B20. A bound whose
    every input the bounded party controls is not a bound, which is why the
    written version held for 0 turns today while a per-turn reminder fired on
    every one of them. A stamped digest is a fact about the filesystem.

    ★ IT DOES NOT SUPPRESS A FIX, AND THAT IS PROVEN RATHER THAN ASSERTED. The
    clause is C1 plus C2, where C2 is that a defect making B20 or a runway item
    invalid, unsafe or uninterpretable REOPENS the batch by re-freezing the brief
    and re-running the round. z3 returns `sat` for a suppressed essential finding
    under C1 ALONE -- counterexample discovery 3 against last freeze 3, and an
    enumeration finds 1287 such states -- and `unsat` under C1 and C2 together,
    0 states, on 2 independent routes. What that proves is that the RULE cannot
    suppress given a correct label; it says nothing about whether the label is
    correct, and no solver closes that. The asymmetry is the safety argument: the
    judgement half WIDENS scope only when a label is ADDED; an OMITTED or
    DOWNGRADED label LOSES the fix (z3 sat), so a wrong judgement costs an extra
    round and does not lose a fix.

    Returns a list of (relative path, stamped digest, current digest or ABSENT).
    """
    if not brief or not brief.is_file():
        return []
    import re as _re
    row = _re.compile(r"^\|\s*`([^`]+)`\s*\|\s*`([0-9a-f]{16})`\s*\|", _re.M)
    body = brief.read_text(encoding="utf-8", errors="replace")
    parsed = row.findall(body)
    #: ★ "0 STALE" AND "0 ROWS PARSED" MUST NOT LOOK THE SAME, and they did in
    #: the first version of this function. A brief carrying the stamp HEADING but
    #: no row this regex can read would have reported CLEAN -- a false negative in
    #: the permissive direction, which is the one that matters for a gate. Found
    #: by P-PASS on 2026-12-05 rather than by reading: every synthetic case passed
    #: because the fixtures were written in the format the regex expects, so the
    #: test confirmed the format assumption against itself.
    if "ARTEFACT STAMPS AT DISPATCH" in body and not parsed:
        return [("<the stamp table>", "unreadable",
                 "the brief carries the stamp heading but no parsable row")]
    out = []
    for rel, want in parsed:
        #: the batch row names no file; it is compared against a fresh derivation
        if rel == BATCH_ROW_NAME:
            got, _n = batch_source_digest()
            if got is None:
                out.append((rel, want, "COULD NOT BE DERIVED"))
            elif got != want:
                out.append((rel, want, got))
            continue
        f = _REPO / rel
        if not f.is_file():
            out.append((rel, want, "ABSENT"))
            continue
        got = _hashlib.sha256(f.read_bytes()).hexdigest()[:16]
        if got != want:
            out.append((rel, want, got))
    return out


def main() -> int:
    # BIND THE BRIEF HERE, not at import. See `resolve_brief`.
    resolve_brief()
    _validate_brief_or_refuse()
    # SPEND-GATE 0 OF 2 -- EARLIEST OF THE THREE, and it decides WHICH seats exist
    # rather than whether the run may proceed. An empty PANEL_ONLY now yields the
    # 2 free seats; naming a paid seat is refused unless the committed ledger
    # authorises this round. Founder's ruling, 2026-09-28. Rebinding the module
    # global is what WIRES `select_models` -- an unreached guard guards nothing,
    # which is the failure mode the additive standard names on the addition side.
    #
    # ORDER IS LOAD-BEARING (panel seat's finding, 2026-09-28, confirmed by
    # execution). This must run BEFORE the suite gate below, because that gate
    # counts paid seats by reading MODELS and `suite_record.gate` RETURNS without
    # refusing when `paid_seats` is 0. Measured against a red record: paid_seats=0
    # proceeds, paid_seats=2 exits 2. Since the module-level binding above now
    # carries no paid seat, counting before this rebind would tell the spend gate
    # there is no spend to protect and a red suite would stop blocking paid
    # rounds. The 2 changes are 1 fix; applying either alone regresses the other.
    #
    # `_logs_dir()` RATHER THAN A BARE `LOGS`, which is what A22 built it for. An
    # unresolved brief makes `LOGS` None, and `LOGS.name` then raises
    # "AttributeError: 'NoneType' object has no attribute 'name'" -- the exact
    # illegible shape A22's docstring records as the price of moving the binding
    # out of import time. `_logs_dir()` says to call `resolve_brief()` instead.
    # A real run is unaffected: `resolve_brief()` above always binds it.
    #: ★ PROMPT JOINS THIS DECLARATION, 2026-11-12. The artefact stamp below
    #: rewrites BRIEF.md, and PROMPT -- the text the seats actually receive --
    #: was bound from that file at import time by `resolve_brief`. Stamping the
    #: file without rebinding PROMPT would put the stamp on disk and send the
    #: seats the UNSTAMPED text, which is a cosmetic fix wearing a real one's
    #: name. The declaration must precede PROMPT's first use in this scope.
    global MODELS, PROMPT
    MODELS = select_models(_ONLY, _logs_dir().name)

    # SPEND-GATE 2 OF 2, and it runs before any seat is built, for the same
    # reason the brief check does: main() is the only path to a paid seat.
    _refuse_if_the_suite_state_is_unknown()

    paid = [m for m in MODELS if m[2] != "claude_cli"]
    print(f"=== maths panel — {len(MODELS)} dispatched seats + CC1 ===")
    print(f"    PAID seats: {', '.join(n for n, _, _ in paid)}  "
          f"(brief {len(PROMPT):,} chars, about {len(PROMPT)//4:,} tokens each)")
    print(f"    free seats: cc2, fable (Max subscription)")

    # SEATS WORK IN A COPY, NOT THE LIVE TREE (founder ruling 35, second half,
    # 2026-09-06). `--allowedTools` already withholds Write and Edit and says "No
    # file modification", and a seat still edited 4 tracked files -- through Bash,
    # which no tool list can restrain. Confinement has to be positional.
    #
    # The cwd mechanism has existed since August (`set_panel_cwd`, fail-closed on a
    # bad path) and was never called. Runway 0C.9 has carried this at HIGH since
    # then, describing the confinement half as unbuilt when in fact it was built
    # and unwired -- the project's most repeated failure shape.
    # ─────── STAR TOPOLOGY, checked first because it costs no network ───────
    _topo_rc = _refuse_if_topology_is_skipped(MODELS)
    if _topo_rc:
        return _topo_rc
    _debt_rc = _refuse_if_a_joint_round_is_owed()
    if _debt_rc:
        return _debt_rc
    # ★ AND THE DECLARATION IS NOW RECORDED, NOT ONLY CHECKED.
    #
    # THE DEFICIENCY THE FOUNDER FOUND, 2026-10-08: *"you don't seem to have been
    # running recent panels under star topology, blind run first?"* He was right,
    # and measured it is worse than the question implied: of 18 brief-groups
    # dispatched in October, 11 carry neither a blind nor a joint round, including
    # all 4 rounds run on 2026-10-07 and 2026-10-08.
    #
    # WHY THE GUARD BUILT TO MAKE THIS UNSKIPPABLE COULD NOT SEE IT.
    # `_refuse_if_topology_is_skipped` refuses a round whose SIBLING holds a landed
    # reply and is not declared blind. A round with no sibling at all passes
    # trivially -- so a LONE blind round with no joint round ever following is
    # exactly what the check cannot detect. It guards contamination BETWEEN rounds
    # and has no concept of "the joint round was never run". A guard that cannot
    # fail in the direction the failure actually took is the shape this project
    # keeps paying for.
    #
    # AND NOTHING COULD BE CHECKED AFTER THE FACT EITHER, which is the root cause:
    # `PANEL_BLIND_OF` and `PANEL_JOINT_OF` are environment variables. They steer
    # the run and leave NO TRACE in the round directory, so no later guard, and no
    # reader of the archive, can tell a declared blind round from an undeclared
    # one. Recording the declaration is what makes the omission measurable, and
    # `bench/tests/test_a_blind_round_has_a_joint_round_2026-10-08.py` is what
    # then refuses it.
    # ARTEFACT STAMP, B125 half 1. Extracted to a named function so it can be
    # TESTED: an inline block in main() is untestable by construction, which
    # is how an unverified fix gets called verified.
    PROMPT = stamp_brief_at_dispatch(BRIEF, PROMPT)
    #: ★ THE BATCH ROW IS WRITTEN HERE, AND ITS ABSENCE WAS C1's LARGEST HOLE.
    #: It must run AFTER the per-artefact stamp, because it appends its row to
    #: the table that call creates; run first, it would create a table the
    #: stamper then declines to touch, since the stamper returns early once the
    #: heading is present. Added 2026-12-08 -- before it, `BATCH_ROW_NAME` was
    #: read by `stale_stamps` and written by nothing in this tree, so every
    #: round since 2026-12-05 was bounded by its NAMED artefacts alone.
    #: It is a SEPARATE line rather than folded into the call above, because
    #: `test_the_brief_is_stamped_at_dispatch_2026-11-12.py` and
    #: `scripts/are_items_12_to_21_done_2026-11-12.py` both pin the literal
    #: text `PROMPT = stamp_brief_at_dispatch(` in this file's source.
    PROMPT = freeze_batch_row(BRIEF, PROMPT)
    #: ★ C1 REFUSES A BRIEF THE TREE HAS OUTRUN. See `stale_stamps` for why this
    #: is a digest and not a judgement, and for the z3 result that the clause
    #: cannot suppress an essential fix.
    _stale = stale_stamps(BRIEF)
    #: A falsy-looking value is falsy: `PANEL_STALE_OK=0` read as an override
    #: until 2026-12-06 (frx:9c6575cb000e), the class of frx:9bd1603ededd.
    if _stale and not panel_stale_ok():
        print(f"    REFUSED: {len(_stale)} stamped artefact(s) have CHANGED since "
              f"this brief was frozen, so the brief does not describe the tree "
              f"the seats would review.", flush=True)
        for _rel, _want, _got in _stale:
            print(f"      {_rel}: stamped {_want}, now {_got}", flush=True)
        print("    A panel runs AFTER an agreed batch, not in the middle of one "
              "(his instruction, 2026-12-05). Re-stamp the brief so it describes "
              "the tree as it now stands, then dispatch.", flush=True)
        print("    Re-freeze: delete the ARTEFACT STAMPS AT DISPATCH table from "
              "BRIEF.md and re-run; the stamper rebuilds it from the live tree.",
              flush=True)
        print("    To dispatch anyway, deliberately: PANEL_STALE_OK=1", flush=True)
        return 8

    #: ★ C2 REOPENS THE BATCH when a run-invalidating finding arrived after the
    #: freeze. Until 2026-12-07 this clause had no executing mechanism, so the
    #: z3 result for C1+C2 did not transfer to the system -- what ran was C1
    #: alone, the arm the solver says CAN suppress an essential fix.
    #: frx:d9409333bee4.
    _reopen, _why_c2 = reopen_required(BRIEF)
    if (_reopen or _why_c2) and not panel_reopen_ok():
        if _why_c2:
            print(f"    REFUSED (C2): {_why_c2}.", flush=True)
        else:
            print(f"    REFUSED (C2): {len(_reopen)} run-invalidating finding(s) "
                  f"were recorded AFTER this brief was frozen, so the brief does "
                  f"not carry the batch it is meant to review.", flush=True)
            for _tid, _kind, _created, _sev, _blocks, _title in _reopen:
                print(f"      {_kind}:{_tid} {_sev} blocks={_blocks} "
                      f"created {_created} -- {_title}", flush=True)
        print("    C2 is the RIGOUR GUARD: a finding that would make the "
              "orchestrator run or a runway item invalid, unsafe or "
              "uninterpretable REOPENS the batch. Re-freeze the brief so it "
              "carries these findings, then re-run the round.", flush=True)
        print("    Re-freeze: delete the ARTEFACT STAMPS AT DISPATCH table from "
              "BRIEF.md and re-run; the stamper rebuilds it and records a new "
              "FROZEN AT instant.", flush=True)
        print("    To dispatch anyway, deliberately: PANEL_REOPEN_OK=1 -- which "
              "RECORDS that a run-invalidating finding was left out of the round "
              "it belonged to.", flush=True)
        return 9

    _write_topology_record()

    # ─────────── ALIVENESS PROBE, before anything expensive ───────────
    _alive_rc = _refuse_if_a_seat_is_not_alive(MODELS)
    if _alive_rc:
        return _alive_rc

    global _PANEL_SANDBOX_CWD
    baseline = panel_sandbox.fingerprint(_REPO)
    # THE CONTROL PLANE IS OUTSIDE THE REPO AND WAS UNWATCHED (2026-09-07).
    # A seat wrote to the operator's real ~/.claude/settings.json at 15:04:45
    # and `canonical_was_touched` did not fire, because it digests the repo's
    # tracked files and $HOME is not among them. That write appended a hook --
    # code that then runs on every turn of every unrelated session.
    home_baseline = panel_sandbox.control_plane_fingerprint()
    # ONE SANDBOX PER SEAT (2026-09-11). See `_SEAT_SANDBOXES` above for why: a
    # shared writable copy made the seats' verdicts dependent on each other and
    # left the proposals diff unattributable.
    sandboxes = {}
    for _n, _m, _r in MODELS:
        sandboxes[_n] = panel_sandbox.build(
            _REPO, blind_of=_BLIND_OF, blind_text=_blind_text_for(_BLIND_OF),
            own_round=_logs_dir().name)
        _SEAT_SANDBOXES[_n] = str(sandboxes[_n])
        print(f"    {_n} confined to its own copy: {sandboxes[_n]}")
    # Kept for any caller still reading it; every seat now uses its OWN.
    sandbox = next(iter(sandboxes.values()))
    _PANEL_SANDBOX_CWD = str(sandbox)
    try:
        # SEATS SHARING ONE SUBSCRIPTION ARE SERIALISED AMONG THEMSELVES.
        #
        # Every `claude_cli` seat authenticates against the SAME Max subscription,
        # and until 2026-10-05 all seats were submitted to a pool sized to the
        # whole roster, so both free seats hit `claude -p` in the same instant.
        #
        # THE EVIDENCE THAT THIS IS THE BINDING CONSTRAINT, measured by
        # `scripts/why_cc2_times_out_2026-10-05.py`:
        #  * The 2 seats are NOT different in speed. Mann-Whitney over 64 cc2 and
        #    65 fable successful replies: U = 2258.0, p = 0.4031, with an
        #    independent rank computation agreeing. Medians 809.5s and 720.7s.
        #  * cc2 is NOT failing more than fable. Fisher p = 0.7183 overall and
        #    1.0000 on recent rounds; Barnard 0.6179 and 0.8396. The founder's
        #    report of "cc2 timing out" is real as an observation and wrong as an
        #    attribution: BOTH free seats roughly tripled (cc2 4.08% -> 15.00%,
        #    fable 2.08% -> 10.00%).
        #  * Failures are NOT independent across seats. 3 of the 5 failing rounds
        #    lost BOTH seats at near-identical durations -- 1956.0/1956.2,
        #    902.0/902.0, 18.7/18.8 seconds. Against an independence model at the
        #    measured per-seat rate, 3 of 5 such rounds gives a binomial
        #    p = 1.556646e-07. A shared cause is the only thing that produces
        #    matched failure times in two separate processes.
        #  * The failure rate HAS risen: Fisher p = 0.046723, Barnard p = 0.044514.
        #
        # STATUS: HYPOTHESIS WITH STRONG CORRELATIONAL SUPPORT, NOT AN
        # INTERVENTIONAL RESULT. Contention explains matched failure times, the
        # rise as briefs grew heavier, and tonight's shape (fable 74 tool calls and
        # 12,711 chars; cc2 0 tool calls and 0 chars across 2 full 1800s attempts).
        # It has NOT been tested by running a panel both ways. The measurement that
        # would settle it is in the study programme; until it runs, this change is
        # a scheduling change with a stated reason, not a demonstrated cure.
        #
        # ADDITIVE: no seat is dropped and no capability is removed. Seats on other
        # routes still run concurrently with each other and with the serialised
        # group, so a mixed roster is no slower than before. The cost is wall clock
        # for the free panel only, bounded by the sum rather than the max of 2
        # seats, against a measured ~1 in 8 recent loss of a whole seat.
        _shared = [(n, m, r) for n, m, r in MODELS if r == "claude_cli"]
        _independent = [(n, m, r) for n, m, r in MODELS if r != "claude_cli"]

        # ★ THE SHARED-SUBSCRIPTION SEATS ARE NOW STAGGERED, NOT SERIALISED.
        # FOUNDER RULING, 2026-10-08: *"launch the outstanding panel brief with my
        # updated framing under star topology, one blind run first and staggered
        # dispatch as normal."* He had asked the question that produced it the day
        # before: *"Is back to back necessary? It doubles the duration of a panel
        # review. Isn't it the case that all that is needed is a few second[s]
        # between dispatching each model?"*
        #
        # ONE CORRECTION TO HIS WORDING, AND IT IS THE REASON THIS BLOCK CHANGED:
        # staggering was NOT "normal" before this edit. The free seats ran strictly
        # one after the other. The stagger was item 5 of the 5 unbuilt items carried
        # to him in the 2026-10-08 morning report, and this ruling is what built it.
        #
        # WHY THE STAGGER IS AT LEAST AS WELL SUPPORTED AS THE LOCK, from the
        # project's own committed measurement -- `scripts/the_contention_evidence_is
        # _cap_confounded_2026-10-07.py`. The serialisation rested on 3 of 5 rounds
        # losing BOTH seats at matched durations, p = 1.556646e-07. 2 of those 3 are
        # both seats hitting ONE SHARED DEADLINE -- 1956.2/1956.0 s against the
        # 1800 s cap and 902.0/902.0 s against the 900 s cap -- which is arithmetic,
        # not contention. Recomputed on the 1 genuinely simultaneous co-failure that
        # remains, it is 1 of 5, Wilson [0.0362, 0.6245], one-sided exact
        # p = 0.107550: NOT significant.
        #
        # AND THAT SURVIVING CO-FAILURE SITS AT 18.7/18.8 s, which is session
        # ESTABLISHMENT time rather than mid-flight -- the collision a stagger is
        # able to prevent, and the only one in the record.
        #
        # WHY 20 SECONDS, measured 3 ways rather than chosen. It must exceed the
        # 18.7 s establishment collision and stay below the shortest observed
        # first-seat duration, because a stagger longer than that is the one case
        # where staggering loses to serialising. SymPy reduces `max(d1, s+d2) <=
        # d1+d2` to exactly `s <= d1`; z3 returns `unsat` searching for any
        # counterexample under that condition, so it is necessary and sufficient.
        # Over the 91 archived rounds where both free seats answered, NumPy gives a
        # median serial wall clock of 1611.6 s against 943.8 s staggered -- a mean
        # saving of 0.3969, bootstrap CI [0.3801, 0.4126] over 20,000 resamples --
        # and the shortest first-seat duration in that record is 26.7 s, so at 20 s
        # the staggered form is never slower on a single round of the 91. At 30 s it
        # IS slower on 1 of them, which is why 30 was not taken.
        #
        # NOTHING IS REMOVED: `PANEL_STAGGER_S=0` restores strict serialisation, so
        # the lock behaviour stays reachable for whoever wants to compare, and the
        # interventional test the old block admitted it had never run --
        # *"It has NOT been tested by running a panel both ways"* -- is now cheap to
        # run in either direction.
        results = run_seat_group(_shared, _independent, dispatch,
                                 _stagger_seconds())
    finally:
        _PANEL_SANDBOX_CWD = None
        set_panel_cwd(None)
        # KEEP what a seat changed rather than discarding it. The 2026-09-06 seat's
        # edit was CORRECT -- it repaired a real false-convergence path -- so
        # throwing such work away to enforce hygiene would be its own loss. It
        # returns as a PROPOSAL for CC1 to test under f and sy, which is what the
        # founder asked for.
        # PER SEAT, so a proposal carries the name of whoever wrote it. Before
        # 2026-09-11 all seats shared 1 copy and this diff was the union with no
        # attribution -- round 10 produced 29 files and no way to tell which seat
        # left which, which is exactly the provenance failure the project's own
        # "no fake model labels" rule exists to prevent.
        proposals = {}
        # EVERY ATTEMPT'S TREE, not just the one the seat ended in (ruling (j)).
        # A seat that timed out and retried leaves 2 trees, and round 17 showed
        # what reading only 1 of them costs: 14 files with no reply behind them.
        for _n, _atts in _SEAT_ATTEMPTS.items():
            for _a in _atts:
                if not os.path.isdir(_a["path"]):
                    continue
                for rel, d in panel_sandbox.changes(Path(_a["path"]), _REPO).items():
                    proposals[f"{_n}:attempt-{_a['attempt']}:{rel}"] = d
        if proposals:
            (_logs_dir() / "seat_proposals.diff").write_text(
                "\n".join(f"### {rel}\n{d}" for rel, d in sorted(proposals.items())),
                encoding="utf-8")
            print(f"    seats proposed edits to {len(proposals)} file(s) IN THE COPY "
                  f"-> {_logs_dir() / 'seat_proposals.diff'} (untested; not applied)")
        # DETECTION for what a sandbox cannot prevent: a seat writing to an
        # absolute path it already knows. vault_keys.sh records that limit exactly.
        home_touched = panel_sandbox.control_plane_was_touched(home_baseline)
        if home_touched:
            print(f"    *** OPERATOR CONTROL PLANE MODIFIED DURING THE PANEL: "
                  f"{home_touched} ***")
            (_logs_dir() / "control_plane_touched.json").write_text(
                json.dumps(home_touched, indent=2), encoding="utf-8")
        touched = panel_sandbox.canonical_was_touched(baseline, _REPO)
        if touched:
            print(f"    *** CANONICAL TREE MODIFIED DURING THE PANEL: {touched} ***")
            (_logs_dir() / "canonical_touched.json").write_text(
                json.dumps(touched, indent=2), encoding="utf-8")
            # TASK A5: SAY WHOSE DOING IT WAS, or say that it cannot be shown.
            # This alarm fired on 14 files in round 2, 8 in round 8 and 11 in
            # round 9, and every one was the operator's own concurrent edit. A
            # human re-derived that from the tool logs each time. The evidence
            # was already on disk; now the alarm reads it.
            try:
                # EVERY seat's sandbox is excluded, not just one, now that each
                # has its own; and the CANONICAL ROOT is passed, so only an
                # ABSOLUTE path naming it counts as evidence of an escape.
                attrib = panel_sandbox.attribute_canonical_touch(
                    touched, LOGS, sandbox_root=list(sandboxes.values()),
                    repo_root=_REPO)
                (_logs_dir() / "canonical_attribution.json").write_text(
                    json.dumps(attrib, indent=2), encoding="utf-8")
                if attrib["_any_attributable"]:
                    print("    *** AND AT LEAST ONE IS ATTRIBUTABLE TO A SEAT. "
                          "This is the containment failure, not a false alarm. ***")
                    for _rel, _v in attrib["_per_path"].items():
                        if _v["attributable_to_a_seat"]:
                            print(f"        {_rel}: {_v['hits'][0]['seat']} via "
                                  f"{_v['hits'][0]['tool']}")
                else:
                    print("    NO SEAT IS SHOWN TO HAVE TOUCHED ANY OF THEM "
                          "(operator's own edits are the ordinary cause).")
                    print("    NOTE: an input preview is truncated, so this is "
                          "'not shown', never 'did not'.")
            except Exception as _at_exc:                  # noqa: BLE001
                print(f"    attribution FAILED: {type(_at_exc).__name__}: "
                      f"{_at_exc} -- the alarm stands unattributed")
        else:
            print("    canonical tree unchanged (7900 tracked files re-hashed)")
        # NOTHING IS DELETED UNLESS THE OPERATOR ASKS (founder ruling (j),
        # 2026-09-17): *"Take care when a panel review or an experiment completes
        # however that the sandbox does not simply get automatically deleted and
        # that the results do not end up simply being discarded, as has happened
        # in the recent past."*
        #
        # The line this replaces destroyed every copy on the way out. The diff
        # had been harvested, but a diff is not a file: a seat that wrote a new
        # script, a data file or a figure lost the artefact itself. So every
        # attempt's tree is harvested INTO THE RUN'S OWN LOG DIRECTORY first --
        # whole files, not only diffs -- and the copies are then KEPT unless
        # PANEL_REAP_SANDBOXES=1 says otherwise. `release` refuses to remove a
        # copy whose harvest did not complete, whatever that variable says.
        harvest_and_retain(_SEAT_ATTEMPTS, _logs_dir(), _REPO)
        _SEAT_SANDBOXES.clear()

    ok = sum(1 for r in results if r["ok"])
    print(f"\n  {ok}/{len(MODELS)} responded. Logs: {LOGS}")

    # THE COMPLETION BARRIER, on his ruling of 2026-10-28. Derived from the seat
    # records rather than timed separately, so there is one source of truth and
    # no second clock to drift. Written whatever the outcome: a round where a
    # seat failed is the round whose barrier cost is highest.
    try:
        # `ST` is bound locally inside `_refuse_if_topology_is_skipped`, so
        # the module is loaded again here rather than reaching for a name
        # that does not exist in this scope. The loader is idempotent.
        _barrier = _load_star().completion_barrier(results, _stagger_seconds())
        _bpath = _logs_dir() / "completion_barrier.json"
        _bpath.write_text(json.dumps(_barrier, indent=2, sort_keys=True) + "\n",
                          encoding="utf-8")
        if _barrier["n_timed"] >= 2:
            print(f"  completion barrier: round wall {_barrier['round_wall_s']:.1f}s, "
                  f"slowest {_barrier['slowest_seat']}, "
                  f"total idle {_barrier['total_idle_s']:.1f}s "
                  f"({_barrier['idle_share']:.4f} of available seat-time), "
                  f"saving against serial {_barrier['saving_vs_serial']:.4f}")
            for _s in _barrier["per_seat"]:
                print(f"    {_s['seat']}: start +{_s['start_offset_s']:.1f}s, "
                      f"ran {_s['duration_s']:.1f}s, then idle "
                      f"{_s['idle_s']:.1f}s waiting on the round")
        else:
            print(f"  completion barrier: {_barrier['n_timed']} timed seat(s); "
                  f"a barrier needs 2 -> {_bpath.name}")
    except Exception as _b_exc:                              # noqa: BLE001
        # A measurement must never cost the round its results.
        print(f"  completion barrier FAILED: {type(_b_exc).__name__}: {_b_exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
