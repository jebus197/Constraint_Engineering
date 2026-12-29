# Reproducing CDSFL Experiments

Step-by-step guide for replicating experiments. Read GLOSSARY.md and
ARCHITECTURE.md first if you are new to the project.

---

> **Working directives.** The rules governing how claims are made, checked, withdrawn and written
> down under CDSFL are in [WORKING_DIRECTIVES.md](WORKING_DIRECTIVES.md). They were in force throughout
> the experimental record, so a run cannot be fully understood without them. This document covers how to
> RUN an experiment; that one covers how the work is conducted.

## Prerequisites

### Python

Python 3.13 or later. Check with:

```bash
python3 --version
```

If not installed, use `brew install python@3.13` or `pyenv install 3.13`.

### Dependencies

The maintained dependency list is the table inside `scripts/cdsfl_onboard.py`
(`CORE_PACKAGES`, `CODE_QUALITY_PACKAGES`, `STEM_PACKAGES`). `bench/requirements.txt`
is a three-line partial dated 12 March 2026 and does **not** cover the suite — it
omits `pytest`, among others, so installing from it alone leaves you unable to run
the verification step below.

Install them by running the installer. It IS the installer, not a checker: it offers
every package in those tables, asks before each install and prints the exact command
first, and it verifies by importing each one, so its answer is measured rather than
declared.

```bash
python3 scripts/cdsfl_onboard.py
```

`--dry-run` reports what is missing and installs nothing. `--help` costs nothing.

> **[Correction 2026-10-03.] THE HAND-TYPED `pip install` LINE THAT USED TO SIT HERE
> IS GONE, AND ITS REMOVAL IS THE FIX RATHER THAN A TIDY-UP.** It named 18 packages
> against the installer's 28 — 64.2857% coverage — omitting PuLP, astropy, biopython,
> crosshair-tool, matplotlib, networkx, pandas, pint, rdkit and scikit-learn. That is
> not a cosmetic gap: `bench/tests/test_specialist_shadow_cells.py` calls `pytest.fail`
> on an ImportError for pint, astropy and rdkit, so 3 tests hard-fail for anyone who
> followed this page, while line 97 below told them "All tests should pass". The
> installer's tables had changed on 2026-09-17 and this list on 2026-08-15, a 33-day
> drift that a later edit to this file did not close, because nothing compared the two.
> **The list is not re-typed here at any length, because a second copy is a second
> thing to drift.** This section already named the installer's tables as the maintained
> source 2 paragraphs above and then contradicted itself immediately; the contradiction
> is what is removed. Guarded by
> `bench/tests/test_onboarding_route_is_live_2026-10-03.py`, which fails if this page
> re-acquires a package list that disagrees with the script.

> **[Correction 2026-08-07.]** This section previously said `pip install -r
> bench/requirements.txt` followed by five extra packages, a union of eight. That
> union cannot reach the "Verify Setup" step immediately below it, because `pytest`
> is in neither list. The package names above were taken from `scripts/cdsfl_onboard.py`
> and each was confirmed importable on the reference machine; `bench/requirements.txt`
> itself has not been regenerated and is left for the founder to rule on.

### API Keys

Create a `.env` file in the repository root (never commit this file):

```
OPENROUTER_API_KEY=your_key_here   # Required: Codex, ChatGPT AND Gemini panel routes
DEEPSEEK_API_KEY=your_key_here     # Required: DeepSeek V4 Pro via the direct DeepSeek API
GEMINI_API_KEY=your_key_here       # Optional: legacy direct-Google fallback only
```

`GEMINI_API_KEY` is **optional**, not required. The panel has routed Gemini through
OpenRouter since 2026-05-10; the direct Google SDK is retained only as the secondary
route (`bench/experiment_11_orchestrator.py:166-177` — primary `api="openrouter"`,
`secondary_api="google"`). `scripts/cdsfl_onboard.py` marks it Optional and is the
list of record.

`.env` is read by the launcher itself (`bench/launcher_core.py:53`, which also strips
an `export ` prefix). No `source` step is required before a run.

**Wolfram needs no key**, and never did need one to reproduce a run. Wolfram retired
the paid MCP Service and previously generated keys stopped functioning after
2026-07-31. Where a cross-check is wanted, use either the free hosted MCP server
(the official Wolfram connector, added from claude.com/connectors/wolfram — the
`npx -y mcp-remote` bridge is RETIRED and must not be used) or a local Wolfram Engine
under its free licence, called via `wolframscript`. Wolfram is a cross-verification
tool only; no experiment depends on it.

CC2 (Claude) requires the Claude Code CLI installed with an active Max subscription.
The CLI binary is discovered automatically from the macOS app bundle.

### Verify Setup

Run the onboarding script to check everything:

```bash
python3 scripts/cdsfl_onboard.py
```

Run the test suite to verify the codebase:

```bash
python3 -m pytest bench/tests/ -q
```

All tests should pass. If any fail, check the error messages for missing
dependencies or environment issues.

**The suite is offline by default.** `bench/tests/conftest.py` sets `HF_HUB_OFFLINE`,
gates `immune_agents._get_claude_cli()` through `bench/live_dispatch_policy.py`, and
guards sockets and subprocesses. No test run costs you model time. Add
`--netguard-strict` to fail any test that merely *attempts* an outbound call:

```bash
python3 -m pytest bench/tests/ -q --netguard-strict
```

To exercise the live model path deliberately — and only then — opt in explicitly:

```bash
CDSFL_ALLOW_LIVE_DISPATCH=1 python3 -m pytest bench/tests/
```

> **Warning for anyone reproducing from a build that predates 31 July 2026.**
> On those builds the plain `pytest bench/tests/` command above dispatched roughly 93
> live claude-CLI calls, serialised under a 15-second timeout — up to about 23 minutes
> of billed model time — with nothing in the output to say so. On a machine without the
> Claude CLI installed it instead took a silently different code path, because
> `_active_llm_classify` fails open at `bench/immune_agents.py:5021-5022`. Neither
> outcome was announced. The `network` marker did not protect you: it was applied to 3
> tests out of about 2089, and `-m "not network"` was never an offline selection. Any
> figure in this repository's history labelled "non-network" and dated before
> 2026-07-31 was produced by a hand-curated file-exclusion list and included live
> dispatch. Treat those as historical records, not as reproducibility evidence.

A test count on its own is not a reproducibility claim. When you record one, record the
date, the commit, and the exact command that produced it — and say whether it is a
collection count or a pass count. See `docs/CURRENT_STATE.md` for the current figures in
that form.

---

## Running an Experiment

### 1. Choose an Experiment

Experiments 42 onward — every result the project currently leads with — run on a
single shared launcher, `bench/launch_exp42.py`, driving `bench/reference_runner_v3.py`
(24,572 lines on 27 December 2026). **The launcher's name is historical; it is not specific to Experiment
42.** Each experiment is selected by its committed config file.

| Experiment | Config | Target | Reproducible from a fresh clone? |
|---|---|---|---|
| Exp 42 | `bench/exp42_configs/42_composer_locationkey_live.json` | `bench/cdsfl_registry/composer.py` | yes |
| Exp 43 | `bench/exp43_configs/43_macrophage_locationkey_live.json` | `bench/macrophage_cell.py` | yes |
| Exp 44 | `bench/exp44_configs/44_evidence_locationkey_live.json` | `bench/evidence.py` | yes |
| Exp 45 | `bench/exp45_configs/45_memory_statistics_live.json` | `bench/dm/_memory.py` | yes |
| **Exp 46 (reference run)** | `bench/exp46_configs/46_stage6_locationkey_live.json` | `bench/dm/_shadow_stage6.py` | **yes — start here** |
| Exp 47 | `bench/exp47_configs/47_divergence_locationkey_live.json` | `bench/dm/_divergence.py` | yes |
| Exp 48–53 | `bench/exp48_configs/` … `bench/exp53_configs/` | withheld exam articles | **no** — see `bench/cdsfl_registry/targets/MANIFEST.md` |
| **Exp 55 (the v3 control)** | `bench/exp55_configs/55_v3_control.json` | `bench/cdsfl_registry/targets/control_two_distinct_defects.md` | **yes — and its ground truth is known by construction** |

Every config above was parsed and its `test_article` resolved on 2026-08-07: Exp 42–47
target files inside this repository and all six are present. Exp 48–53 target absolute
paths outside the repository, under a directory that is deliberately not distributed.

**Exp 55 is the odd one out and the useful one.** It is the first run of the v3
runner, on a document generated so that its correctness is a property of the
generator rather than of adjudication — two genuinely distinct defects that a
single plausible edit could appear to cure. Both were verified symbolically with
SymPy before the run rather than taken on the generator's word. Its answer key
lives in `control_two_distinct_defects_KEY.md` and is never staged: the key was
originally section 3 of the target itself, inside the file the runner reads whole
and places in the panel prompt, and was split out on 2026-08-23 before anything
ran. Its five predictions are frozen in the config's `_pre_registration`.

**What Exp 55 actually did, so nobody re-derives it.** Both archived runs —
`bench/logs/exp55_v3_control_20260823T144624Z` and `…T153955Z` — completed **1 round of
6** and stopped on the terminal verdict `HALTED_IRREDUCIBLE_QUEUE_ALARM`. That is a
real stop, not a crash: each produced 10 findings, sealed an 8-record verification
chain (`merkle_root=sha256:0ef98ba7…` and `sha256:5138d4c1…` respectively), and wrote a
full report carrying `convergence_reason: HALTED_IRREDUCIBLE_QUEUE_ALARM`. The halt is
the irreducible-queue alarm firing at round 0 — 6 criticals locked as irreducible in the
first run, 7 in the second. A reader reproducing it should expect that halt rather than
a convergence. Note also
that `checkpoint.json` shows `converged=false` with an EMPTY reason for both, because
the runner copies its stop cause into `convergence_reason` only inside `if converged:`
— see `bench/insect_brain.py:132`. The cause is in the run report, not the checkpoint.

**And its target is spent.** `experimental_notes/Exp55_Key_Exposure_And_Sync_Repair_2026-08-26.md`
establishes that both runs began 2026-08-23, three days after the control's ground-truth
file was published to `origin/main` history. A re-run needs a NEW target; purging history
does not restore this one's validity.

The exam articles are released on request under an embargo, to a named custodian with
stated conditions of use — the arrangement controlled-access scientific datasets use.
The terms, and what a request should say, are in
`bench/cdsfl_registry/targets/MANIFEST.md`, alongside the SHA-256 that any result on
one of these articles should be reported against.

> **Contamination warning, 2026-08-08.** Experiments 48, 49 and 53 are **not
> reproducible as held-out results**. Their articles are recoverable in full from the
> committed run records under `bench/logs/`, verified against the hashes those
> articles are published under, and those records are on the public
> `exp39-experimental` branch. Treat the three as demonstrations of the harness, not
> as evidence about unseen material, and see the correction at the head of
> `bench/cdsfl_registry/targets/MANIFEST.md`. Experiments 50, 51 and 52 have not been
> run and their articles remain held out.

Experiments 40–41 also run on runner v2 but through their own launchers,
`bench/launch_exp40.py` and `bench/launch_exp41.py`, with configs under
`bench/exp40_configs/` and `bench/exp41_configs/`. Both implement `--help` and
`--dry-run`.

**Experiments 29–39 are the pre-April-2026 harnesses and are retained as records,
not as the current path.** Exp 29–37 each have a standalone runner
(`bench/run_exp29_persistence.py` … `bench/run_exp37_evidence.py`); Exp 38 launches
from `bench/launch_exp38.sh` and Exp 39 from `bench/launch_exp39.py`, both driving the
frozen `bench/reference_runner.py` (v1, 4,344 lines).

> **Do not probe `bench/run_exp29*.py` … `bench/run_exp37*.py` with `--help`.** None of
> the nine uses `argparse`. Each hand-parses `sys.argv`, recognises only `--resume`,
> `--pattern`, `--topology`, `--relay-mode`, `preflight` and `run`, and **silently
> ignores every other token while leaving the mode at `run`** — so `--help` starts a
> live five-model experiment and bills you for it. Verified by reading
> `bench/run_exp36_evidence.py:3480-3503` and confirming the identical shape in the
> other eight; not verified by execution, deliberately, because executing it is the
> defect. To test connectivity without starting a run, use the word `preflight`:
>
> ```bash
> python3 bench/run_exp36_evidence.py preflight
> ```

### 2. Run

From the repository root. Look before you launch — `--dry-run` costs nothing:

```bash
python3 bench/launch_exp42.py \
    --config bench/exp46_configs/46_stage6_locationkey_live.json --dry-run
```

That prints the target, the five panel seats, the round cap and wall-clock cap,
whether the falsifier gate survived into `RunnerConfig`, and the stop rules as the run will
use them, with a mark on each value that the file leaves to the default. For the config above it reports: target `bench/dm/_shadow_stage6.py`,
models CC2 / Codex / Gemini / DeepSeek / ChatGPT, 16 rounds, 21,600 s,
`falsifier_gate_enabled` True in both the JSON and the `RunnerConfig`.

When the plan is right, drop `--dry-run` to run it live. That dispatches five model
seats and spends real money.

```bash
python3 bench/launch_exp42.py \
    --config bench/exp46_configs/46_stage6_locationkey_live.json
```

`--resume` continues from `checkpoint.json` after an interruption, and is refused when there
is nothing to continue. `.env` is loaded by the launcher itself, so there is no `source` step.

Since 27 December 2026 each start writes `start_<time>.json` (settings, commit, reviewers) and
`console.log` into the run's folder, gives the reviewer that has a shell a fenced folder of its own from
which the records of earlier runs cannot be read, and starts the watch, which writes `cy_watchdog.log`.
The fence needs macOS; elsewhere the start goes on without it, and `fence` in the start record says so.
The exit code is 0 only when the run's own `completion_signal.json` says `CONVERGED`.

For long runs, `bench/detached_launch.sh <config> <logfile> [--resume]` wraps the
launcher in `nohup … & disown` and writes a pidfile beside the log, so the runner
survives the terminal. It starts the runner of the clone that it stands in.

**The control and the 2 remaining exams in 1 go.** `bash bench/arc_sequencer.sh` takes no arguments and
starts 3 PAID experiments (53, 50, 51), each after the one before it has converged. It halts when a run ends
without converging, pauses for a person, is stopped by an alarm, or leaves traces of a look at a scoring key.
A run also pauses after a round in which the share of the Claude plan was used up: the free reviewers and every
calculation live on that plan. Start the chain again when the share is there again.
Started again, it goes on where it stopped: a run that has ended is passed over, and one that broke off or
paused is carried on. In 2 cases a person decides first, by naming the run's folder (several with a space
between them):

- `CDSFL_ARC_CARRY_ON=<run folder>`: an alarm or a fault stopped this run, and its cause is repaired. It goes
  on where it stopped.
- `CDSFL_ARC_STANDS=<run folder>`: this run stays as it is, stopped, or with traces that a person has read. The
  next one begins. Nothing is taken off its record, and `bench/score_exam.py` still refuses a compromised run.

*Verified 2026-08-07: `python3 bench/launch_exp42.py --help` exits 0 with a proper
argparse usage block, and the `--dry-run` command above exits 0 and prints the plan
quoted. The live command was not executed — it requires paid dispatch.*

### 3. Monitor

The runner prints progress to stderr with timestamps. Key things to watch:

- Round number and model dispatch status
- Finding counts per round (raw and novel)
- Immune pipeline results (verified, rejected, escalated)
- CC2v verdicts (from round 6)
- Convergence gate status (per round)
- ITC interventions (restart_fresh, change_focus)
- Gamma estimation (updated per round)
- "still at work after": a reviewer that is thinking leaves this line every 10 minutes; without any line for 20 minutes the
  watch reports a stall
- "RENEWING THE LOGIN OF THE CLAUDE PROGRAM FAILED": the login of that program ends after 8 hours and cannot be renewed behind
  the fence of an exam, so a small question outside the fence renews it while a run goes on. After this line somebody
  has to sign in, or the free reviewers and every calculation stop

Once per round, read 1 whole question and 1 whole answer of each reviewer (`r{R}_{model}_*.json` in the
run's folder: the answer stands under `response`, the question under `metadata.question`; runs from before
26 December 2026 kept only the question's length). Processes and counts can look right while a reviewer is told something untrue, or while its
answer is not read.

### 4. Results

Each run writes exactly one directory, `bench/logs/<experiment_name>_<UTC timestamp>/`.
The reference run is `bench/logs/exp46_stage6_locationkey_live_20260728T103151Z/`
(90 files), and its contents are the shape to expect:

- `completion_signal.json` — the one-screen summary: status, termination reason,
  round and finding counts, active models, per-model findings, final κ.
  **Read this first.** It is the best entry point to any result in the estate.
- `<experiment_name>_report.json` — the full structured report. Note the filename
  carries the *experiment name*, not `exp{N}`.
- `checkpoint.json` — a single resumable state file. There is **no** per-round
  checkpoint.
- `runner_state.json` — the series the convergence gate reads: `gamma_history`,
  `novel_critical_history`, `gate_history`, `stall_history`, and the registry.
- `round_00.json` … `round_NN.json` — per-round aggregates (zero-padded).
- `r{R}_{model}_{UTCstamp}.json` — the prompt/response record per model per round.
  `round{R}_{model}_{UTCstamp}.json` is a second, differently-shaped record of the
  same exchange (dispatch metadata rather than prompt text); both are kept.
- `ladder_r{R}_{finding}_{model}_{UTCstamp}.json`, `sweep_r{R}_{pass}_{model}_{UTCstamp}.json`
  — the same record of each answer outside the rounds, since 28 December 2026: from a
  reviewer that was asked for a test of 1 finding, and from the closing sweep. In the
  report a finding that such an answer proved or refuted names its file under
  `falsifier_answer_file`.
- `calls/` — since 28 December 2026 the record of every question to a model: `calls.jsonl` holds 1 line for each
  request with its time, its tokens, its price and the version that answered, and `texts/` holds questions,
  instructions and answers whole. `python3 bench/cost_ledger.py <run folder>` adds them up for each reviewer.
- `macrophage_shadow_r{RR}.json`, `ouroboros_shadow_r{RR}.json` — shadow-cell
  telemetry.

Detached runs write console output to whatever log path was passed to
`bench/detached_launch.sh`. **Nothing is written to `bench/logs/exp{N}_console.log`** —
the only two files of that name, `exp35_console.log` and `exp36_console.log`, are from
the pre-April-2026 harness.

### 5. Analyse

```python
import json, pathlib

run = pathlib.Path("bench/logs/exp46_stage6_locationkey_live_20260728T103151Z")

report = json.loads((run / "exp46_stage6_locationkey_live_report.json").read_text())
signal = json.loads((run / "completion_signal.json").read_text())

print(f"Rounds:             {report['total_rounds']}")
print(f"Findings:           {report['total_findings']}")
print(f"Converged at round: {report['converged_at']}")   # None if it did not
print(f"Reason:             {report['convergence_reason']}")
print(f"Status:             {signal['status']}")

# Two gamma series are recorded and they are NOT interchangeable.
print(f"gamma (all findings): {report['gamma_history'][-1]:.4f}")
print(f"gamma_critical:       {report['gamma_critical_history'][-1]:.4f}")
```

Expected output for that run, executed 2026-08-07: 6 rounds, 48 findings, converged at
round 5, status `CONVERGED`, reason `CRITICAL_QUIESCENCE_CONVERGED (two-sided gate):
gamma_critical=0.336 >= 0.3 … AND 3 consecutive zero-new-critical rounds`, gamma
0.3040, gamma_critical 0.3357.

That run ended under the rules of July 2026. Today the state gate has to agree as well, and at round 5 it had
passed only 2 of the 3 rounds it needs, so the same findings would stay open at round 5 and end at round 6 at
the earliest. The settings file keeps its own gamma threshold of 0.3; at today's default of 0.41 the end would
come at round 7 at the earliest. A repeat is therefore compared by its findings, not by the round in which it ends.

`gamma_critical` — the Duane decay parameter computed over CRITICAL findings only — is
the input to the two-sided convergence gate. `gamma` (recorded as `gamma_history`) is
the same statistic over all findings and is telemetry; the runner's own reason string
labels it that way. Quoting either under a bare label "Gamma" is ambiguous — always
name the series. The gates are implemented in `bench/reference_runner_v3.py`: `both_gates_agree`,
`_check_state_convergence`, `_check_hardened_convergence` and `_check_gamma_alt_convergence`.

> **[Correction 2026-08-07.]** The snippet in this section previously read
> `report['gamma']` and `report['completion_signal']['status']` against
> `exp36_evidence_20260407T004931Z/exp36_report.json`. Both keys raise `KeyError`
> on any Experiment 42–49 report — reproduced against the Exp 46 report on
> 2026-08-07. `gamma` is not a top-level key (the series are `gamma_history`,
> `gamma_critical_history` and `gamma_all_history`), and the completion signal is a
> separate file rather than a block inside the report. The snippet above was executed
> against the committed run and its output is quoted verbatim.

### 6. Judge

Before a result is used:

1. Say first whether the run converged and how it ended (`completion_signal.json`).
2. Let readers who took no part check the findings against the target, and let 1 more reader try to refute
   them. After the orchestrator run of December 2026 this changed 16 of 94 points.
3. Count what the answers name but do not file. The stop rules see only what was filed, so a quiet end can
   hide a fault that a reviewer mentioned in passing. No program finds this: readers go through every answer.
   `experimental_notes/evidence/the_orchestrator_run_2026-12-26/did_it_converge.py` shows how it was done for the
   orchestrator run, and how the end of the run is then worked out again.
4. Play the run again on its stored answers with the present reader, compare it finding by finding, and follow
   every difference that no repair explains. For the orchestrator run this was done by `the_run_again.py` (called
   with a new folder outside the project; it takes some minutes) and `the_run_again_compared.py` (without arguments
   it shows the stored comparison), both in `experimental_notes/evidence/the_10_repairs_2026-12-26/`. They are
   written for that 1 run: for another one, change its name and its reviewers in them.
5. Write 'no sign of it' only where the test could have shown it: compute how often it would have. Below 0.8,
   write 'cannot tell'.
6. A newly stored run changes what many tests read, and so does a green board or suite that is written down. Run
   the test files again that name the folder of the runs: `grep -lE "bench/logs|["']logs["']" bench/tests/test_*.py`
   lists them.

---

## Experiment Design Principles

1. **One target per experiment.** Each experiment reviews a single file or component. This isolates findings and simplifies analysis.

2. **Neutral framing.** Prompts do not tell models what to find. They describe the target and methodology. Anchoring framing biases model panels (documented confound).

3. **FFF/FFAF is a prompt pattern.** It guides model reasoning but is not enforced or rejected programmatically.

4. **Models are never benched.** ITC restarts models with fresh context on failure. Removing a model from the panel changes experimental conditions.

5. **Findings are confirmed programmatically or by HIL.** No model voting. A finding is CONFIRMED when its own runnable test, run by the runner, shows the fault, or when a person confirms it. The agreement of other models is recorded as support (CORROBORATED) and confirms nothing.

---

## Cost Estimates

### What a board costs, and how to find out

The commit gate runs a SUBSET of the suite -- the `GUARDS` list in
`hooks/pre-commit`, 332 files -- and not the suite entire. Re-derive the
deciding subset for a given change with
`python3 scripts/which_guards_does_this_commit_risk_2026-11-22.py --paths-only`
and run it with `python3 -m pytest -q -p no:cacheprovider` against those paths.

PER-BOARD COST comes from the project's own ledger, read by
`python3 scripts/what_the_commit_gate_actually_costs_over_time_2026-11-08.py`.
Re-run it rather than quoting a figure: the ledger gains a row per board, so
every number goes stale immediately, and only the ROW COUNTS are monotone -- the
mean of 34.8682 min and the refusal rate of 0.482759 can both fall, so neither
can be pinned as a floor.

As of 2026-11-24 the ledger holds 145 rows, 116 determinate at the 120 s floor,
with a longest-ever board of 3313 s = 55.22 min and a refusal rate of 56 of 116
= 0.482759, Wilson [0.393844, 0.572779]. A refusal rate near 0.5 means landing
1 batch takes about 1.933333 boards -- the exact value is the rational 29/15,
and numpy agrees with SymPy to 2.220e-16.

★ 2 MEANS, AND THEY ANSWER DIFFERENT QUESTIONS. The LIFETIME mean of
34.8682 min answers what the gate HAS cost. The TRAILING-10 window of
50.9217 min answers what the NEXT board will cost, and it is 1.4604 times the
lifetime figure. Multiplied through the 1.933333 boards, landing 1 batch costs
67.4119 min on the lifetime mean against **98.4486 min in the current regime**,
interval [84.01, 119.19] min over the Wilson bounds on the refusal rate. Quoting
the lifetime figure for a plan therefore understates it by 31.0366 min per
batch, in the direction that makes the plan look cheaper than it is. Use the
window for planning and say which one you used.

PER-GUARD ATTRIBUTION comes from the retained durations file described above,
read with `--durations` on
`scripts/which_tests_outlive_the_global_timeout_2026-10-18.py`. Before that
retention existed the attribution was impossible, which is why the cause of the
board's growth was recorded as unestablished for weeks.

★ A BOARD'S REMAINING TIME MUST NOT BE ESTIMATED FROM THE PROGRESS BAR,
which read 78 per cent at 33 min of a board that ran 53.
The guards that execute producer scripts sort LATE in collection order -- mean
normalised position 0.708795 against 0.5 for uniform, Mann-Whitney
p = 1.468508e-03, Kolmogorov-Smirnov p = 2.941795e-03 -- so the expensive tests
run last. Measured on the board of 2026-11-23: 0.2544 min per percent over the
first 60 per cent against 1.0520 over the last stretch, a tail **4.134x slower
per percent**. At 78 per cent a linear reading predicts about 35 min total
against a real 53. The `cy` watchdog's stall detector is BYTE-based rather than
percentage-based for this reason, and should stay so.

API costs depend on the number of rounds and on the reasoning level. Since 28 December 2026:

- ChatGPT, Codex, Gemini and DeepSeek are asked over OpenRouter, each at its highest reasoning level. Reasoning is
  billed as output, and it is the largest part of the price.
- CC2 and Fable (Claude CLI) run on the Max subscription: no API cost, but a weekly allowance that a run can use up.
- `python3 bench/cost_ledger.py <run folder>` says what a run has spent, also while it runs. The price is the one
  that the service names in its answer.
- No paid run starts without the founder's recorded word. `bench/directives/universal/paid_dispatch_authorisations.json`
  holds it, with the estimate that he was given.

---

## Metacognitive Commands (MC)

The project uses short commands to direct model behaviour during interactive
sessions with Claude Code or other AI models. These are typed as plain text
in the conversation and can be combined (e.g. `p a e d`).

### Core Commands

| Cmd | Action |
|-----|--------|
| `y` | Yes / approved |
| `cy` | Continue |
| `d` | Discuss before proceeding |
| `p` | P-pass — Popperian falsification (iterative: identify, fix, falsify, repeat until diminishing returns) |
| `a` | Analyse dispassionately |
| `e` | Extrapolate beyond immediate domain (what generalises, boundary conditions, new falsifiable questions) |
| `f` | Find, Follow, Analyse (with available tools), Fix, P-pass (FFAFP five-step cycle) |
| `sy` | Use all available mathematical and STEM tools (SymPy, Wolfram, SciPy, NumPy, z3, uncertainties, mpmath) in analysis |
| `t` | Send output to TTS plain-text file |
| `c` | Confer with another model, run mutual P-passes until convergence |
| `sv` | Save state — update docs, generate CURRENT_STATE.md, commit |
| `qc` | Quality control — run staleness, consistency, and reference checks |
| `ag` | Use agents to parallelise independent work |
| `rs` | Recover state — run the recovery script, capture and report its exit code, then rebuild full working context from the recovery resources |
| `re` | External research (web search, arXiv, Semantic Scholar) |
| `rt` | Read all recovery resources + continue |
| `r` | Re-read key context files |
| `x` | Override sleep/rest-period warnings |
| `sth` | Synthesise — consolidate findings into a coherent whole |
| `rg` | Regain full context on named topic — re-read anchoring memory files, canonical docs, and experimental notes before producing new output. Name the resources consulted. |
| `sq` | Sequential — strictly one tool call at a time, no parallel batches, to avoid stressing Anthropic servers during long autonomous runs. When dispatching sub-agents, the sequential constraint propagates to them. Does not change what work is done, only the rate at which requests are issued. |
| `pr` | Panel review — dispatch the full model panel (cc2, cx, ge, cgpt, ds) on a completed analysis or design question under sy, sth, f, e, d, t. Run WITHOUT compelled convergence: each model returns an independent verdict and its strongest falsification, disagreement is preserved as information rather than smoothed to consensus, and CC1 actively participates with its own position and synthesizes the range. Output mirrored to TTS. |
| `fr` | Feature request — record a new proposal as a ticket in `bench/ticket_store.py` with a hashed identity. Stays OPEN until implemented, merged or rejected; only the founder may REJECT one. Harvested from chat and from annotated reply files by `scripts/harvest_tickets_2026-10-17.py` |
| `pf` | Proposed fix — record a proposed repair against an observed defect as a ticket, same registry and same hashed identity. Distinct from `pr`, which was already taken by panel review |
| `qs` | Question — record a question as a ticket with its own hashed identity, so that it is tied to the problem it addresses and cannot be lost. Same registry as `fr` and `pf`; CLOSED is tool-only and requires a recorded verification |

### Panel round controls

Environment variables read by `bench/confer_maths_panel_2026-09-05.py`. Every one has
a default that reproduces prior behaviour, so a bare invocation is unchanged.

| Variable | Default | What it does |
|---|---|---|
| `PANEL_BLIND_OF` | unset | Comma-separated round names whose artefacts must be PURGED from this round's sandboxes, so a blind round in star topology is genuinely blind. The sandbox is refused rather than returned if any artefact survives. |
| `PANEL_JOINT_OF` | unset | Comma-separated round names whose replies this round CARRIES. Setting it makes the round a JOINT round; the kind is detected from this rather than declared, so forgetting it cannot silently downgrade a joint round. |
| `PANEL_STAGGER_S` | `20` | Seconds between the starts of 2 seats that share one subscription. `0` restores the strict serialisation that stood from 2026-10-05 to 2026-10-08. A malformed or negative value is refused, not defaulted. |
| `PANEL_SEAT_TIMEOUT_S` | `5400` | Wall-clock ceiling for one command-line seat attempt. Raise it for a seat KNOWN to be working — a co-seat having completed the same brief establishes that. A malformed or non-positive value is refused. |
| `PANEL_ONLY` | unset | Restrict dispatch to named seats, intersected with the free seats. |
| `PANEL_SKIP_TOPOLOGY` | unset | Explicitly skip the star-topology and joint-round-debt checks. An explicit override is a decision; a silent omission is not. |
| `PANEL_SKIP_ALIVENESS` | unset | Explicitly skip the pre-dispatch liveness probe. |

**Why 20 seconds.** It must clear the 18.7 s session-establishment collision that is the
only genuinely simultaneous co-failure in the record, and stay below the shortest
observed first-seat duration of 26.7 s, above which staggering is slower than
serialising. SymPy reduces the condition to `s <= d1`, z3 returns `unsat` on any
counterexample under it and `sat` above it, and Wolfram Language (local Wolfram Engine)
independently returns `0 < s <= d1`. Measured 2026-10-08 over the 91 archived rounds where both free seats had answered,
serialising cost a mean 0.3969 of wall clock, bootstrap CI [0.3801, 0.4126]. **These
figures move as the corpus grows** — every completed round adds a pair — so re-running
the producer today gives a slightly different value, and the figure is only meaningful
with its date and denominator attached. Producer:
`scripts/serialising_the_free_seats_costs_40_percent_2026-10-08.py`.

**Why 1800 seconds, and what it costs.** Measured 2026-10-08: Kaplan-Meier over 137
recorded attempts, 128 completions and 9 right-censored, computed by hand and by
statsmodels to identical values: median 700.7 s, 90th percentile 1728.1 s, 95th percentile 2939.4 s. So the
default sits just above the 90th percentile and kills roughly 1 attempt in 10 while it
is still working. A longer clock is NOT the general repair — the per-call rate is
identical whether a seat is working or churning on a degraded route (20.455 s against
20.816 s per call), so only the tool-call COUNT separates those states, and that count
is not observable until the subprocess returns. Producer:
`scripts/the_cap_was_measured_on_censored_data_2026-10-08.py`.

**Star topology is 2 halves and both are required.** A blind round, then a joint round
in which each seat sees the others' blind answers. Measured 2026-10-08, of 99 archived rounds
collecting 2 or more replies, 15 had a joint round — 0.151515, Wilson [0.094023,
0.235041]. That denominator grows with every round, and 0.151515 rises as the debt is
discharged, so quote the figure with its date: re-running the producer on 2026-10-08
after the day's own rounds landed already gives 16 of 100. The
dispatcher now writes `topology.json` into every round directory before dispatch, and
refuses a new blind round while an earlier one still owes its joint half, with the owed
set derived from the archive rather than from a hand-kept list. Producer:
`scripts/the_joint_round_was_almost_never_run_2026-10-08.py`. See `docs/GLOSSARY.md`
under "Blind round / Joint round (panel review)", and note that "star topology" also
names an unrelated runner-level mechanism.

### Model Confer Dispatch

These commands direct the model to confer on the current task with a specific
frontier model from the panel. Combinable: `cx ge cc2` confers with all three.

| Cmd | Model | Route | Identifier |
|-----|-------|-------|---|
| `cc2` | Claude Opus 4.7 | CLI piped mode (`claude -p`), Max subscription | `opus` |
| `cx` | Codex GPT-5.3 | OpenRouter API | `openai/gpt-5.3-codex` |
| `ge` | Gemini 3.1 Pro Preview | OpenRouter API | `google/gemini-3.1-pro-preview` |
| `cgpt` | ChatGPT GPT-5.5 | OpenRouter API | `openai/gpt-5.5` |
| `ds` | DeepSeek V4 Pro | DeepSeek direct API | `deepseek-v4-pro` |

**Note on panel composition.** The `cx` and `cgpt` seats both resolve to
`openai/gpt-5.5` on OpenRouter. Verified in code at
`bench/experiment_11_orchestrator.py:139-164`: `ModelConfig(label="Codex")` and
`ModelConfig(label="ChatGPT")` carry the same `model_id`, the same `api`, the same
`system_prompt_path`, the same `role`, and the same secondary route
(`codex_exec` / `gpt-5.5`). **Superseded 2026-09-20: this describes the panel BEFORE the founder's ruling made the 2 OpenAI seats distinct models and added Fable. The panel is now 6 seats over 6 distinct model identifiers from 4 vendors.** The position it records was: the panel is **five seats over four distinct
model identifiers from four independent vendors**, not five distinct models. The two
OpenAI seats differ by label and by the conversation history each accumulates, not by
weights.

Panel updated 14 May 2026: Claude Opus 4.6→4.7 (Max subscription), GPT-5.4→5.5 for `cx`/`cgpt` (same OpenRouter tier), Gemini route moved Google direct→OpenRouter (same price tier, draws on existing prepaid credits), DeepSeek Reasoner R1-0528→V4 Pro (mandatory; older endpoint retired by DeepSeek). All four upgraded routes were smoke-tested against a known-answer prompt before adoption. The panel is rotated to current frontier on a rolling basis; reproduction should use whichever versions are current at run time, smoke-tested per route.

All models run under CDSFL directives as system prompt. See
`bench/directives/universal/cdsfl_core_formal.md` for the directive text and
`bench/cdsfl_registry/composer.py` for how directives are composed per model.

### When to Use

- `p` after any substantive claim or code change — falsify before presenting
- `sy` when mathematical claims need computational verification
- `f` before any fix — trace blast radius first, then fix with full knowledge
- `sv` at session milestones — preserves state for recovery
- `qc` before commits — catches stale documentation

Combined examples:
- `p a e d` — P-pass, analyse, extrapolate, then discuss results
- `sy p` — verify with STEM tools, then falsify
- `cx ge cc2` — get three independent model perspectives on current work

---

## Troubleshooting

**Models timing out**: Check API key validity and network connectivity. DeepSeek has 900s timeout for chain-of-thought. Gemini has 300s with httpx timeout.

**Empty responses**: DeepSeek Reasoner exhausts output budget on chain-of-thought. The runner retries with halved max_tokens. If persistent, check the `reasoning_content` field.

**Convergence gate never fires**: Common in early experiments. Check if contested findings are blocking the gate. The stall detector provides a secondary termination mechanism.

**Claude CLI not found**: The runner searches PATH, then macOS app bundle locations. Verify Claude.app is installed and the CLI binary exists at `~/Library/Application Support/Claude/claude-code/*/claude.app/Contents/MacOS/claude`.

**Import errors**: Install the full package set from the Prerequisites section above, then run `python3 scripts/cdsfl_onboard.py` — it imports each package and names the ones still missing. Do not rely on `bench/requirements.txt` alone; it is a three-line partial that omits `pytest`.

## Reproduce it without any API keys

The whole schema runs offline, with every credential unset. This is the fastest
way to see what CDSFL actually does, and it needs nothing from the author:

```bash
python3 bench/tools/simulated_bench.py --scripted
```

Expect `STAGES: 18/18 passed`, with a detailed record written to
`bench/logs/simulated_bench_last.json`. Each stage exercises a real mechanism
against a scripted transcript rather than a live model -- including the one the
project exists for: a model asserting `VERDICT: CONFIRMED. Two models agree this
is a critical defect.` is scored **REFUTED**, because its falsifier exits clean.
Agreement between models decides nothing; the tool decides. `UNTOOLABLE` and
`ERROR` route to a human, and nothing auto-confirms.

To check a whole finished run, also without a key: the last simulated experiment is stored
complete, and the figures of its analysis are worked out again from its files in less than
a minute.

```bash
python3 -B experimental_notes/evidence/the_orchestrator_run_2026-12-26/figures.py
```

For the historical record rather than the mechanism:

```bash
python3 scripts/track_record_audit.py
```

**Why this is stated here.** Until 2026-09-08 every documented entry point led to
paid model dispatch, and a reader with no keys would reasonably conclude the
project could not be reproduced without the author's credentials. That was never
true, and a review seat pointed out that the omission made the project look less
reproducible than it is.
