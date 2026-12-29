# Pre-Registration: What Is Critical in a Run That Uses a Published Scale

Written 29 December 2026, 03:48 GMT. **FROZEN from the commit that brings this file in, which comes before any dispatch of the experiments 53, 50 and 51.** A later change is a new file with a date of its own.

## Which runs it governs

It governs every run whose settings file switches `domain_cut_enforced` on. The first 3 are the control without planted faults (experiment 53), the physics exam (experiment 50) and the biology exam (experiment 51). Every other run stays under `CRITICAL_DEFINITION_PREREG_2026-05-18.md`, and that file is not changed.

## Why the file of May was not enough

The file of May decides by 1 number for every subject, `severity >= 0.7`. That number is where "High" begins in CVSS, a scale for security flaws in software, divided by 10. Reviewers filed numbers and named no scale, so 0.7 meant something else in each subject and nobody could check it. The founder ruled on 26 November 2026: "Replace it now. But make sure you replace it with the previously agreed severity calulation and do not use the now defunct 0.7 cut again."

## The definition

A finding is **critical** if its consequence lies at or above the critical level of the run's published scale. The consequence is how bad it is if somebody acts on the reviewed text as it stands.

| subject | published scale | its levels, mildest first, as a reviewer writes them | critical from |
|---|---|---|---|
| engineering | AIAG-VDA FMEA severity 1-10 (1st Edition, 2nd Printing, 2022) | 0.1 (1 no effect); 0.2 (2-3 very minor to minor); 0.4 (4-6 moderate); 0.7 (7-8 high); 0.9 (9-10 safety or regulatory) | 0.7 (7-8 high) |
| software | CVSS v4.0 base score | 0.0 (None 0.0); 0.01 (Low 0.1-3.9); 0.4 (Medium 4.0-6.9); 0.7 (High 7.0-8.9); 0.9 (Critical 9.0-10.0) | 0.7 (High 7.0-8.9) |
| biology | CTCAE v6.0 grade | 0.2 (Grade 1 mild); 0.4 (Grade 2 moderate); 0.6 (Grade 3 severe or medically significant but not immediately life-threatening); 0.8 (Grade 4 life-threatening consequences); 1.0 (Grade 5 death related to AE) | 0.6 (Grade 3 severe or medically significant but not immediately life-threatening) |
| chemistry | GHS health hazard category (Rev. 11, 2025) | 0.2 (Category 5); 0.4 (Category 4); 0.6 (Category 3); 0.8 (Category 2); 1.0 (Category 1) | 0.8 (Category 2) |

The decimals are codes. They carry the order of the levels and nothing else: 0.8 is graver than 0.4, and not twice as grave.

Physics, mathematics, statistics, information science and logistics have no scale of their own, and neither has a text that crosses subjects. Such a run takes the scale of the work that its text serves, named in the settings as `severity_application`. A run for which neither names a scale does not start.

**The experiments 53, 50 and 51 all use the engineering scale, critical from 7.** With the same scale in all 3, the control can be compared with the exams. The clinical scale of biology grades harm to a patient, and the text of experiment 51 is not clinical.

## How a finding gets its severity

1. The reviewer states 1 level, by code and name. Where the 2 disagree, the graver counts.
2. The finding's own test works the level out and prints 2 lines: the level of the text as it stands, and the level with the right value. The harness runs the test itself, and it reads the 2 lines only where this run shows the fault.
3. The result is 1 of 3 states. `proven`: the test works out the level that was stated, and a milder one for the right value. `differs`: it works out another level, and the graver of the 2 counts. `asserted`: it prints no level, or none that depends on the value in dispute.
4. So a proof can raise a severity that was stated, and never lower it.
5. An `asserted` severity counts as stated and is marked, and its author is told what is missing. If it were left out, a critical finding without this proof would hold nothing up. If each of them were taken for critical, no run could end.
6. A finding that states no severity stands at the critical level until its severity is worked out. An unknown severity is not a mild one. Once its test has worked a level out, that level counts, a milder one too, because nobody had stated another.
7. 1 rule lowers a severity. A finding whose own words say that the fault needs a condition which does not occur counts below critical. The rule applies only where the finding's test has fired and the arithmetic of its remaining risk can be reproduced, and never to a finding filed as one of safety, security, data loss or core function.

## What it changes in the reading of a result

- Wrong and critical are 2 different things here. The 1st clause of May calls every wrong result critical. Under this file a wrong result with a mild consequence is a finding below the critical level. It still stands in the register and still has to be proven. The pass mark of the exams takes it like any other finding, because that mark does not look at severity.
- The number of critical findings of a run under this file cannot be compared with that of a run under the file of May.
- Few findings of an exam may reach the critical level. The curve of critical findings then falls quiet early, and the 2nd gate decides when the run may end: among other things it allows at most 2 new entries in a round, whatever their severity, in 3 rounds running. Both gates have to agree.
- The report gives the curve at 6 cuts from 0.5 to 0.8: the 4 that the file of May asks for, and 0.65 and 0.75. On the engineering scale the cuts up to 0.7 take in the levels from 7 on, and 0.75 and 0.8 take in 9 and 10 only. By the bands of the handbook 7 and 9 are both defensible. 7 is fixed here before any result is known, and a reader can see what 9 would have given.

## Binding conditions

- This file is committed before the 1st run that it governs, and is not edited afterwards.
- Neither the scale nor its critical level changes between the 3 runs.
- Convergence is worked out on the settled register, never on its state in the middle of a round.
- The curve of all findings, whatever their severity, is reported beside that of the critical ones.
- The report of each run says how many severities are proven, how many differ and how many stand on their author's word (`severities_worked_out`), and it names each of the last kind (`severities_not_worked_out`).
- The report holds the run's scale, the codes of its levels and the origin of its cut, so that a hostile reader can work the verdict out again.

## Where it is carried out

`bench/ordinal_gate.py` takes the scales from `bench/cdsfl_registry/domain_manifest.toml`. `bench/reference_runner_v3.py` asks the reviewers for the levels, runs the tests and compares. `bench/tests/test_the_domain_cut_enforcement_can_be_turned_on_2026-11-26.py` fails if the table above and the scales of the harness ever part.

Written under CDSFL note standard v2.0 (26 November 2026).
