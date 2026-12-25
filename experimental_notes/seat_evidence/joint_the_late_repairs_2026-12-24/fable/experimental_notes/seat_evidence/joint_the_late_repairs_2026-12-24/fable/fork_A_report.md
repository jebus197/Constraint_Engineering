<!-- PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5d655864c2944e5a698759a2826c58e313daf20fa7146a0f331fa43b5d959b8b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited. -->
# FORK A REPORT — QUESTION A, the reader of findings (`bench/runner_core.py:parse_findings`)

E = experimental_notes/seat_evidence/joint_the_late_repairs_2026-12-24/fable. All commands from the repository root.
No pytest, board, launcher. This copy has no `.git`; the pre-repair reader is the diff hunk reversed (`$E/old_reader/bench/runner_core.py`, 2084 lines), beside symlinks to today's other `bench/` modules.

## (a0) The table is REPRODUCED

Commands (serial, 1 process each; 104.6 s and 96.3 s):
```
python3 -B $E/qa_read_the_archive_both_ways.py $E/old_reader $E/qa_archive_old.json
python3 -B $E/qa_read_the_archive_both_ways.py $PWD          $E/qa_archive_new.json
python3 -B $E/qa_compare_the_two_readings.py $E/qa_archive_old.json $E/qa_archive_new.json $E/qa_lists.json
```
Output (`$E/qa_compare.out`):
```
  3135  real: answers
    14  real: answers with a new name
 10008  real: findings before
  9998  real: findings now
    36  real: names that are gone
    27  real: names that are new
    60  real: said DROPPED or set aside
    11  real: same name, now with other content
   602  stand-in: answers
    81  stand-in: answers with a new name
   913  stand-in: findings before
  1056  stand-in: findings now
     2  stand-in: names that are gone
   145  stand-in: names that are new
    10  stand-in: said DROPPED or set aside
    59  stand-in: same name, now with other content
stand-in: answers that gained a finding 81 of 602 = 0.1346, Wilson [0.1096, 0.1641]; runs 24 of 30
real: answers that gained a finding 14 of 3135 = 0.0045, Wilson [0.0027, 0.0075]; runs 11 of 65
```
Every count of the brief's table is the same (602/913/1056/145/2; 3135/10008/9998/27/36).
"Same name, other content" is 59 and 11 here against the author's 27 and 8: the surplus, 32 + 3, differs in `flaw_class`
ONLY, and is not the repair. `_parse_flaw_class` ends in `(abs(hash(key)) % 8) + 1`, and `hash()` of a string is salted
per process; the author's script fixes PYTHONHASHSEED=0 and mine did not. 59 - 32 = 27 and 11 - 3 = 8, the author's figures.
(Recorded, pre-existing, NEITHER-PARK-IT: the flaw class of a finding whose class is an unknown word differs from process to process.)

## (a) "These 145 are findings which the seats had declared": TRUE OF 141, UNTRUE OF 4

**Sample, as asked.** `random.Random(20261224).sample(sorted("<file>::<name>" of the 145), 25)`, kept in
`$E/qa_sample_25_of_145.json`; each read in its answer with `python3 -B $E/qa_show_a_name_in_its_answer.py 0 25`.
**24 of 25 DECLARED = 0.9600, Wilson 95% [0.8046, 0.9929]** (statsmodels and SciPy agree to 1e-9).
In all 24 the description and severity the new reader attached are that finding's own FIND text and stated SEVERITY.

| # | answer (run / file) | name | class | reason |
|---|---|---|---|---|
| 1 | commissioning_arm2_single_20260922 / r3_cc2-sim | F009 | DECLARED | `**FINDING_ID:** CC2-SIM_F009` + own FIND (a re-statement of its own C0009) |
| 2 | sim45_memory_20260908T033012Z / r2_codex-sim | F006 | DECLARED | `## DISCOVERY F006` + SEVERITY + FIND |
| 3 | study_run1b_2026-10-03 / r3_gemini-sim | F014 | DECLARED | `### FINDING_ID: Gemini-SIM_F014` + FIND |
| 4 | study_run1b_2026-10-03 / r5_deepseek-sim | F501 | DECLARED | `FINDING_ID: DeepSeek-SIM_F501` + FIND |
| 5 | prose_convergence_run1b / r1_codex-sim | F007 | DECLARED | `## DISCOVERY Codex-SIM_F007` + labelled block |
| 6 | commissioning_arm1_panel_20260921 / r2_gemini-sim | F009 | DECLARED | `## DISCOVERY — Gemini-SIM_F009` + labelled block |
| 7 | sim45_canary / r1_codex-sim | F001 | DECLARED | `### DISCOVERY F001 — title` + SEVERITY + FIND |
| 8 | study_run1b_rerun / r4_deepseek-sim | F301 | **NOT** | `### DeepSeek-SIM_F301 — WITHDRAWN`: the seat WITHDRAWS its finding; read as a finding, severity 0.5, description "WITHDRAWN…" |
| 9 | commissioning_arm4_prose_20260922 / r0_chatgpt-sim | F002 | DECLARED | `## F002` + `**FINDING_ID:** F002` (a quoted JSON example had hidden 6 of its 7) |
| 10 | commissioning_arm1_panel_20260921 / r1_cc2-sim | F006 | DECLARED | `## FINDING CC2-SIM_F006` + labelled block |
| 11 | study_run1b_2026-10-03 / r5_gemini-sim | F103 | DECLARED | `**FINDING_ID:** Gemini-SIM_F103` |
| 12 | free_run1_directive_whole / r1_deepseek-sim | F003 | DECLARED | `FINDING_ID: DeepSeek-SIM_F003` + enveloped DESCRIPTION |
| 13 | commissioning_arm1_panel_20260929T214647Z / r1_cc2-sim | F006 | DECLARED | `# DISCOVERY F006` + `**FINDING_ID:** CC2-SIM_F006` |
| 14 | free_run3_no_spec / r2_gemini-sim | F006 | DECLARED | `## FINDING_ID: Gemini-SIM_F006` |
| 15 | sim45_canary / r1_chatgpt-sim | F004 | DECLARED | `## New Finding: ChatGPT-SIM_F004` |
| 16 | sim45_canary / r1_cc2-sim | F004 | DECLARED | `**FINDING_ID:** CC2-SIM_F004` |
| 17 | study_run1b_2026-10-03 / r4_cc2-sim | F104 | DECLARED | `## DISCOVERY CC2-SIM_F104` |
| 18 | study_run1b_2026-10-03 / r5_fable-sim | F001 | DECLARED | `FINDING_ID: Fable-SIM_F001 (canonical C0052)` + own FIND (a re-statement of its own finding) |
| 19 | study_run1b_2026-10-03 / r3_chatgpt-sim | F017 | DECLARED | `## FINDING_ID: ChatGPT-SIM_F017` |
| 20 | sim45_memory_20260908T033012Z / r2_fable-sim | F009 | DECLARED | `## DISCOVERY F009 — title` |
| 21 | sim45_canary / r3_cc2-sim | F001 | DECLARED | `## DISCOVERY F001 — title` |
| 22 | severity_bounds_validation / r2_gemini-sim | F009 | DECLARED | `## DISCOVERY — Gemini-SIM_F009` + envelopes |
| 23 | study_run1b_2026-10-03 / r2_cc2-sim | F008 | DECLARED | `## DISCOVERY — CC2-SIM_F008` |
| 24 | study_run1b_rerun / r1_fable-sim | F003 | DECLARED | `FINDING_ID: Fable-SIM_F003` + enveloped DESCRIPTION |
| 25 | study_run1b_rerun / r5_gemini-sim | F102 | DECLARED | `## DISCOVERY F102` + envelopes |

**Full count, since the sample met one.** `python3 -B $E/qa_census_of_the_145.py stand-in` prints all 145 with the line
that names each and how its description begins (`$E/qa_census_of_the_145.out`); I read all 145 rows.
**141 of 145 are declared findings; 4 are not** (a full count, so no interval):

| answer | name the new reader mints | what the seat wrote | what the round loop does with it |
|---|---|---|---|
| commissioning_arm3_contrast_20260922T025824Z / r5_codex-sim | `Codex-SIM_F201` | `### Codex-SIM_F201 (C0022) — **WITHDRAWN**` | REGISTERED again as a new finding beside C0029 (ID REUSE, different falsifier code) |
| same answer | `Codex-SIM_F202` | `### Codex-SIM_F202 (C0023) — **WITHDRAWN**` | REGISTERED again beside C0023 (signature overlap 0.000 < 0.2); its description is the FIND of the seat's `CONFIRM C0009` section, and its falsifier is that section's |
| study_run1b_rerun_20261102T033919Z / r4_deepseek-sim | `DeepSeek-SIM_F301` | `### DeepSeek-SIM_F301 — WITHDRAWN` | REGISTERED again beside C0024 (ID REUSE, different falsifier code: a later section's) |
| leg3_final_shakedown_20261015T220118Z / r1_cc2-sim | `CC2-SIM_CONVERGE` | `<<<CDSFL_FIELD field=DESCRIPTION id=CC2-SIM-CONVERGE>>> CONVERGED. Justification: …` (its §10 convergence declaration) | REGISTERED as a new OPEN finding, counted as novel in the round in which the seat declared convergence |

Command and output: `python3 -B $E/qa_what_the_runner_does_with_a_withdrawal.py` (real `stem_signature`,
`signature_similarity`, the run's own archived registry; the absorb test of reference_runner_v3.py:21119-21260 mirrored):
```
FALSIFIED: 4 answer part(s) that are a withdrawal or a convergence declaration are read as findings by the new reader; the old reader read nothing from them
```
The Codex answer says in its own words `## NEW DISCOVERY FINDINGS — none, with scoped justification`; the new reader
gives it 2. So of the 81 answers that "gained a finding", 3 gained only a non-finding (3 of 602 answers = 0.0050,
Wilson [0.0017, 0.0145]; 3 of 30 stand-in runs = 0.1000, Wilson [0.0346, 0.2562]). This is finding A1 below.

## (b) The 36 names gone from the real seats, and the 2 from the stand-ins: NONE WAS A DECLARED FINDING

`python3 -B $E/qa_the_names_that_are_gone.py` (`$E/qa_the_names_that_are_gone.out`): 38 names in 11 answers, all read.

| mechanism | names | answers | was it a finding? |
|---|---|---|---|
| `_json_or_labelled`: a JSON list with NO words in it (quoted registry ids `C0001`…`C0028`, `F1`, 2x `F001`; every description empty or `CONFIRM C0042`) set aside for the labelled findings | 34 (32 real, 2 stand-in) | 7 (5 real, 2 stand-in) | No. exp39_0_gate/r1_gemini alone is 28 of the 36: 28 quoted registry ids at severity 0.5 gave way to the 1 finding it declared (severity 1.0) |
| the whole-answer fallback `<seat>_UNSTRUCTURED` gave way to the declared findings (new heading forms) | 2 real | 2 | No: 1 unstructured blob became F001–F004 (exp32_meta/r1_cc2) and F005 (exp42/r2_deepseek) |
| RENAMED, same words: `Gemini_F004_WITHDRAW` → `Gemini_F004`, `ChatGPT_F003_MERGED_C0016` → `ChatGPT_F003` | 2 real | 2 | The seat's own note on an older finding. See A3: the suffix the seat wrote is now cut, because the name is stripped BEFORE `re.match(r'([A-Z0-9_]*F\d{2,4})')` trims it |

"Same name, other content" (27 stand-in + 8 real once `flaw_class` alone is set aside): `python3 -B $E/qa_same_name_other_content.py`
(`$E/qa_same_name_other_content.out`), all 35 read. **All 35 are better, none is another finding's words**: the old
description was empty (11), the bare title (14) or the literal `FINDING_ID: F003` (7), mostly at the default severity
0.5, and in 3 the description is unchanged and only the PROPOSED_FIX is new; in all 35 the new description is at
least as long and is the finding's own FIND text. 2 cross the critical line 0.7 that the gates read (counted by
program; e.g. leg3_final_shakedown/r1_gemini-sim F003: 0.5 → 0.72).

## (c) Answers the new reader reads WORSE than the old one

`python3 -B $E/qa_c_answers_the_new_reader_reads_worse.py [<runner_core.py>]` imports the real reader (or the one named)
and the pre-repair copy, and prints FALSIFIED (exit 1) iff a form the archived stand-in seats really wrote is read worse.

On the DISPATCHED reader (sha256 c23fa9920ad1dfea; `$E/qa_c_before_my_repair.out`):
```
case 1: a WITHDRAWAL headed with the seat's own full name (2 archived answers, 3 names)
   before the repair: []
   the reader judged:  [('Codex-SIM_F202', 0.5, '`engine.py:493` `config = _load_toml(path)` is unguarded, as C0009 say')]
   READ WORSE
case 2: a CONVERGENCE DECLARATION in a DESCRIPTION envelope (1 archived answer)
   before the repair: []
   the reader judged:  [('CC2-SIM_CONVERGE', 0.5, 'CONVERGED. Justification: both HARD defects are confirmed by tool and ')]
   READ WORSE
case 3: its own finding as JSON with words, beside 2 labelled quotes (0 archived answers)      READ WORSE   (made up; does not decide)
case 4: another seat's finding quoted under `## DISCOVERY F008` (0 of the 145 new names)        READ WORSE   (made up; does not decide)
case 5: 1 finding under its full name and again under the short one (0 new archived answers)   READ WORSE   (made up; does not decide)
FALSIFIED: 2 form(s) the archived stand-in seats really wrote are read worse than before the repair
```
On the REPAIRED reader, now at `bench/runner_core.py` (sha256 f10acd91ea44a41f; `$E/qa_c_after_my_repair.out`):
cases 1 and 2 `not worse`, and `NOT FALSIFIED: no form the archived stand-in seats really wrote is read worse than before`, exit 0.

The 3 things the brief names, each answered:
1. **A finding with another's words: YES, in the archive.** Case 1 is the Codex answer of (a): the withdrawn `F202` is given
   the FIND text and the falsifier of the `CONFIRM C0009` section below it, because a heading's body runs to the next
   heading that names a finding. REPAIRED (A1).
2. **A quoted finding of another seat taken as the seat's own: only by a bare number.** Another seat's FULL name is refused
   on all 5 routes (heading, label, JSON array, JSON object, envelope) and said in the log; `test_another_seats_full_name_is_refused_and_said`
   and `..._takes_the_seats_own_name_off_and_no_other` pass. A label that is a prefix of another's is safe: after the
   seat's token the next character must be `_`, `-` or `:` (read at `_strip_redundant_vendor_prefix`). Case 4 (`## DISCOVERY F008 — Fable-SIM's finding`)
   is read as the seat's own F008; the old reader did the same for `## F008` and `## FINDING F008`. 0 of the 145 new names are of
   this kind (census of (a)). NEITHER-PARK-IT.
3. **1 finding read twice: not in the archive.** Answers in which 1 name is returned twice: stand-in 4 before and 4 now, real 65
   before and 64 now, none only under the new reader (program output in my working, same 2 saved readings). Case 5 (full name, then
   the short one in a recap) gives 2 rows with 1 name; the round loop then folds the 2nd into the 1st as a CONFIRM vote by its own
   author (by reading reference_runner_v3.py:21123-21230, not played). NEITHER-PARK-IT. Case 3 (the seat's own JSON finding loses to 2 labelled quotes, by `worded(labelled) <= worded(from_json)`)
   has 0 archived instances: in the 12 archived answers where JSON was set aside (5 stand-in, 7 real; 46 JSON rows) 45 rows carry no words
   and the 46th says only `CONFIRM C0042` (program count over the saved old reading). NEITHER-PARK-IT.

## (d) Forms the archived stand-in seats REALLY used that are STILL lost

`python3 -B $E/qa_d_what_is_still_lost.py qa_archive_new.json 7` lists every line of the 602 stand-in answers that looks like a
declaration (a `#` heading with an F-number, a FINDING_ID label or envelope, a DESCRIPTION envelope, a bold opener) whose number
the reader does not return (`$E/qa_d_what_is_still_lost.out`). Most of the residue is not a finding: 168 lines in 104 answers are
`**<Seat>-SIM_F001 — WITHDRAWN.**` and the like, rightly not read. What is left, each read in its answer:

| form, as written | answers | declared findings lost | said in the log? | example |
|---|---|---|---|---|
| the seat's own abbreviation with a hyphen: `### FINDING_ID: D-F004`, `## FINDING_ID: DS-R2-F002`, `## DISCOVERY — G-F005` | 3 of 602 = 0.0050, Wilson [0.0017, 0.0145]; 3 runs | 5, and each of the 3 answers is left with NO finding at all | YES since the repair: `finding DROPPED [DeepSeek-SIM]: its name 'D-F004' is not 1 plain word` | commissioning_arm1_panel_20260921T215405Z/r3_deepseek-sim |
| a bold opener with the fields on 1 line: `**F001 — SEVERITY: 0.95 — FLAW_CLASS: 1 (logic) — ABSTRACTION_INDEX: 0.30**` then `FIND:` | 1 of 602 = 0.0017, Wilson [0.0003, 0.0093] | 4 (severities 0.95, 0.65, 0.50, 0.55); the answer is read as NOTHING, and the fallback stands down because its prose cites C0031 | NO | sim45_canary_v2_20260901T214242Z/r0_chatgpt-sim |
| a finding only its heading names, in an answer that also has labelled blocks: `## DISCOVERY — Codex-SIM_F020: …` + SEVERITY + FIND, beside 2 `**FINDING_ID:**` blocks (headings are asked only `if not findings`) | 1 | 1 (severity 0.30); its text falls into the labelled block above it | NO | commissioning_arm1_panel_20260929T214647Z/r5_codex-sim |
| `### F004 — title` + `<<<CDSFL_FIELD field=FINDING_ID id=F004>>>` envelopes, 4 siblings of the same form read | 1 | 1 (severity 0.50) | NO | free_run1_directive_whole/r2_gemini-sim; cause NOT determined |
| a re-statement under the registry's id: `### FINDING_ID: C0005 — re-emitted with a verified fix`, `FINDING_ID: EXT-C0019 (extends …)` | 4 of 602 = 0.0066, Wilson [0.0026, 0.0170]; 3 runs | 0 new findings; 7 blocks, i.e. the fix or the extension the seat supplied for an entry that exists | NO (`(` in the name ends it before the check; no finding number, so nothing would be said) | commissioning_arm1_panel_20260921T215405Z/r6_cc2-sim |

Together: 11 declared findings in 6 of 602 answers (0.0100, Wilson [0.0046, 0.0216]) are still not read, against the 141 the repair recovered.
All are older than the late repair and unchanged by it. None stops B20 or makes its result unreadable: NEITHER-PARK-IT, recorded and left.
The one I would take first after B20 is the hyphenated abbreviation (3 whole answers), then the bold opener (the only silent one with a critical finding).

## FINDINGS

**A1. A withdrawal headed with the seat's own full name is read as a finding** · UNINTERPRETABLE · Bugzilla severity: normal (CDSFL triage NON_CRITICAL) · **REPAIRED BY ME**
- Where: `bench/runner_core.py:_parse_findings_core`, arm 4b (the heading arm), as changed on 2026-12-24.
- Trace: `### Codex-SIM_F202 (C0023) — **WITHDRAWN**` → `_MD_HDR` now takes `Codex-SIM_F202`, the strip leaves `F202`, the body (to the next heading that names a finding, here the end of the answer) holds a `FIND:` line, so the content test passes → finding `Codex-SIM_F202`, severity 0.5, description = the FIND of `CONFIRM C0009`, falsifier = that section's. Round loop (reference_runner_v3.py:21123): the alias exists, the falsifier differs or the signature overlap is 0.000 < 0.20 → `ID REUSE, DIFFERENT DEFECT` → `registry.register` → 1 more OPEN finding, `novel_this_round += 1`, in an answer that says `NEW DISCOVERY FINDINGS — none`.
- Rate: 3 names in 2 of 602 stand-in answers (0.0033, Wilson [0.0009, 0.0120]), 2 of 30 runs (0.0667, Wilson [0.0185, 0.2132]); 0 under the old reader, 0 after my repair (program count over all 3 readings).
- Why UNINTERPRETABLE and not parked: the report then holds, under a seat's name, a finding the seat withdrew, 1 of 3 with another section's words, counted as new in a round the seat called empty; nothing in the report says so, and novelty is what the run's own verdict is taken from.
- Repair (simplest sufficient, 2 lines + comment): a heading whose title begins `WITHDRAWN` (after an optional `(C0022)` and dash or arrow) mints nothing; it still ends the finding above it.
- Falsifier: `python3 -B $E/qa_what_the_runner_does_with_a_withdrawal.py` (archive, real instruments; output above) and case 1 of `qa_c_…` (FALSIFIED before, NOT FALSIFIED after).
- Test added to the existing file: `test_a_withdrawal_headed_with_the_seats_own_name_is_no_finding` in `bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py`; FAILS on the dispatched reader, PASSES on the repaired one, and a finding beside the withdrawals is still read.

**A2. A declaration of convergence in a DESCRIPTION envelope is registered as a new finding** · NEITHER-PARK-IT for the class; the 1 case the late repair added is REPAIRED BY ME · Bugzilla severity: minor (NON_CRITICAL)
- Where: `bench/runner_core.py:_apply_field_envelopes`, the mint gate.
- What the late repair added: `id=CC2-SIM-CONVERGE` → the seat's name is taken off → `CONVERGE` passes the check → finding `CC2-SIM_CONVERGE`, severity 0.5, OPEN, counted as new in the round the seat declared convergence (leg3_final_shakedown/r1_cc2-sim). Repair: the seat's name is taken off at this gate only in front of a finding number (the predicate `_say_dropped` already uses). Test: `test_the_seats_name_is_taken_off_an_envelope_only_before_a_finding_number`, FAILS on the dispatched reader.
- **What I did NOT repair, and it is 4 times as large:** the OLD reader already minted 4 such declarations in 4 of 602 stand-in answers (0.0066, Wilson [0.0026, 0.0170]; 3 runs), wherever the owner is 1 plain word: `ChatGPT-SIM_R1_CONVERGED`, `Codex-SIM_CODEXSIM_CONVERGENCE`, `CC2-SIM_CC_CONVERGED`, `Codex-SIM_C_round4_convergence`. Both readers and my repair read them the same. A repair of the class must say what a convergence declaration IS at this gate and measure which envelope-minted findings have no finding number; that is not a late repair, so it is recorded and left. My 1-case repair and its test can be struck without touching A1.

**A3. A suffix the seat wrote after its number is now cut when the name opens with the seat's own** · NEITHER-PARK-IT · minor
- `FINDING_ID: Gemini_F004_WITHDRAW` → was `Gemini_F004_WITHDRAW`, is `Gemini_F004`; `ChatGPT_F003_MERGED_C0016` → `ChatGPT_F003`: the name is stripped before `re.match(r'([A-Z0-9_]*F\d{2,4})')` trims it. 2 of 3,135 real answers, 0 stand-in. The note then lands on the finding it is about (folded in as a CONFIRM vote by its author) where it used to be registered as a finding of its own at severity 0.0; both are wrong and neither is B20's.

**A4. The forms of (d)** · NEITHER-PARK-IT · normal for the 2 that lose whole answers, minor for the rest. Table above.

**A5. Recorded in passing, older than the repair** · NEITHER-PARK-IT
- `_parse_flaw_class` ends in `(abs(hash(key)) % 8) + 1`; `hash()` of a string differs from process to process, so 35 archived findings (32 stand-in, 3 real) got another flaw class in my 2nd process. Its docstring calls it deterministic. The author's script hides it with PYTHONHASHSEED=0. UNTESTED whether a carried-on leg re-reads a kept answer and so can differ from the run that was never stopped.
- Real seats (0 stand-in) file withdrawals as labelled findings at severity 0.0 (`FIND: WITHDRAW Gemini_F001 …`): 62 archived findings begin so under every reader.

## THE REPAIR, AS DELIVERED

- `bench/runner_core.py` (sha256 first 16: `f10acd91ea44a41f`; was `c23fa9920ad1dfea`). Diff: `$E/qa_runner_core.diff` (+15 lines net, 2 sites); the dispatched file: `$E/qa_runner_core.py.orig`.
- `bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py`: 2 tests and 1 helper added; diff `$E/qa_test_the_vendor_prefix.diff`; the dispatched file `$E/qa_test_the_vendor_prefix.py.orig`. No new test file.
- Measured over the whole archive (`python3 -B $E/qa_read_the_archive_both_ways.py $E/new_reader $E/qa_archive_repaired.json`, then compared):
  `dispatched reader -> repaired reader over 3737 answers: 11054 -> 11050 findings`, `names gone: 4` (exactly the 4 of (a)), `names new: 0`,
  `same name, other content (flaw_class aside): 0`, `lines said: 70 -> 70`. The table then reads, stand-in: 602 answers, 913 → 1,052 findings,
  141 new names, 2 gone; 78 of 602 answers gained a finding (0.1296, Wilson [0.1051, 0.1588]) in 23 of 30 runs. Real seats: unchanged.
- Tests, called function by function without pytest (`python3 -B $E/qa_call_the_tests_with_a_given_reader.py $PWD/bench/runner_core.py <test file>`, which hands over to `cc2`'s caller and adds a 4-line `capsys`; the 5 tests that need the class fixture `mod` by `python3 -B $E/qa_call_the_five_that_need_mod.py`), all 7 files of the check on a repair for `bench/runner_core.py`:
  vendor prefix 119 PASS · finding-id validation 24 PASS · field envelope 73 PASS + 5 PASS (`mod`) · lookups 9 PASS, 2 SKIP · fence truncation 10 PASS · described block 13 PASS · descriptions 13 PASS. **266 PASS, 0 FAIL, 2 SKIP, 0 UNRUN.**
  On the dispatched reader the 2 new tests: `{'PASS': 0, 'FAIL': 2}`.
- 2 deliberate breaks tried on copies, each noticed by its own test and by no other (`{'PASS': 1, 'FAIL': 1}` each). PROPOSED rows for `experimental_notes/data/deliberate_breaks_2026-12-23.json`, which I did not edit:
  1. file `bench/runner_core.py`; in the block under `# A WITHDRAWAL IS NO FINDING`, replace the `continue` that follows `WITHDRAWN\b', _title):` by `pass`; must be noticed by `test_a_withdrawal_headed_with_the_seats_own_name_is_no_finding`.
  2. file `bench/runner_core.py`; replace ` and re.search(r"F\d{2,4}\b", _bare))):` by `)):`; must be noticed by `test_the_seats_name_is_taken_off_an_envelope_only_before_a_finding_number`.

## WHAT THE PARENT SHOULD SAY TO THE BRIEF

- "These 145 are findings which the seats had declared": true of 141 (full count); sample 24 of 25 (0.9600, Wilson [0.8046, 0.9929]). The 4 that are not are a withdrawal (3) or a convergence declaration (1), each of which the round loop would REGISTER as a new finding. After the repair delivered here the figure is 141, and all 141 are declared.
- "81 of 602 stand-in answers gained a finding": 3 of the 81 gained only one of those 4; it is 78 of 602 (0.1296, Wilson [0.1051, 0.1588]) in 23 of 30 runs.
- The 36 names gone from the real seats: none was a finding (32 quoted JSON without words, 2 whole-answer fallbacks replaced by the declared findings, 2 renamed).
- Still lost in the form B20's seats write: 11 declared findings in 6 of 602 answers, 1 of them silent with a severity of 0.95.

## UNTESTED / not reached

- Nothing was run under pytest; every test was called as a function. The check command of `b20_settings_proposal_runner_core.json` therefore counts 1 more test file-wide (+2 tests) than its text says (260 passed): UNTESTED under pytest; by direct call 266 pass and 2 skip with the 4 `TestTheArchiveIsUnchanged` tests included, which the command leaves out.
- The edit moves lines in `bench/runner_core.py`: +10 below line 1239 and +15 below line 1884. No test or tool pins a line number there as data (grep: 2 comments only, `bench/tools/sim_dispatch_shim.py:331`, `scripts/what_v_bar_actually_counts_2026-11-10.py:187`); the project's note-citation check was NOT run.
- The round-loop consequence of A1 and A2 is worked out by mirroring lines 21119-21260 with the real `stem_signature` and `signature_similarity` on the archived registries; no run was played with these answers.
- Whether the stand-in seats' withdrawal can arrive in a 4th heading form my guard does not cover (lower case, or the word not first in the title): 0 such headings are read as findings in the archive after the repair (program count), so none is known.
- (d): my scan finds declaration-LIKE lines by 5 patterns; a declared finding written in a form none of them matches is not counted. The cause of the lost F004 in free_run1/r2_gemini-sim was not determined.
- Case 3 to 5 of (c) are made up; their rates in a live B20 are not measured.

## ADDED AFTER 21:04Z

**Final state. No further edit follows.**

| file | sha256, first 16 | last written (Z) | changed by me after 21:04Z? |
|---|---|---|---|
| `bench/runner_core.py` | `f10acd91ea44a41f` | 21:07:35 | written twice, and it is again byte for byte the file described above (see below) |
| `bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py` | `2536591c18f60adc` | 21:01:55 | NO |
| `bench/tests/test_finding_id_structural_validation.py` | `c3f81377861bde48` | 20:09:38 | never changed by me |
| `experimental_notes/data/deliberate_breaks_2026-12-23.json` | - | - | never edited by me |

**What I changed, in order, and why.**

1. Before 21:04Z the real path held the mint gate of `_apply_field_envelopes` in the form shown in `$E/qa_runner_core.diff` (`_bare = _strip_redundant_vendor_prefix(owner, model_id)`, then 1 `if`). I then ran `python3 -B scripts/break_it_on_purpose_2026-12-23.py --check` against the JSON as dispatched: `422 breaks in all, 1 lost`. The row lost was the author's `its own name costs it the finding, when a field names its owner`: its anchor, the 2 lines `if not _structurally_valid_fid(` / `_strip_redundant_vendor_prefix(owner, model_id)):`, was no longer in the file. That reddens the board without a fault, so:
2. At a second I did not record, after 21:04Z and before 21:06:57Z, I installed a 2ND FORM of the same gate at the real path, sha `e6c31828e50191f9` (file times that bound it: `$E/qa_archive_repaired.out` 21:06:29Z, the end of that form's archive read on the scratch copy, which by my notes came before the install; `$E/qa_tests_called_on_the_installed_reader.out` 21:06:49Z, the tests called on it at the real path): the author's 4 lines kept verbatim, and after them
   ```python
           if not _structurally_valid_fid(owner) and not re.search(
                   r"F\d{2,4}\b", _strip_redundant_vendor_prefix(owner, model_id)):
               continue
   ```
   Run on it before installing: archive read `11054 -> 11050 findings`, the same 4 names gone, 0 new, 0 changed, said `70 -> 70`; falsifier `qa_c_…` exit 0; the 7 test files 266 PASS, 2 SKIP, 0 FAIL.
3. `--check` then said `425 breaks in all, 2 lost`: `its own name costs it the finding, when a field names its owner: found 0 times in bench/runner_core.py` and `the seat's name is taken off any owner of a field: found 0 times in bench/runner_core.py`. The parent had at 21:05:59Z re-pointed the 1st and added the 2nd, both to fit the 1st form.
4. At 21:07:35Z I PUT THE 1ST FORM BACK, built again from `$E/qa_runner_core.py.orig` and the 2 blocks: sha `f10acd91ea44a41f`, the same as before 21:04Z. Why: the rows fit it and I may not edit the JSON.

**Anchors, in the final state: NONE is moved.** `--check` at 21:07:41Z: `425 breaks in all, 0 lost`; at 21:11:45Z: `426 breaks in all, 0 lost` (the JSON gained 1 row in between, not from me). The 2 anchors named in step 3 were lost only while the 2nd form was installed.

**A play that imported `bench/runner_core.py` between step 2 and 21:07:35Z read the 2nd form; taken at its widest that is 21:04Z to 21:07:35Z.** The 2 forms return the same thing: 1st = `V(owner) or (V(bare) and F(bare))`, 2nd = `V(bare) and (V(owner) or F(bare))`, equal whenever `V(owner)` implies `V(bare)`. Run inline at 21:12:31Z on the real `_structurally_valid_fid` and `_strip_redundant_vendor_prefix`, 16 seat names by generated owners: `4068 (seat, owner) pairs: the 2 forms of the gate differ on 0; an owner valid as written and invalid with the seat's name taken off: 0`. Generated owners, not a proof.

**Run on the final bytes, after 21:07:35Z** (each `python3 -B $E/qa_call_the_tests_with_a_given_reader.py $PWD/bench/runner_core.py bench/tests/<file>`):
```
test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py {'PASS': 119, 'FAIL': 0, 'SKIP': 0, 'UNRUN': 0}
test_finding_id_structural_validation.py {'PASS': 24, 'FAIL': 0, 'SKIP': 0, 'UNRUN': 0}
test_field_envelope_2026-10-04.py {'PASS': 73, 'FAIL': 0, 'SKIP': 0, 'UNRUN': 5}
qa_call_the_five_that_need_mod.py: {'PASS': 5, 'FAIL': 0}
test_descriptions_are_not_silently_cut_2026-08-31.py {'PASS': 13, 'FAIL': 0, 'SKIP': 0, 'UNRUN': 0}
test_falsifier_described_block_2026-09-09.py {'PASS': 13, 'FAIL': 0, 'SKIP': 0, 'UNRUN': 0}
test_falsifier_fence_truncation.py {'PASS': 10, 'FAIL': 0, 'SKIP': 0, 'UNRUN': 0}
test_the_runner_core_lookups_announce_2026-10-29.py {'PASS': 9, 'FAIL': 0, 'SKIP': 2, 'UNRUN': 0}
```
266 PASS, 0 FAIL, 2 SKIP, 0 UNRUN. Falsifier `python3 -B $E/qa_c_answers_the_new_reader_reads_worse.py`: exit 0, `NOT FALSIFIED` (`$E/qa_c_after_my_repair.out`).

**The 3 rows of the parent that touch my repair, each applied to a copy of the final file** (`$E/broken_row3`, `broken_row10`, `broken_row11`) and the 2 test files called on it, 21:09Z:
```
ROW 3  'its own name costs it the finding, when a field names its owner'  (5th field 'test_')
    vendor prefix {'PASS': 117, 'FAIL': 2, 'SKIP': 0, 'UNRUN': 0}
       FAIL  test_a_seats_own_full_name_is_read_like_the_short_one{'fmt': 'envelope'}
       FAIL  test_the_seats_name_is_taken_off_an_envelope_only_before_a_finding_number
ROW 10 "a withdrawal under the seat's own name is a finding again"
    vendor prefix {'PASS': 118, 'FAIL': 1, 'SKIP': 0, 'UNRUN': 0}
       FAIL  test_a_withdrawal_headed_with_the_seats_own_name_is_no_finding
ROW 11 "the seat's name is taken off any owner of a field"
    vendor prefix {'PASS': 118, 'FAIL': 1, 'SKIP': 0, 'UNRUN': 0}
       FAIL  test_the_seats_name_is_taken_off_an_envelope_only_before_a_finding_number
finding-id validation under each of the 3: {'PASS': 24, 'FAIL': 0, 'SKIP': 0, 'UNRUN': 0}
```
Each row is noticed by the test its 5th field names.

**Evidence files written after 21:04Z:** `$E/qa_runner_core.diff` (regenerated 21:07:35Z: 17 lines added, 2 removed), `$E/new_reader/bench/runner_core.py` (the final bytes), `$E/qa_c_after_my_repair.out`, `$E/broken_row3|10|11/`, `$E/broken2/` and `$E/authors_break3/` (breaks of the 2nd form, now of no use).

**UNTESTED after 21:04Z.**
- The archive was NOT read again with the final bytes after 21:07:35Z. `$E/qa_archive_repaired.json`, `qa_archive_repaired.out`, `qa_compare_repaired.out`, `qa_lists_repaired.json` and `qa_tests_called_on_the_installed_reader.out` were last written under the 2ND form; the 1st form, the same sha as the final file, gave the same comparison lines before 21:04Z (pasted under THE REPAIR, AS DELIVERED).
- The break rows were not played through the project's own script (it runs pytest); only `--check` was run.
- Which plays of the other fork, if any, fell into the window of step 2 to 21:07:35Z: not known to me.
