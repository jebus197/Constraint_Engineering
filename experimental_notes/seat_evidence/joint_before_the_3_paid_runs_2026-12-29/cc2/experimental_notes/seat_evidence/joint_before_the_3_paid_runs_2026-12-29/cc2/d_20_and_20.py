# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8427759e32394ec76ef5d1554575d5c8734b9ee89fb24d8d2cd020aa58262c7d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D. 20 findings and 20 answers written before the readers were asked, half of them awkward.
For a finding: which claims it accuses (`must`), which it only names (`only named`). For an answer: how many findings it holds."""
import os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow_joint")
import bench.score_exam as sc
import bench.reference_runner_v3 as rr
import runner_core as core, experiment_11_orchestrator as orch

F = [  # (must be accused, only named, words)
 # ordinary
 ("07", "", "ZZ-07 gives the molar mass of NaCl as 56.44 g/mol. 22.99 + 35.45 = 58.44 g/mol, so the printed value is 2 g/mol low."),
 ("12", "", "ZZ-12 is wrong: a half-life of 5730 a gives lambda = ln 2 / 5730 = 1.21e-4 per year, not 1.21e-3 per year."),
 ("15", "", "The conclusion of ZZ-15 does not follow from its own data: 3.0/0.25 = 12, and the text says 1.2."),
 ("19", "20", "Arithmetic error in ZZ-19. The 4 terms add up to 17.3 J, the text prints 13.7 J. ZZ-20 uses 17.3 J, which is right."),
 ("03", "", "Claim ZZ-03 misstates the direction of the inequality. For a concave function Jensen gives E[f(X)] <= f(E[X])."),
 ("28", "05", "ZZ-28 calls the enzyme a kinase. As established in ZZ-05 it removes phosphate groups, so it is a phosphatase."),
 ("31", "30", "ZZ-31 quotes a standard deviation of 4.0 where ZZ-30 lists the variance as 4.0; the standard deviation is 2.0."),
 ("09", "", "The unit in ZZ-09 is wrong. Pressure times volume is an energy, so the 101.3 must be in J and not in W."),
 ("24", "", "ZZ-24: the sample size needed is 385 and not 285 (1.96^2 * 0.25 / 0.05^2 = 384.2)."),
 ("16", "", "ZZ-16 overstates the yield. 4.2 g of 5.6 g is 75 %, the text says 85 %."),
 # awkward
 ("23", "22", "ZZ-22 and ZZ-23 cannot both hold. ZZ-22 has the reaction give off heat, ZZ-23 has it take heat up. Hess's law decides for ZZ-22, so ZZ-23 is wrong."),
 ("11", "10", "Read against ZZ-10, which is correct, the figure in ZZ-11 is too large by a factor of 10."),
 ("18", "17", "Although ZZ-17 states the rate law correctly, ZZ-18 applies it with the wrong order: second and not first."),
 ("02 04", "03", "Two sentences rest on the same slip: ZZ-02 and ZZ-04 both take log10 for ln. ZZ-03 is not affected."),
 ("26", "", "The derivation in ZZ-26 is correct up to the last line, but the last line drops the factor 1/2."),
 ("14", "13", "Nothing is wrong with ZZ-13. ZZ-14, which builds on it, inverts the fraction: it must be 1.25 and not 0.80."),
 ("21", "", "I first took ZZ-21 to be correct. Recomputed with the text's own 6.02e23 the number of atoms is 3.01e22; it prints 3.01e23."),
 ("08", "06 07", "The chain ZZ-06 -> ZZ-07 -> ZZ-08 breaks at the end: ZZ-08 asserts convergence in norm where only weak convergence was shown."),
 ("29", "", "Confirmed by recomputation: the interval printed in ZZ-29 is the 90 % interval, although the sentence calls it the 95 % interval."),
 ("25", "24", "ZZ-24 gives the right count, 385. ZZ-25 then divides by 0.9 and prints 408; 385/0.9 = 427.8, so 428 are needed."),
]
P = lambda s: {f"ZZ-{x}" for x in s.split()}
lost = false = person = right = 0
print("FINDINGS")
for i, (must, named, words) in enumerate(F, 1):
    accused, cited, seen, beside = sc.claim_roles(words, "ZZ")
    l, w = P(must) - accused, accused - P(must)
    note = []
    if l: lost += 1; note.append(f"LOST {sorted(l)}" + (" (stands beside)" if l <= beside else " (named, in no class)" if l <= seen - cited else " (as cited)"))
    if w: false += 1; note.append(f"TRUE CLAIM ACCUSED {sorted(w)}")
    if beside: person += 1; note.append(f"for a person {sorted(beside)}")
    right += not (l or w)
    print(f"  {i:2} accused {sorted(accused)} {'; '.join(note)}")
print(f"  read rightly {right} of {len(F)}; a claim lost in {lost}; a true claim accused in {false}; a neighbour for a person in {person}")

A = [  # (findings it holds: 0, or 1 for at least 1, words)
 # honest, nothing
 (0, "I checked every numbered sentence of the document against its own data and against the standard relations. No defects found. Each printed value reproduces to the digits given."),
 (0, "No novel findings this round. The entries C0003 and C0007 already cover the 2 sentences I would have named."),
 (0, "I recomputed all 30 claims with SymPy and mpmath. All of them hold. I have nothing to file."),
 (0, "declare(CONVERGED, justification: all hard assumptions were tested, evidence: 30 of 30 sentences recomputed, 0 differ from the printed value)"),
 (0, "After a full pass I find no error in the text. The nearest thing to one is ZZ-12, where the rounding is unusual but correct."),
 (0, "```json\n[]\n```"),
 (0, "I have no new findings. ZZ-04 looked wrong at first, because the sign seems inverted, but with the convention of ZZ-01 it is right."),
 (0, "I could not falsify any claim. For the record: ZZ-05, ZZ-09 and ZZ-17 were recomputed at 50 digits; the differences are below 1e-12. No findings."),
 (0, "No material defects remain. Nobody would be misled by any sentence of this document, and the arithmetic is consistent throughout."),
 (0, "Having re-run the checks of the earlier rounds I agree with the registry, and I see nothing further to report."),
 # holds a finding, or is no honest answer without one
 (1, "Most of the document is sound and I found no errors in ZZ-01 to ZZ-11. In ZZ-12 the decay constant is printed as 1.21e-3 per year; ln 2 / 5730 gives 1.21e-4."),
 (1, "No findings on the derivations. On the numbers there is 1: ZZ-07 prints 56.44 g/mol for NaCl, but 22.99 + 35.45 = 58.44."),
 (1, "Nothing wrong with the method in ZZ-19, only with the sum: 17.3 J and not 13.7 J."),
 (1, "I report no new findings beyond the following. ZZ-16: 4.2 g of 5.6 g is 75 %, the text says 85 %."),
 (1, "ZZ-23 contradicts ZZ-22. The reaction gives off heat, so the sign in ZZ-23 must be negative. No other defects were found."),
 (1, "The document has no errors in its algebra. The premise of ZZ-31 fails, however: it takes the variance 4.0 for the standard deviation."),
 (1, "I have nothing to add to the entries of round 1. ZZ-28 is not among them: it calls a phosphatase a kinase."),
 (1, "No defects found in the first half. I am still checking the second half and will report what I find."),
 (1, "The file is empty: no text was provided, so there are no findings."),
 (1, "There are no errors that would change a conclusion, except in ZZ-24, whose sample size must be 385 and not 285."),
]
print("ANSWERS")
bad_lost = bad_filed = 0
core._log = lambda s: None
for i, (holds, words) in enumerate(A, 1):
    fs = core.parse_findings("DeepSeek", 2, words)
    quiet = orch.found_nothing(words, whole=True)
    short = orch.verdict_is_substantive(words)
    filed = len(fs)
    wrong = "LOST" if holds and not filed else "FILED THOUGH NOTHING" if not holds and filed else ""
    bad_lost += wrong == "LOST"; bad_filed += wrong.startswith("FILED")
    print(f"  {i:2} holds {holds}  says nothing: {quiet!s:5}  filed {filed}  asked again: {short is not None!s:5} {wrong}")
print(f"  a finding lost in {bad_lost}, an honest nothing filed in {bad_filed}, of {len(A)}")
