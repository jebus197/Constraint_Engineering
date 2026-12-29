"""Severity must be a calculation, not a vote. Founder ruling, 2026-09-06.

THE FOUNDER'S QUESTION, verbatim: "If a model can demonstrably be shown to be
using the mathematical model (and tools) to calculate severity, then is that
really a vote? ... The difference is I think in requiring the models to provide
worked proofs in all cases."

It is a better fix than the one it replaced. The earlier proposal swapped the
model's float for a consequence-class rubric lookup, but the rubric was measured
against the number and agrees no better than chance (kappa = -0.0227, Fisher
p = 0.78) -- a different oracle, not a better one. A worked proof instead makes
the number RECOMPUTABLE, which is what separates arithmetic from assertion.

THE CHECK ALREADY EXISTED AND DECIDED NOTHING. `validate_round_rk` re-derived R_k
from each model's stated parameters and graded it; its own docstring said
"Advisory only -- logs WARN/FAIL but never rejects findings", the result built one
log line and was discarded, and the round prompt meanwhile told every model
"Findings missing any section will be rejected."

AND THE CHECK ITSELF WAS MISREADING THE MODELS. Measured over the archive with
the shipped code: 34 of 128 CORROBORATION sections scored FAIL, and the 3 largest
discrepancies all recomputed to exactly 1.0 while the model's own arithmetic was
correct to 3 decimals. The parameter reader could not cross a newline, so a model
writing the working the directive ORDERS it to show --

    nu_eff = 1 - (1 - nu_b)*(1 - (1 - S_k)*nu_f)
           = 1 - 0.97*(1 - 0.05*0.07)
           = 0.03340

-- had its nu_eff read as the leading 1. That forces R_k = 1.0 and grades the
model FAIL for the runner's own reading. The check punished compliance.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).resolve().parents[2]
for _p in (str(REPO), str(REPO / "bench")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import reference_runner_v3 as R  # noqa: E402
from bench.dm._feedback import build_feedback_records, build_feedback_sections  # noqa: E402
from bench.dm._rk_proof import build_proof_requests  # noqa: E402
from bench.dm._types import Finding  # noqa: E402


# --------------------------------------------------------------------------
# 1. The reader: real shapes taken from real archived responses.
# --------------------------------------------------------------------------

ALIGNED_BLOCK = """R_old = 0.50
η     = 0.90
d     = 0.95
p     = 0.90
S_k   = 0.95
ν_b   = 0.03
ν_f   = 0.07

q = η·d·p
  = 0.90 × 0.95 × 0.90
  = 0.7695

R_det = R_old·(1 − q) / (1 − q·R_old)
      = 0.18732

R_base = S_k·R_det + (1 − S_k)·R_old
       = 0.20296

ν_eff = 1 − (1 − ν_b)·(1 − (1 − S_k)·ν_f)
      = 1 − 0.97·(1 − 0.05×0.07)
      = 1 − 0.97·0.9965
      = 0.03340

R_k = R_base·(1 − ν_eff) + ν_eff
    = 0.20296·0.96660 + 0.03340
    = 0.22957
"""

DENSE_ONE_LINE = (
    "R_old=0.50, η=0.80, d=0.70, p=0.70, S_k=0.80, ν_b=0.03, ν_f=0.10. "
    "q=η×d×p=0.80×0.70×0.70=0.392. "
    "R_det=0.50×(1-0.392)/(1-0.392×0.50)=0.304/0.804=0.378. "
    "R_base=0.80×0.378+(1-0.80)×0.50=0.402. "
    "ν_eff=1-(1-0.03)×(1-(1-0.80)×0.10)=1-0.97×0.98=0.049. "
    "R_k=0.402×(1-0.049)+0.049=0.432. "
    "S*=((0.03+0.10-0.03×0.10)-(0.392×0.50))/(0.10×(1-0.03))=-0.711, "
    "so S_k=0.80 is above break-even."
)

S_STAR_TRAP = """R_old=0.50, η=0.90, d=0.85, p=0.80, S_k=0.90, ν_b=0.04, ν_f=0.12
q = 0.90 × 0.85 × 0.80 = 0.612
R_det = 0.50 × (1 − 0.612) / (1 − 0.612 × 0.50) = 0.280
R_base = 0.90 × 0.280 + 0.10 × 0.50 = 0.302
ν_eff = 1 − (1 − 0.04) × (1 − (1 − 0.90) × 0.12) = 1 − 0.96 × 0.988 = 0.051
R_k = 0.302 × (1 − 0.051) + 0.051 = 0.338
S* check: S_k=0.90 > S* ≈ 0.08 → fix is above break-even. Accepted.
"""


def test_the_multi_line_working_the_directive_demands_now_reads_correctly():
    """The headline regression. Before the fix nu_eff read as 1, R_k recomputed
    to exactly 1.0, and a correct model was graded FAIL."""
    assert R._rk_stated_value(R._RK_RE_NU_EFF, ALIGNED_BLOCK) == pytest.approx(0.0334)
    status, model_rk, recomputed = R._validate_rk_computation(ALIGNED_BLOCK)
    assert recomputed != pytest.approx(1.0), "the exactly-1.0 signature is back"
    assert model_rk == pytest.approx(0.22957)
    assert status == "PASS", f"got {status}: model {model_rk}, recomputed {recomputed}"


def test_the_dense_single_line_form_reads_its_own_R_k_not_the_trailing_S_k():
    """The statement ran on past its answer into the next sentence, so R_k came
    back as 0.80 -- the model's S_k -- and nu_eff came back as nothing."""
    assert R._rk_stated_value(R._RK_RE_NU_EFF, DENSE_ONE_LINE) == pytest.approx(0.049)
    status, model_rk, recomputed = R._validate_rk_computation(DENSE_ONE_LINE)
    assert model_rk == pytest.approx(0.432), f"read {model_rk}, not the stated R_k"
    assert status in ("PASS", "WARN"), f"got {status}, recomputed {recomputed}"


def test_S_k_is_the_declared_parameter_not_the_threshold_it_is_compared_against():
    """'S* check: S_k=0.90 > S* = 0.08' made S_k read as 0.08 and turned 6
    correct sections into FAILs when the reader took the LAST occurrence."""
    assert R._rk_stated_value(R._RK_RE_SK, S_STAR_TRAP) == pytest.approx(0.90)
    status, model_rk, recomputed = R._validate_rk_computation(S_STAR_TRAP)
    assert status == "PASS", f"got {status}: model {model_rk}, recomputed {recomputed}"


def test_a_formula_with_no_evaluated_result_states_nothing():
    """Mining an operand out of an unevaluated expression is how the earlier
    reader produced accusations against arithmetic no model wrote."""
    assert R._rk_stated_value(
        R._RK_RE_NU_EFF, "nu_eff = 1 - (1-nu_b)*(1-(1-S_k)*nu_f)") is None


def test_a_comma_separated_list_reads_each_parameter_as_its_own():
    line = "R_old=0.50, η=0.90, d=0.80, p=0.70, S_k=0.95, nu_b=0.02, nu_f=0.05"
    assert R._rk_stated_value(R._RK_RE_R_OLD, line) == pytest.approx(0.50)
    assert R._rk_stated_value(R._RK_RE_SK, line) == pytest.approx(0.95)


def test_the_reader_is_load_bearing_and_this_suite_is_not_vacuous():
    """REVERT TEST. Restore the pre-fix single-line semantics and prove the
    aligned block goes back to recomputing exactly 1.0. Without this the tests
    above could pass against a reader that never changed."""
    m = R._RK_RE_NU_EFF.search(ALIGNED_BLOCK)          # the OLD extraction
    old_value = float(m.group(1))
    assert old_value == 1.0, "the pre-fix reader no longer reproduces its own bug"
    R_old, q, sk = 0.50, 0.7695, 0.95
    R_det = R_old * (1 - q) / (1 - q * R_old)
    R_base = sk * R_det + (1 - sk) * R_old
    old_recomputed = max(0.0, min(1.0, R_base * (1 - old_value) + old_value))
    assert old_recomputed == pytest.approx(1.0), (
        "the old reader's signature failure was recomputed == exactly 1.0")


#: The layout of ChatGPT and Codex in the paid runs of July (round 5 of exp43): the block above, but with a plain hyphen
#: for the minus. Behind "nu_eff =" no value stood on the same line, and the sum of R_k was taken for nu_eff.
WITH_A_HYPHEN = """R_old = 0.50
η = 0.88
d = 0.90
p = 0.80
q = η · d · p
  = 0.88 · 0.90 · 0.80
  = 0.6336

R_det = R_old · (1 - q) / (1 - q · R_old)
      = 0.1832 / 0.6832
      = 0.2681

S_k = 0.82
ν_b = 0.04
ν_f = 0.16

ν_eff = 1 - (1 - ν_b) · (1 - (1 - S_k) · ν_f)
      = 1 - 0.96 · (1 - 0.18 · 0.16)
      = 1 - 0.932352
      = 0.067648

R_base = S_k · R_det + (1 - S_k) · R_old
       = 0.3098

R_k = R_base · (1 - ν_eff) + ν_eff
    = 0.3098 · 0.932352 + 0.067648
    = 0.3564
"""
#: CC2 on 2026-12-29, in the 1st genuine round under today's program: 4 of its 12 sums got a false remark.
WITH_A_REMARK = """R_old=0.50, η=1.00, d=0.92, p=0.80, S_k=0.90, ν_eff=0.0347 (from ν_b=0.02, ν_f=0.15)
q = 1.00×0.92×0.80 = 0.736
R_det = 0.50×(1 - 0.736) / (1 - 0.736×0.50) = 0.2089
R_base = 0.90×0.2089 + (1 - 0.90)×0.50 = 0.2380
R_k = 0.2380×(1 - 0.0347) + 0.0347 = 0.264
"""
_GIVEN = "R_old=0.50, η=0.80, d=0.90, p=0.85, "


@pytest.mark.parametrize("name, text, nu_eff", [
    ("the sum over several lines, with a plain hyphen", WITH_A_HYPHEN, 0.067648),
    ("a remark in brackets behind the value", WITH_A_REMARK, 0.0347),
    ("nu_b and nu_f, as the directive asks, and no nu_eff",
     _GIVEN + "S_k=0.90, ν_b=0.02, ν_f=0.15\nR_k = 0.3258", 0.0347),
    ("dots between the quantities", "R_old=0.50 · η_int=0.80, c_ext=0 → η_combined=0.80 · d=0.90 (2 of 2 probes) · "
     "p=0.85 · S_k=0.90 · ν_eff=0.0347 · **R_k=0.3258**", 0.0347),
    ("names in backticks, a bullet each", "- `R_old` = 0.50 (prior)\n- `η` = 0.80\n- `d` = 0.90\n- `p` = 0.85\n"
     "- `S_k` = 0.90\n- `ν_eff` = 0.0347\n- `R_k` = 0.3258", 0.0347),
    ("a product with a word in it", _GIVEN + "S_k = A·E = 1 × mean(probe quiet = 1, no new errors = 1, rest = 0.7) = "
     "0.90, ν_eff=0.0347\nR_k = 0.3258", 0.0347),
    ("the difference named behind the sum", _GIVEN + "S_k=0.90, ν_eff=0.0347\nR_k = 0.3258\nΔR = R_old − R_k = 0.1742",
     0.0347),
    ("a colon behind each name, as DeepSeek writes", "- **R_old:** 0.50 (default prior).\n- **η (novelty):** 0.80. Not yet in the registry.\n"
     "- **d**: 0.90\n- **p**: 0.85\n- **S_k:** 0.90. A single line.\n- **ν_b:** 0.02\n- **ν_f:** 0.15\n- **R_k = 0.3258**", 0.0347),
    ("the rows of a table", "| R_old | 0.50 |\n| η | 0.80 |\n| d | 0.90 |\n| p | 0.85 |\n| S_k | 0.90 |\n| ν_eff | 0.0347 |\n| **R_k** | **0.3258** |",
     0.0347),
    ("an answer in JSON, as Gemini writes in round 0", '": "' + _GIVEN + 'S_k=0.90, ν_eff=0.0347\\nR_base = 0.3016\\nR_k = 0.3016 × '
     '(1 - 0.0347) + 0.0347 = 0.3258",\n    "ADMISSIBILITY"', 0.0347),
    ("TeX", "$R_{old} = 0.50$\n$\\eta = 0.80$, $d = 0.90$, $p = 0.85 \\rightarrow q=0.80\\times0.90\\times0.85=0.612$\n$S_k = 0.90$\n$\\nu_b = 0.02, \\nu_f = 0.15 "
     "\\rightarrow \\nu_{eff} = 0.0347$\n$R_k = 0.3258$", 0.0347),
    ("a count behind a name in front of its value", "- η: new because c_ext = 0\n- d: 2 readings of 2 agree\n- p: 12 probes ran\n" +
     _GIVEN + "S_k=0.90, ν_eff=0.0347\nR_k = 0.3258", 0.0347),
    ("a sum that replaces an earlier one", _GIVEN + "S_k=0.90, ν_eff=0.0347\nR_k = 0.3258\n(Supersedes the prior "
     "R_k=0.4100, which did not reproduce.)", 0.0347),
    # 23 of the 629 remarks on the stored answers (seat `fable`, 2026-12-29): the last value named was taken for the result
    ("the value it replaces, named behind the sum as CC2 wrote it", _GIVEN + "S_k=0.90, ν_eff=0.0347\nR_k = 0.3258\n"
     "Previously stated R_k = 0.4100; my own inputs do not give that.", 0.0347),
    ("the case without a fix, worked out behind the sum", _GIVEN + "S_k=0.90, ν_eff=0.0347\nR_k = 0.3258\n"
     "Without a fix the chain is S_k = 0 → R_base = 0.5000 → **R_k = 0.5750**.", 0.0347),
    ("the round before, named behind the sum", _GIVEN + "S_k=0.90, ν_eff=0.0347\nCorrected: R_k = 0.3258 "
     "(round 0 gave R_k = 0.4100 in error).", 0.0347),
])
def test_a_right_sum_passes_however_it_is_written(name, text, nu_eff):
    """A sum called wrong is asked for again in the next round, and a mild finding is not released by it."""
    status, stated, again = R._validate_rk_computation(text)
    assert status == "PASS", f"{name}: {status}, stated {stated}, recomputed {again}, read {R._rk_sum(text)}"
    assert R._rk_sum(text)["nu_eff"] == pytest.approx(nu_eff, abs=1e-4)


@pytest.mark.parametrize("text, status", [
    # the line that the instructions showed until 26 December: no Bayesian denominator, no (1 - nu_eff)
    (_GIVEN + "S_k=0.90, ν_eff=0.05\nR_k = 0.50×(1 - 0.612)×0.90 + 0.05 = 0.2246", "FAIL"),
    (_GIVEN + "S_k=0.90, ν_eff=0.0347\nR_k = 0.35", "WARN"),
    # what was never stated cannot be held against the author
    (_GIVEN + "S_k=0.90\nR_k = 0.33", "SKIP"),
    # a verdict without a fix states no S_k: R_det alone, or with the re-injection
    (_GIVEN + "S_k=N/A (no fix), ν_eff=0.02\nR_k = 0.2795", "PASS"),
    (_GIVEN + "S_k=N/A (no fix), ν_eff=0.02\nR_k = 0.2795×0.98 + 0.02 = 0.2939", "PASS"),
    (_GIVEN + "S_k=N/A (no fix), ν_eff=0.02\nR_k = 0.41", "SKIP"),
    # a forecast that happens to be the right sum rescues no wrong result, and neither does a 2nd wrong value
    (_GIVEN + "S_k=0.90, ν_eff=0.0347\nR_k = 0.4300\nIf the fix lands next round, R_k = 0.3258.", "FAIL"),
    (_GIVEN + "S_k=0.90, ν_eff=0.0347\nR_k = 0.4300\nPreviously stated R_k = 0.4100.", "FAIL"),
])
def test_a_wrong_sum_is_still_called_wrong_and_an_unstated_input_is_not_held_against_it(text, status):
    assert R._validate_rk_computation(text)[0] == status, R._rk_sum(text)


def test_a_remark_on_a_sum_names_what_was_read_from_it():
    """The author does not see its last answer again: without them it cannot tell its own slip from a misreading."""
    finding = Finding(finding_id="F1", model_id="Codex", round_idx=0, flaw_class=1, severity=0.4, abstraction_index=0.5,
                      description="the ratio is wrong", proposed_fix="0.356")
    wrong = "FINDING_ID: F1\nCORROBORATION:\n" + _GIVEN + "S_k=0.90, ν_eff=0.05\nR_k = 0.2246\nVERIFIED: TRUE"
    read = {}
    rows = R.validate_round_rk([finding], {"Codex": wrong}, read)
    assert rows["Codex"][0][1] == "FAIL"
    assert read == {"F1": "R_old 0.5, q 0.612, S_k 0.9, nu_eff 0.05, R_k 0.2246"}
    nothing_else = SimpleNamespace(cell_verdicts={}, final_verdicts={}, rejected_findings=[])
    records = build_feedback_records(round_idx=0, findings=[finding], immune_result=nothing_else,
                                     rk_validation=rows, rk_read=read)
    said = build_feedback_sections(records, round_idx=1)["Codex"]
    assert "you reported 0.22" in said and "READ FROM YOUR SUM: R_old 0.5, q 0.612, S_k 0.9, nu_eff 0.05, R_k 0.2246." in said


# --------------------------------------------------------------------------
# 2. The enforcement: an unproven severity may never make the gate looser.
# --------------------------------------------------------------------------

def test_proof_status_reading():
    assert R.severity_is_proven({"severity_proof": {"status": "PASS"}}) is True
    assert R.severity_is_proven({"severity_proof": {"status": "WARN"}}) is True
    assert R.severity_is_proven({"severity_proof": {"status": "FAIL"}}) is False
    assert R.severity_is_proven({"severity_proof": {"status": "SKIP"}}) is False
    assert R.severity_is_proven({}) is False, "no proof is not a proof"
    assert R.severity_proof_status({}) == "ABSENT"


class _Reg:
    def __init__(self, entries): self.entries = entries


def _eligible_entry(proof_status):
    """Demotion-eligible by every existing criterion, differing only in proof."""
    e = {
        "severity": 0.85,
        "status": "OPEN",
        "falsifier_verdict": "CONFIRMED",
        "latent": True,
        "finding_category": "performance",
    }
    if proof_status is not None:
        e["severity_proof"] = {"status": proof_status}
    return e


class _Cfg:
    severity_calibration_enabled = True
    severity_calibration_floor = 0.69


def test_a_proven_severity_can_be_demoted():
    reg = _Reg({"C0001": _eligible_entry("PASS")})
    n = R._apply_severity_calibration(reg, _Cfg(), 3)
    assert n == 1
    assert reg.entries["C0001"]["severity"] < R.CRITICAL_SEVERITY_THRESHOLD


@pytest.mark.parametrize("proof", ["FAIL", "SKIP", None])
def test_an_unproven_severity_cannot_buy_a_demotion(proof):
    """Demotion is the one place the number makes the gate LOOSER: it lifts a
    blocking critical out of the count. An unrecomputable number must not do
    that, or a model could clear the gate by omitting its arithmetic."""
    reg = _Reg({"C0001": _eligible_entry(proof)})
    n = R._apply_severity_calibration(reg, _Cfg(), 3)
    assert n == 0, f"an entry with proof={proof} was demoted"
    assert reg.entries["C0001"]["severity"] == pytest.approx(0.85), "severity moved"
    assert reg.entries["C0001"]["severity"] >= R.CRITICAL_SEVERITY_THRESHOLD, (
        "the finding stopped counting as a blocking critical")


def test_the_guard_is_one_directional_and_never_clears_a_finding():
    """The enforcement must not delete findings: a defect reported without a
    proof may still be a real defect. It keeps its severity and its status."""
    reg = _Reg({"C0001": _eligible_entry("FAIL")})
    R._apply_severity_calibration(reg, _Cfg(), 3)
    assert "C0001" in reg.entries
    assert reg.entries["C0001"]["status"] == "OPEN"


# --------------------------------------------------------------------------
# 3. The route-back: the model is told, in its own numbers.
# --------------------------------------------------------------------------

def test_the_request_names_the_finding_and_both_numbers():
    out = build_proof_requests([("C0007", "FAIL", 0.23, 1.0)])
    assert "C0007" in out
    assert "0.2300" in out and "1.0000" in out
    assert "0.7700" in out, "the model should see the size of the discrepancy"
    assert "withdraw" in out.lower(), "withdrawal must be offered as legitimate"
    assert "unless its own test has\nconfirmed it" in out, "and never for a proven finding"
    # In a run with a severity scale the severity is worked out elsewhere, and this asked for it a 2nd time (2026-12-29).
    assert out.startswith("THE ARITHMETIC OF R_k IS MISSING") and "SEVERITY PROOF" not in out


def test_a_wrong_sum_is_settled_by_its_own_test_alone():
    """The request said that such a finding cannot be closed; 5 of the orchestrator run were (2026-12-26)."""
    assert "Until the arithmetic reproduces, only its own test can settle it." in build_proof_requests(
        [("C0007", "FAIL", 0.23, 1.0)])
    reg = R.FindingRegistry()
    for i in range(3):
        reg.register(R.Finding(finding_id=f"F{i}", model_id="CC2-SIM", round_idx=0, flaw_class=1, severity=0.4,
                               abstraction_index=0.5, description=f"fault number {i}"), "CC2-SIM")
    wrong, tested, right = reg.entries.values()
    for e in reg.entries.values():
        e.update(status="UNCONFIRMED", severity_proof={"status": "FAIL"}, falsifier_code="assert 1",
                 falsifier_verdict="ERROR")
    right["severity_proof"] = {"status": "PASS"}
    tested["falsifier_verdict"] = "CONFIRMED"
    assert reg.blocking_entry_ids(1) == [wrong["canonical_id"]]


def test_the_example_every_reviewer_is_shown_is_right():
    """It showed 0.32 for 8 months where the model gives 0.51, a sum that this check calls wrong."""
    status, stated, computed = R._validate_rk_computation(R.RK_EXAMPLE)
    assert (status, stated) == ("PASS", 0.453) and computed == pytest.approx(0.453, abs=5e-4)
    q = 0.80 * 0.70 * 0.60
    found = 0.50 * (1 - q) / (1 - q * 0.50)
    base = 0.75 * found + 0.25 * 0.50
    for name, value in (("q", q), ("R_det", found), ("R_base", base), ("R_k", base * 0.95 + 0.05)):
        [line] = [ln for ln in R.RK_EXAMPLE.splitlines() if ln.strip().startswith(name + " =")]
        assert float(line.rsplit("=", 1)[1]) == pytest.approx(value, abs=5e-4), line


def test_no_requests_produces_no_section():
    assert build_proof_requests([]) == ""


def test_the_request_is_capped_and_says_how_many_it_did_not_show():
    reqs = [(f"C{i:04d}", "SKIP", None, None) for i in range(25)]
    out = build_proof_requests(reqs, max_entries=5)
    assert "further finding(s) awaiting" in out


def test_both_dispatch_topologies_receive_the_section():
    """A wiring guard, deliberately structural: enforcement that is real on the
    relay path and cosmetic on the star path is the failure this project keeps
    finding. Two call sites must exist."""
    src = (REPO / "bench" / "reference_runner_v3.py").read_text()
    assert src.count("build_rk_proof_requests(") == 2, (
        "the severity-proof section no longer reaches both dispatch paths")


def test_a_HIL_adjudicated_latency_demotes_even_without_a_model_proof():
    """The one carve-out, and it is required by the no-voting rule rather than an
    exception to it. Demotion eligibility needs entry["latent"], and the tagger
    records where that came from: "prose"/"explicit_field" mean the MODEL said
    so, which is the vote being policed; "external" means HIL ruled. Blocking a
    human ruling for want of a model's arithmetic would invert the rule."""
    e = _eligible_entry(None)
    e["latent_source"] = "external"
    reg = _Reg({"C0001": e})
    n = R._apply_severity_calibration(reg, _Cfg(), 3)
    assert n == 1, "a HIL-adjudicated latency was refused for want of a model proof"
    assert reg.entries["C0001"]["severity"] < R.CRITICAL_SEVERITY_THRESHOLD


@pytest.mark.parametrize("source", ["prose", "explicit_field", "", None])
def test_a_model_asserted_latency_still_needs_the_proof(source):
    e = _eligible_entry("FAIL")
    e["latent_source"] = source
    reg = _Reg({"C0001": e})
    assert R._apply_severity_calibration(reg, _Cfg(), 3) == 0
