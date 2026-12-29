# Mathematical Appendix: Extensions to the CDSFL Formal Model

*Technical supplement to the [White Paper](../PAPER.md). For the core models (simple corroboration C(n), structured operational F_n, anchor states A0–A3), see Part II §2.1–2.2 and Part XIII of the white paper. This appendix contains extensions in three groups: §0.1 establishes the corroboration branching foundation (independent vs correlated passes); §1–6 extend the detection and coverage models; §7–8 introduce the cognitive measurement framework and formalise the emergence of second-order cognitive properties in composite analytical systems. All formulas were computationally verified using SymPy and Wolfram Alpha (March–April 2026). An 8-round coherence audit (6 models, 39 SymPy checks, all passing) declared the model mathematically coherent and complete on 31 March 2026. The Stage 6 literature-calibrated extension (§1.1, §1.6–§1.8, 14 April 2026) adds literature novelty scoring, source diversity corroboration, and e-value verification gates, drawing on Holland CAS, Jerne idiotypic networks, and the Stanford POPPER framework.*

---

## Status

The models in this appendix are **extensions**, not replacements. The core equations in the white paper remain the canonical formal statement. Benchmark data from the three-architecture adversarial review now provides a basis for initial calibration of these extensions. They are stated precisely so they can be tested, and discarded if they do not improve prediction. The full model was declared mathematically coherent after an 8-round audit (31 March 2026) involving 6 models with 39 independent algebra checks, all passing. The unified self-assessment equation (§1.1, April 2026) collapses the residual risk model into a recursive form and extends it with fix-phase mechanics (novelty η, fix efficacy σ, re-injection ν). This is the operational form used in the CDSFL directive and by the Exp 37+ runner. The white paper §2.3 documents the full lineage from C(n) to the three-phase operational form.

---

## 0.1 Corroboration Branching C(n)

The white paper's simple corroboration model C(n) = 1 − ∏q_i assumes strict independence between passes. When passes are correlated (e.g., models sharing training data, prompts, or analytical framing), this assumption produces domain violations in the joint probability. The corroboration model branches:

**Branch 1 (Independent):**

> **C(n) = 1 − ∏_{i=1}^{n} q_i**

Valid when passes are operationally independent (distinct architectures, independent prompts, no shared context).

**Branch 2 (Correlated — Normalised Ising/Boltzmann):**

> **C(n) = 1 − P(x_1 = 1, ..., x_n = 1)**

Where x_i ∈ {0, 1} indicates detection failure for pass i. The joint failure probability is:

> **P(x) = (1/Z) · [∏_{i=1}^{n} q_i^{x_i} · (1 − q_i)^{1 − x_i}] · exp(Σ_{1≤i<j≤n} ψ_ij · x_i · x_j)**

Where:
- q_i ∈ [0, 1]: baseline independent failure probability (Bernoulli parameters, not post-coupling marginals)
- ψ_ij ∈ ℝ: pairwise correlation coupling between passes i and j
- Z: partition function summing over all 2^n states, strictly guaranteeing P(x) ∈ [0, 1]

**Reduction property:** When ψ_ij = 0 for all pairs, the exponent equals 0 so the exponential factor equals 1, Z = 1, and the Ising model reduces exactly to the independent product ∏q_i (Branch 1). The independent model is a special case of the correlated model. (SymPy and Wolfram, 2026-09-05: exponent 0, factor 1, Z = 1.)

**Boundedness: the March 2026 constraint was wrong and is withdrawn.** This block previously read "the coupling constants must satisfy Σψ_ij ≤ −Σlog(1 − q_i) to ensure all state probabilities remain non-negative", attributed to SymPy verification in March 2026. **That justification is false, and no bound is needed for the stated purpose.** Every state weight is a product of non-negative Bernoulli factors multiplied by exp(·), and exp is strictly positive for every real argument, so no coupling value can drive a weight negative. P(x) ∈ [0,1] is already guaranteed by Z, exactly as the Z bullet 2 lines above states. Verified 2026-09-05 by SymPy, mpmath and Wolfram, and independently reproduced by 3 panel reviewers; non-negativity holds at ψ = 0, at the old bound, and at ψ = 1000 alike.

**If an unnormalised bound is ever wanted, it is not one inequality but 2ⁿ − n − 1.** (Corrected 2026-09-06, fable: the family is indexed by all 2ⁿ subsets, but the empty set and the n singletons contain no pair, so their left-hand side is identically 0 while the right-hand side is a sum of positive terms — they can never bind. z3 returns `unsat` on any attempt to violate one, for every q ∈ (0,1)ⁿ and every ψ. At n = 4 that is 11 binding inequalities, not 16.) Should a variant of this model be used *without* Z — so that each unnormalised weight must satisfy w(x) ≤ 1 directly — the necessary and sufficient condition is per-subset:

> **∀S ⊆ [n]:  Σ_{i<j ∈ S} ψ_ij  ≤  −Σ_{i∈S} log(q_i)  −  Σ_{i∉S} log(1 − q_i)**

The all-ones state gives only the single inequality Σψ_ij ≤ −Σlog(q_i), and **that is not sufficient for n ≥ 3**: at n = 3, q = 0.05, placing the entire all-ones budget −Σlog(q_i) = 3·log 20 = 8.9872 on the single pair ψ₁₂ satisfies it *exactly* while state {1,2} carries unnormalised weight (1−q)/q = **19**. Verified 2026-09-05 by SymPy (exact rational), mpmath and Wolfram, all returning 19 exactly.

**The original error was a complement error, and it is not uniformly conservative.** Writing (1 − q_i) where q_i belongs crosses over at exactly q = 1/2 (SymPy `solve` and Wolfram `Solve` agree). Below 1/2 the old bound over-constrains; **above 1/2 it under-constrains**, admitting couplings it was meant to exclude. It is also not a numerical-overflow guard: the float64 threshold is log(MaxMachineNumber) = 709.783, against an old bound of 0.1539 at q = 0.05, n = 3.

**Selection criterion:** Use Branch 1 when models are architecturally distinct and prompts are independent. Use Branch 2 when models share training lineage, are given each other's outputs (confer rounds), or systematic correlation is suspected. The structured F_n model in §2 functions as a computationally tractable approximation of this exact physical model.

---

## 1. Residual Risk Model (R_n)

### The Gap

The coverage model F_n answers: *how much of the important failure surface has been meaningfully attacked and survived?*

It does not answer: *how much risk is plausibly left after a clean run?*

These are different quantities. A coverage score of F_n = 0.95 means 95% of the failure surface was tested. But the residual risk depends on how likely flaws were to exist in the first place. Reviewing mature, well-tested code (low prior flaw rate) with 95% coverage leaves much less residual risk than reviewing suspect, hastily written code (high prior flaw rate) with the same coverage.

### Definitions

- **π_risk,k** — prior flaw rate for class k. The probability, before any testing, that a flaw of class k exists. Domain-dependent. Must be estimated from experience, historical data, or conservatively set high.
- **m_k** — miss probability for class k after n passes:

> m_k = Π_{i=1}^{n} (1 − d_i · p_ik)

This is the probability that *all* passes missed a flaw of class k, given that the flaw exists.

### Formula

By Bayes' theorem, the posterior probability that a flaw of class k remains after n passes that found nothing:

> P(flaw_k | no detection) = (π_risk,k · m_k) / ((1 − π_risk,k) + π_risk,k · m_k)

Weighted residual risk across all flaw classes:

> **R_n = Σ_k w_k · (π_risk,k · m_k) / ((1 − π_risk,k) + π_risk,k · m_k)**

### Interpretation

- When π_risk,k is low (well-tested domain, mature code), R_n is small even with moderate coverage.
- When π_risk,k is high (suspect code, novel domain), R_n remains substantial even with high coverage.
- When m_k → 0 (perfect detection), R_n → 0 regardless of prior. As expected.
- When m_k → 1 (no detection capability), R_n → Σ_k w_k · π_risk,k. The prior is unchanged. Testing added nothing.

**Domain note:** R_n is defined for π_risk,k ∈ [0, 1) or m_k ∈ (0, 1]. The boundary (π_risk,k = 1, m_k = 0) represents a logical contradiction (certain flaw + perfect detection + no finding) and is excluded.

### Relationship to F_n

F_n and R_n are complementary views of the same underlying process:

| Quantity | Measures | Useful for |
|---|---|---|
| F_n | How hard did we try to break it? | Process quality assessment |
| R_n | How much risk plausibly remains? | Decision-making under uncertainty |
| A | How much external reality contact? | Epistemic anchoring |

The reporting format extends from (F_n, A) to **(F_n, R_n, A)**.

### Calibration

π_risk,k values must come from domain experience, not from the model's self-assessment. Candidate sources:
- Historical defect rates for the domain and task type
- Conservative defaults (π_risk,k = 0.5 when unknown)
- Expert estimation at the constraint-bounding stage (Part III of the white paper)

R_n is only as good as the prior. When π_risk,k is unknown, report R_n with explicit prior assumptions stated.

**Termination-aware R_n:** When the falsification loop terminates by budget exhaustion rather than convergence (see §3 of the core directives), π_risk,k should be inflated to reflect the residual falsification debt. A conservative approach: π_risk,k(exhausted) = π_risk,k + (1 − π_risk,k) · Δ(k_max), treating the terminal Δ as evidence of remaining undiscovered flaws. This is a first-order approximation; refinement via Duane extrapolation (§7.1) is possible but adds complexity. (Added during 3-model confer, 27 March 2026.)

### Reduction Property

Under simplifying assumptions (K = 1, d_i = 1, all p_ik = p, π = 0.5), R_n reduces to:

> R_n = (1 − p)^n / (1 + (1 − p)^n)

which is the standard Bayesian posterior for a symmetric prior under repeated Bernoulli non-detection. The residual risk model re-expresses the coverage model as posterior risk. **This is not the same kind of step** as F_n's multi-class generalisation of C(n): F_n contains C(n) at fixed parameter values, whereas R_n reports a different quantity whose range is [0, π_k], so no constant prior makes R_n emit coverage's value. Solving for one gives π = (1−m)/(1−m+m²), which depends on m. Per flaw class the two are related by the invertible map R = π(1−C)/((1−π)+π(1−C)), inverse C = (π−R)/(π−πR). (Corrected 2026-09-06.)

### Empirical Prior Anchor (Seeded Defect Injection)

The model uses abstract miss probabilities m_k but lacks an empirical ground-truth anchor for validating those estimates during runtime. Seeded defect injection provides this anchor.

Given N_k seeded defects of class k injected into the task context, the empirical detection sensitivity is:

> **Ŝ_{H,k} = n_found / N_k**

This directly updates the machine miss probability empirical bounds:

> **𝔼[m_k] ≈ 1 − Ŝ_{H,k}**

**Interpretation:**
- Ŝ_H = 1 (found all seeds): m_k ≈ 0 — strong detection capability for this class
- Ŝ_H = 0 (found no seeds): m_k ≈ 1 — no detection capability for this class

If Ŝ_H drops as rounds progress, the models are becoming "blind" (due to framing bias or context exhaustion), allowing the Manager to dynamically increase adversarial diversity or reset context. Ŝ_H feeds directly into the sycophancy trigger (§7.5) and eliminates floating assumptions in the Bayesian updating.

**Domain:** Ŝ_{H,k} ∈ [0, 1] and m_k ∈ [0, 1] by construction. No clipping required.

(Adopted during Round 8 construct evaluation, 31 March 2026. SymPy verified: S_H ∈ [0,1] → m_k ∈ [0,1].)

### Substrate Ceiling (Asymptotic Boundary)

The model implicitly assumes that with sufficient iterations and model diversity, residual risk converges to zero. This is not true when the ensemble lacks fundamental capability for a specific defect class.

For any defect class k, if the requisite analytical capability is absent across all models (∀i, m_{i,k} = 1), infinite iterative application yields a strictly positive residual risk limit:

> **lim_{n→∞} R_{n,k} = π_risk,k**

The methodology is an efficiency multiplier on the union of substrate capabilities, bounded globally by max_i(Ω_i) where Ω_i is the analytical capability set of model i. It is not an intelligence generator.

**Hard Exit:** The SymPy Deterministic Governor enforces a Hard Exit if ΔR_n = 0 over successive passes — indicating the system has hit the substrate ceiling and further iteration is futile.

**Relationship to §8.4:** §8.4 asserts substrate agnosticism (the framework applies to any analytical agent). The substrate ceiling establishes the complementary boundary: the framework cannot exceed the union of its components' capabilities, regardless of substrate type.

(Modified from informal Gemini constructs and adopted during Round 8, 31 March 2026. SymPy verified: R → π_risk,k when all m = 1.)

---

## 1.1 Unified Self-Assessment Equation

### Model Evolution

The mathematical model evolved through **six** stages. The 5 links between them are **not all of one kind**, and the distinction matters whenever anything reasons across stages. (Corrected 2026-09-06; the previous text called all 5 strict generalisations, and said "five stages" above a 6-row table. Every link is executed by `scripts/verify_five_stage_chain.py`.)

- **Nesting** — the earlier model *is* the later one at fixed parameter values, so the later can output the earlier: **1→2** (K=1, d=1, uniform p), **4→5** (η=1, σ=1, ν=0), **5→6** (c_ext=0).
- **Identity** — the same function in 2 forms, invertible both ways: **3→4**. One pass multiplies the odds (1−R)/R by exactly 1/(1−q), so the recursion's closed form `1/(1+((1−π)/π)/(1−q)ⁿ)` *is* the batch posterior, for every n. This link is stronger than a nesting, not weaker.
- **Recoordination, per flaw class** — **2→3**, and this one is not a generalisation. F_n reports coverage; the per-class R_k reports residual risk, whose range is [0, π_k], so for any prior below 1 it cannot emit F_n's values at all, and at π = 1 it is the constant 1. Solving for a prior that makes them agree gives π = (1−m)/(1−m+m²), which depends on m — a parameter that must be retuned at every evaluation point is not a parameter restriction. What is true: R_n reuses F_n's kernel m_k = Π_i(1−d_i·p_ik) verbatim and applies the Möbius readout R_k = π_k(1−C_k)/((1−π_k)+π_k(1−C_k)), invertible as C_k = (π_k−R_k)/(π_k(1−R_k)), round-trip residual exactly 0. (SIGN CORRECTED 2026-09-18: this line read `(π_k−R_k)/(π_k(R_k−1))`, which is the NEGATIVE of the inverse and returns C = −3/4 at π = 1/2, R = 1/5 — not a coverage. Line 119 of this file carried the correct form throughout, so the 2 statements disagreed, and the claim of a 0 round-trip residual was false for the form written here. Confirmed by SymPy and by Wolfram Language independently, and named first by the proposed revision 1.1 as an isolated inverse sign error.) (SYMBOL CORRECTED 2026-11-04: the range clause above attributed [0, π_k] to R_n. R_n is the w_k-weighted SUM over classes, whose range is [0, Σ_k w_k]; nothing in this file or in the operational directive normalises the w_k, so R_n is an expected-loss scale and can exceed 1 -- z3 returns `sat` for R_n > 1 under non-convex weights and `unsat` under convex ones, and `sat` for R_n exceeding 0.5 while every per-class R_k is at or below it. [0, π_k] is the range of the per-class R_k under the §1 Möbius readout, which is the quantity this bullet's argument needs, so only the symbol was wrong. Raised by a panel seat reading `bench/directives/universal/cdsfl_operational.md`, not by a reader of this file; producer `scripts/the_weighted_risk_is_not_a_probability_2026-11-04.py`. The copy under `docs/maths_revision_review_2026-09-10/` is a dated review snapshot and is deliberately left as it stood.)
- **What the aggregate does, and what it does not mean.** Summed over classes, neither scalar determines the other: class coverages (0.2, 0.8) and (0.5, 0.5) both give F_n = 0.5 while giving R_n of 11/36 and 1/3. **That is a property of the weighted sum, not of the coordinate change.** F_n is already many-to-one over its own class vector, and so is R_n — both discard the same information at the same step, and neither is privileged. The correspondence is exact wherever information is preserved, which is per class and at the vector level.

Reduction is also **many-to-one**: F_n, D(n) and G_n are structurally distinct and all reduce to C(n). So "X reduces to Y" never licenses reasoning back up the chain from Y to X — the output alone does not identify its ancestor. That is why reductions are tested here rather than assumed.

| Stage | Equation | What it adds | Source |
|---|---|---|---|
| 1 | C(n) = 1 − (1−p)ⁿ | Core corroboration | White paper §2.1 |
| 2 | F_n = Σ_k w_k · [1 − Π_i (1 − d_i · p_ik)] | Multi-class, diversity | White paper §2.2 |
| 3 | R_n = Σ_k w_k · (π_k · m_k) / ((1−π_k) + π_k · m_k) | Bayesian posterior, prior | This appendix §1 |
| 4 | R_k(i) = R_k(i-1) · (1−q) / (1−q·R_k(i-1)), q = d·p | Recursive collapse, π vanishes | This section |
| 5 | Three-phase: R_det → R_base → R_k with q = η·d·p, σ, ν | Novelty, fix efficacy, re-injection | Operational directive §3 |
| 6 | η = η_int · (1 − c_ext · (1 − ν_k)), c_ext = 1 − Π_s(1 − c_s) | Literature novelty, source diversity + auxiliary mechanisms | This appendix §1.6–§1.8 |

### From R_n to the Recursive Form (Stage 3 → 4)

The batch formula in §1 computes residual risk after n passes by accumulating the miss probability product m_k = Π_i(1 − d_i · p_ik) and applying Bayes' theorem once. The recursive form computes the same quantity one pass at a time.

Define q_ik = d_ik · p_ik as the effective detection probability of pass i for flaw class k. After pass i, the single-step Bayesian update is:

> **R_k(i) = R_k(i-1) · (1 − q_ik) / (1 − q_ik · R_k(i-1))**

with initial condition R_k(0) = π_k.

**Derivation.** The batch Bayesian posterior for class k is:

> R_k = π_k · m_k / ((1−π_k) + π_k · m_k)

Substituting m_k = Π_j(1 − q_jk) and unrolling the product one factor at a time produces the recursive form. The prior π_k enters once at R_k(0) and never appears in the update rule again — it is absorbed into the running estimate. (Verified by SymPy and Wolfram Alpha, 8 April 2026.)

**The π-vanishing property.** Once you have your current risk estimate R_k(i), the update depends on only two quantities: R_k(i) itself and the effective detection q of the next pass. No history beyond the current state is required. This makes the equation self-contained at every step — a model can pick it up at any point, assess current risk, and decide what to do next.

**Marginal gain.** The risk reduction from one additional pass is:

> ΔR_k = q · R_k · (1 − R_k) / (1 − q · R_k)

The (1 − R_k) factor encodes diminishing returns: the less risk remains, the less there is to gain. The stopping rule follows naturally — continue while Σ_k w_k · ΔR_k > θ, where θ is the consequence threshold.

**THAT GLOSS HOLDS ONLY BELOW THE PEAK, AND THE GREEDY RULE HAS A PREMATURE-STOP BAND AT HIGH RISK (qualified 2026-09-21).** ΔR_k is **not** monotone in R_k. It is unimodal, and SymPy locates its maximum at

> R\* = (1 − √(1 − q)) / q

with second derivative −2q/√(1−q) < 0 there, and z3 returning unsatisfiable for any R that beats it. Above that peak the relationship **inverts**: as risk falls towards R\*, the per-cycle gain *rises*. "The less risk remains, the less there is to gain" is true below the peak and false above it.

The operational consequence bites at the worst moment. At q = 0.3 the peak gain is 0.088933 at R = 0.544467, but at R = 0.99 the gain is only 0.004225 and at R = 0.95 it is 0.019930. With a consequence threshold θ = 0.05, the greedy rule "continue while ΔR > θ" therefore says **STOP** across R ∈ [0.855089, 0.999999] — a band 0.144910 wide, **at the highest-risk states in the whole interval**, where continuing a few cycles would reach a gain 21 times larger. z3 confirms the region exists; a 200,000-point sweep locates its edges.

A practitioner using this rule should either start it only once R has fallen below R\*, or read a low ΔR at high R as "not yet past the peak" rather than as exhaustion.

**AND THE DEEPER READING: ΔR_k IS THE WRONG QUANTITY FOR THIS DECISION (added 2026-09-21).** The entry above diagnoses a symptom. The cause is that `ΔR_k` is the change **conditional on the non-detection branch**, while a decision about whether to run another cycle is a decision taken **before** the branch is known, and therefore needs the EXPECTED improvement across both. With perfect repair after detection that expectation is, remarkably,

> E[improvement] = R_k · q

— monotone increasing in `R_k`, with **no peak and no premature-stop band at all**. The pathology above is an artefact of using the conditional quantity where the expectation belongs.

**SCOPED 2026-09-21, ON A PANEL FINDING: THAT FORM IS THE σ = 1, ν = 0 CORNER AND IT OVERSTATES EVERYWHERE ELSE.** `R_k·q` assumes perfect repair AND no re-injection. The general expected improvement is

> E[improvement] = R_k·q·σ·(1 − ν) − ν·(1 − R_k)

which SymPy confirms is the exact difference between `R_k` and the two-branch mixture carried through Phase 3, and which reduces to `R_k·q` only at σ = 1, ν = 0. At `R = 0.99, q = 0.3` the general form gives 0.266300 at σ = 1, ν = 0.1 and 0.132650 at σ = 0.5, ν = 0.1, against 0.297000 for the corner — overstated by 0.030700 and 0.164350 respectively. z3 returns **unsatisfiable** on `R_k·q` ever UNDERSTATING the general form, so the corner is always an upper bound and never a conservative one. **A stopping rule quoting `R_k·q` while σ < 1 or ν > 0 will continue a loop the general form says is already done.** Found by the fable seat, 2026-09-21; verified here on SymPy and z3.

The gap between them is not marginal. At `R = 0.99`, `q = 0.3` the conditional `ΔR` is 0.004225 while the exact expected improvement is 0.297000 — a factor of **70.30**. Under a threshold θ = 0.05 the 2 rules disagree outright: the conditional says STOP at `R = 0.99` and at `R = 0.95`, the expectation says CONTINUE at both. z3 confirms a non-empty region where they disagree, returning a witness at `R = 1/2, q = 1/8`.

**THE SAME DISTINCTION AT THE LEVEL OF THE STATE, NOT THE GAIN (added 2026-09-29, on the founder's ruling).** Everything above concerns the *improvement* a cycle delivers. The identical split exists one level down, in the *risk* itself, and the explorer plots one of the two without previously saying which. Write

> A = σ·R_det + (1 − σ)·R  where R_det = R(1 − q)/(1 − qR)

for the model's Phase-2 update — a **σ-weighted blend** of the negative-branch posterior with the prior, exactly linear in σ (`A = R + σ(B₋ − R)`, so `d²A/dσ² = 0`) — and

> M = R(1 − qσ)

for the risk **expected before the branch is known**. `M` is not a separate model: it is the average of the two branches the cycle can produce, and the table is small enough to give in full.

| outcome of the cycle | probability | risk afterwards |
|---|---|---|
| detected (a flaw was present, and was found) | qR | 1 − σ |
| not detected | 1 − qR | R(1 − q)/(1 − qR) |
| **expectation across both** | **1** | **M = R(1 − qσ)** |

**WHAT `A` IS NOT, CORRECTED 2026-09-29 ON AN EXTERNAL REVIEW.** An earlier version of this section called `A` *"the risk conditional on the cycle having detected nothing"*. **That is true only at σ = 1 and false everywhere else**, and it is the shape of error this project calls a universal asserted after checking one member: a mixture that coincides with a posterior at one endpoint is not that posterior in between. At `R = 1/2, q = 4/5, σ = 1/2` **four quantities are all distinct**:

| quantity | value |
|---|---:|
| `B₋`, the risk given a negative result | 1/6 |
| `M`, the pre-pass expectation | 3/10 |
| `A`, the retained blend | 1/3 |
| `M ÷ P(negative)` | 1/2 |

`A` is none of the other three. SymPy and Wolfram Language both return `σ == 1` as the *only* solution of `A == B₋` on the open domain (`Reduce` → `0 < R < 1 && 0 < q < 1 && s == 1`). **`A` is therefore a retained blend kept for gate compatibility, not a calibrated conditional probability**, and results must not be described using the stronger reading. What survives for every σ is the branch average below and the inequality `A ≥ M`. *Computed with Wolfram Language.* Held by `scripts/branch_form_semantics_2026-09-29.py`, which now executes this counterexample.

The averaging is exact for every σ: `qR(1 − σ) + (1 − qR)·R_det` simplifies to `R(1 − qσ)` identically. **The two quantities are numerator and quotient of one fraction.** At σ = 1 the detected branch contributes nothing, all of `M`'s mass sits in the other branch, and

> A = M ÷ P(no detection) = M/(1 − qR)   [σ = 1 only]

At σ < 1 that quotient is **false**, because an imperfectly repaired flaw leaves risk `1 − σ` behind in the detected branch; what holds everywhere is the gap

> A − M = R²qσ(1 − q)/(1 − qR) ≥ 0

which is 0 exactly when σ = 0, q = 0 or q = 1. **The direction is the point, and it is one-way: `A` never reads better than `M`.** A practitioner judging a cycle by the conditional risk alone therefore *understates* what running it is worth — the same error the ΔR entry above diagnoses, wearing a different variable. At `R = 1/2, q = 4/5, σ = 1` the worked figures are `A = 1/6`, `M = 1/10`, `P(no detection) = 3/5`, and `(1/10) ÷ (3/5) = 1/6`.

**Verified on two independent engines.** SymPy reduces each of the three identities (the branch average, the σ = 1 quotient, and the closed form of the gap) to an exact 0. As the secondary cross-verification falsifier, Wolfram Language returned `0`, `0` and `0` for the same three differences, `Resolve[ForAll[{R,q,σ}, 0<R<1 && 0<q<1 && 0<σ≤1, A − M ≥ 0], Reals]` → `True`, and `Reduce` on the strict negation → `False`; the worked example returned `{1/6, 1/10, 3/5, 1/6}` exactly. *Computed with Wolfram Language.* Held by `bench/tests/test_explorer_branch_table_2026-09-29.py`, which executes the explorer's own renderer rather than re-deriving it, and whose cases straddle σ = 1 because the quotient clause is true there and false everywhere else. [DERIVED, cross-checked with SymPy and Wolfram Language]

**Found by an external review on 2026-09-21 and confirmed here by execution.** It also bounds the conservatism result recorded under Phase 2: that Phase 2 never understates risk is true, and it does **not** follow that a stopping rule built on it is therefore safe. A bound that moves little can still be a bound on the wrong thing. [DERIVED, cross-checked with SymPy and z3] The formula above is unchanged and correct; only the sentence attached to it needed the qualification. [DERIVED, with the band located by exhaustive search]


**Reduction.** Under K=1, d=1, all q=p, π=0.5, the recursive form produces R_n = (1−p)^n / (1 + (1−p)^n), the standard Bayesian posterior for repeated Bernoulli non-detection. This is the white paper §2.1 model **expressed in risk coordinates**, not C(n) itself: the two are related by R = (1−C)/(2−C) and are numerically different. At p = 0.1, n = 3 the coverage is 0.271 and the risk is 0.421631, a gap of 0.150631. (Corrected 2026-09-06; the previous wording called it the simplified model, which conflates a quantity with its remapping.)

### Three-Phase Extension (Stage 4 → 5)

The recursive form (Stage 4) models detection only. Two confer analyses (Gemini 3.1 Pro and Codex GPT-5.4, 8 April 2026) independently identified that detection-only risk is incomplete — the act of fixing introduces its own risk. The extension adds three parameters:

- **η (novelty):** Is this finding genuinely new? Restating a known issue gives η ≈ 0. New content gives η ≈ 1. Replaces the implicit assumption that all passes contribute novel information.
- **σ (fix efficacy):** Does the proposed fix actually resolve the detected flaw? σ = 1 means the fix works perfectly. σ = 0 means the fix fails entirely and risk reverts to the pre-detection level.
- **ν (re-injection rate):** Does the fix attempt introduce new flaws? Localised one-line changes have low ν. Changes to shared interfaces have higher ν.

The three phases per cycle are:

**Phase 1 — Detection.** Effective detection now includes novelty:

> q = η · d · p
>
> R_det = R_old · (1 − q) / (1 − q · R_old)

**Phase 2 — Resolution.** The fix may or may not resolve the target flaw:

> R_base = σ · R_det + (1 − σ) · R_old

When σ = 1, the full detection benefit is captured. When σ = 0, risk stays at R_old — the fix failed and the pre-detection risk level applies.

**WHY σ = 0 RETURNS THE PRIOR, DERIVED RATHER THAN ASSERTED (added 2026-09-21).** The sentence above states the endpoint without showing it, and that invited a reading in which Phase 2 discards the evidence that produced `R_det`. It does not. `R_det` is the posterior given **no detection**, which presupposes `P(detect | flaw) = q` and `P(detect | no flaw) = 0`, and those same assumptions determine the other branch. Detection occurs with probability `q · R_old`, leaves the posterior at 1 under no false positives, and leaves risk at `1 − σ` after the repair attempt. Averaging both branches:

> (1 − q·R_old) · R_det + q·R_old · (1 − σ) = R_old · (1 − q·σ)

which is exactly `R_old` at σ = 0. The observation happens on **both** branches — sometimes reporting "clean" and sometimes "flaw found" — and with no repair they average back to the prior. That is the tower property, `E[posterior] = prior`. So reverting to the prior is a consequence of the law of total probability, not a loss of information: it is the model declining to bank reassurance it did not earn. Verified with SymPy and z3; producer `scripts/phase2_prior_vs_posterior_2026-09-21.py`. [DERIVED]

**PHASE 2 IS CONSERVATIVE, AND THE DIRECTION IS DELIBERATE (added 2026-09-21).** The blend interpolates between a quantity conditional on non-detection (at σ = 1) and a marginal expectation (at σ = 0), which are different measures, so it is exact only at σ = 0. The gap is

> R_base − R_old·(1 − q·σ) = R_old² · q · σ · (q − 1) / (R_old·q − 1) ≥ 0

on the open unit cube, with z3 returning unsatisfiable for any point where the blend falls **below** the exact mixture. The blend therefore never understates risk. For a gate whose purpose is to decide when it is safe to stop looking, overstating residual risk is the correct bias, and a reader should treat `R_k` as a conservative bound rather than a calibrated probability. [MEASURED, by exhaustive search over 200,000 sampled points and by satisfiability over the whole cube]

**How this entry came about.** The assistant proposed that Phase 2 wrongly reverts to the prior, and put it to a 2-seat free panel review on 2026-09-21. Both seats refuted it independently, by different derivations, and both established the conservatism result. The equations are unchanged; only this justification is new.

**Phase 3 — Re-injection.** Modifying the system can introduce new problems:

> R_k(i) = R_base · (1 − ν) + ν

Re-injection applies to the result of the attempt, not the success. A failed fix that modifies code still carries re-injection risk.

**Break-even re-injection rate.** Below this threshold, the cycle does more good than harm:

> ν* = σ · R · q / (1 − q · R · (1 − σ))

When σ = 1: ν* = q · R. When σ = 0: ν* = 0 (any re-injection is harmful since the fix provides zero benefit).

**Divergence condition.** If ν > ν*, the cycle is net harmful — ΔR_cycle < 0. This is a hard exit condition: stop fixing and report the finding for human review.

**Substrate ceiling (re-derived).** The re-injection rate ν is the absolute floor for residual risk:

> lim_{n→∞} R_{n,k} ≥ ν_k

**THAT BOUND IS TRUE AND LOOSE BY A FACTOR OF 1/q (corrected 2026-09-21).** It is a valid lower bound, but it is not the floor the recursion actually reaches. At σ = 1 the composite map has exactly 2 fixed points, `{1, ν/q}`, and the attracting one is **ν/q**, not ν. Since q < 1 the true floor is strictly higher than the stated one, so the appendix has been **optimistic about how far a review loop can drive residual risk down**.

Worked, and confirmed against the shipped `compute_rk` rather than derived only on paper:

| q | ν | stated floor ν | true floor ν/q | orbit of `compute_rk`, 20,000 cycles |
|---|---|---|---|---|
| 0.2 | 0.05 | 0.05 | 0.25 | 0.2500000000 |
| 0.1 | 0.02 | 0.02 | 0.20 | 0.2000000000 |
| 0.5 | 0.10 | 0.10 | 0.20 | 0.2000000000 |

At q = 0.2, ν = 0.05 the reachable floor is **5 times** the stated one. Fixed points obtained with SymPy; the orbits are the implementation's own, run to 20,000 cycles. Found by the cc2 seat in the free panel round of 2026-09-21 and reproduced before being recorded. [DERIVED, and checked against the implementation]

**A RUN AT THE CRITICAL RATE LOOKS LIKE SLOW CONVERGENCE, NOT DIVERGENCE, AND THE HARD EXIT WILL MISREAD IT (recorded 2026-09-21).** The interior fixed point leaves the unit interval when ν exceeds `ν_c = qσ/(qσ − q + 1)`, which is **exactly this section's own break-even ν\* evaluated at R = 1** — a coherence result, not a new condition. At σ = 1 that reduces to ν_c = q. Exactly at ν = q the derivative of the map at R = 1 is `(ν−1)/(q−1) = 1`: the fixed point is **parabolic**, so the approach to certainty is O(1/n) rather than geometric. A run there converges to R = 1 so slowly that successive differences look like a flattening curve. Since the Hard Exit above fires on ΔR_n = 0 over successive passes, **it will read approach-to-certain-failure as a substrate ceiling reached**, which is the opposite conclusion. This was found by a falsifier that failed: an assertion of 1e-6 after 4,000 iterations returned 0.9953. [MEASURED]

This is consistent with §1's substrate ceiling result but more precise — the floor is set by fix quality, not just detection capability.

### Reduction Properties (All Verified)

| Condition | Result | Meaning |
|---|---|---|
| η = 1, σ = 1, ν = 0 | Stage 4 (detection-only recursive) | Clean fix, novel finding |
| Additionally K=1, d=1, p uniform, π=0.5 | Stage 1 **in risk coordinates**, R = (1−C)/(2−C) — not C(n) itself | All simplifications applied |
| σ = 0, ν = 0 | R unchanged | Fix failed, no side effects |
| σ = 0, ν > 0 | R increases | Fix failed and introduced new problems |
| η = 0, ν = 0 | q = 0, R unchanged | Redundant finding adds nothing |
| η = 0, ν > 0 | q = 0, R = R(1−ν) + ν, so **R increases** | A redundant finding still mutates the artefact |
| ν = 1 | R = 1 | Fix always breaks something |
| q = 1, σ = 1, ν > 0 | R = ν | Perfect detection, re-injection is the floor |

**THE η = 0 ROW WAS SPLIT ON 2026-09-21, BECAUSE THE TABLE CONTRADICTED ITS OWN PROSE.** It read *"η = 0 | q = 0, R unchanged"* with no condition on ν, while the 2 rows above it already qualify σ = 0 by ν. At η = 0 the detection term vanishes, so the resolution phase is a no-op — but Phase 3 is not, and §1.1 says so explicitly: *"Re-injection applies to the result of the attempt, not the success. A failed fix that modifies code still carries re-injection risk."* The cycle therefore returns `R(1−ν) + ν`, which is strictly greater than R for every R < 1 and ν > 0. Confirmed by SymPy and by z3, which returns unsatisfiable for any point where `R(1−ν)+ν ≤ R` under ν > 0, R < 1. A redundant finding is not free: proposing a fix for something already known still touches the artefact. Found by a read-only audit of the 2026-09-10 revision package. [DERIVED]

The complete lineage from C(n) to the three-phase operational form is a chain of 4 strict generalisations, 1 exact identity (the recursive collapse) and 1 change of coordinates (F_n to R_n), each step adding one mechanistic dimension that the previous stage assumed away, except the coordinate change, which adds the prior and changes the reported quantity.

### Literature-Calibrated Extension (Stage 5 → 6)

Stage 5 treats η as a single scalar capturing novelty within the current session. But "novel within this session" and "novel against the published literature" are different claims. A finding can be genuinely new in the conversation (high η_int) while being a well-known result in the literature (low ν_k). Stage 5 cannot distinguish these cases — it implicitly assumes that internal novelty is a sufficient proxy for real novelty.

Hossenfelder (2026) demonstrated this failure mode concretely: OpenAI's claimed solutions to Erdős problems were algorithmically novel (the model had not seen them before) but were rediscoveries of published work. A pipeline that cannot detect rediscovery will overweight known results, producing artificially optimistic risk estimates.

Stage 6 decomposes η into two distinct components and adds external calibration from literature search. Critically, these two components — literature novelty (ν_k) and search corroboration (c_ext) — are maintained as independent reporting dimensions, never collapsed into a single score. A finding can be highly novel but poorly corroborated, or well-known but thoroughly verified. Both states are meaningful and must be preserved. (Note: ν_k and c_ext are conceptually distinct but not fully statistically independent — ν_k is only epistemically meaningful conditional on the search process summarised by c_ext. "Independent dimensions" refers to reporting, not statistical orthogonality.)

**η decomposition:**

> **η_combined = η_int · (1 − c_ext · (1 − ν_k))**

where:
- **η_int** ∈ [0, 1]: internal novelty — is this finding new within the current session? (Existing `_finding_similarity()` computation, unchanged from Stage 5.)
- **ν_k** ∈ [0, 1]: literature novelty — is this finding new against published work? (Computed by O1 cell via literature search. See §1.6. Reported raw, never collapsed with c_ext.)
- **c_ext** ∈ [0, 1]: search corroboration — how thoroughly did the literature search cover the relevant space? (Corroboration product over sources. See §1.7. Reported independently.)

**Two-dimensional novelty assessment: (ν_k, c_ext).** These are distinct reporting dimensions, analogous to (F_n, R_n) in the detection framework. Neither is derived from the other. Neither is collapsed into the other before reporting. The η_combined formula projects them into a scalar for the state equation — this projection intentionally compresses information, which is why the full (ν_k, c_ext, H/H_max) triple is retained for interpretation.

| ν_k | c_ext | Quadrant | Interpretation |
|---|---|---|---|
| High | High | Verified novel | Genuinely new, well-evidenced — strongest novelty claim |
| High | Low | Unverified novel | Appears new, search was weak — novelty unconfirmed |
| Low | High | Verified known | Confirmed rediscovery — well-searched, found precedent |
| Low | Low | Weakly assessed | Appears known, search was weak — least informative |

The abstraction level H/H_max (§7.2) is reported alongside as context — it explains *why* c_ext might be low (high-abstraction findings have fewer searchable matches) but does not inflate either score. Abstraction is not evidence. A finding with (ν_k = 0.9, c_ext = 0.1, H/H_max = 0.95) reads: "appears highly novel, barely searched, operates at theory level — the low search confidence is expected given the abstraction, but the novelty claim is unconfirmed." The human or pipeline decides how to weight this; the system does not decide for them by collapsing the dimensions.

**Per-finding novelty report:** (ν_k, c_ext, H/H_max) — three independent views. This parallels the system-level (F_n, R_n, A) reporting format.

**Boundary conditions (SymPy + Wolfram verified, 14 April 2026):**

| Condition | η_combined | Interpretation |
|---|---|---|
| ν_k = 1 (genuinely novel) | η_int | External search confirms novelty — no penalty |
| ν_k = 0, c_ext = 1 (known, full coverage) | 0 | Known result, high confidence — contributes nothing |
| ν_k = 0, c_ext = 0 (known, no search) | η_int | No evidence to penalise — degrades to Stage 5 |
| c_ext = 0 (no search performed) | η_int | Graceful degradation — Stage 6 reduces to Stage 5 |

**Monotonicity (Wolfram confirmed):**
- ∂η/∂ν_k = c_ext · η_int > 0 — more novelty increases effective contribution
- ∂η/∂c_ext = η_int · (ν_k − 1) < 0 when ν_k < 1 — more coverage penalises non-novel findings harder

**Integration test (numerical, SymPy + Wolfram cross-validated):**

With R = 0.3, d = 0.9, p = 0.85, η_int = 0.9, ν_k = 0.85, c_ext = 0.679:

| Configuration | η_eff | R_new | Interpretation |
|---|---|---|---|
| Stage 5 (η_int only) | 0.900 | 0.1178 | Internal novelty, no external calibration |
| Stage 6 (ν_k = 1, novel) | 0.900 | 0.1178 | Confirmed novel — equals Stage 5 |
| Stage 6 (ν_k = 0.85, partial) | 0.808 | 0.1406 | Partially novel — more conservative |
| Stage 6 (ν_k = 0, known) | 0.289 | 0.2503 | Known result — heavily penalised |

The ordering R_known > R_partial > R_novel = R_Stage5 is correct: Stage 6 provides a more calibrated risk estimate, not necessarily more reduction. Known findings produce appropriately conservative (higher) residual risk.

**Reduction property.** When c_ext = 0 (no literature search performed) or ν_k = 1 (finding is fully novel), Stage 6 reduces exactly to Stage 5. Stage 5 is a special case of Stage 6.

**Orthogonality with R_k.** ν_k measures novelty; c_ext measures search quality; R_k measures validity. These three are independent dimensions. A finding can be novel but wrong (high ν_k, high R_k), or known but newly relevant (low ν_k, context-dependent η_int), or novel but unverified (high ν_k, low c_ext). High ν_k does not bypass the immune pipeline — the full FFAFP constraint set (§1.2) applies regardless of novelty score. This is structurally enforced by the equation: ν_k modulates η within q, but q still passes through the same Bayesian update and three-phase mechanics.

**Additional Stage 6 components.** Two auxiliary mechanisms complement the η-extension. These are not embedded in the R_k(i) state equation itself but operate on its inputs and admissibility gates:
- **Source diversity corroboration** (§1.7): c_ext is not a single estimate but a corroboration product across multiple independent sources, isomorphic with Stage 1's C(n). This feeds into η_combined.
- **E-value verification gate** (§1.8, proposed): The S_k verification gate in the immune pipeline would be strengthened by e-value sequential testing (Vos et al., 2025), replacing binary pass/fail with a continuously accumulating evidence measure. Contingent on validated per-tool e-value mappings.

(Stage 6 derived 14 April 2026. Prompted by Hossenfelder, "The AI Maths Revolution Has Begun" (2026). SymPy + Wolfram Alpha verified: all boundary conditions, monotonicity, integration test, reduction property. Holland CAS and AIS literature inform the continuous suppression (§1.4) and frequency-scaled confidence (§1.5) components. Stanford POPPER framework (arXiv:2502.09858) informs the e-value gate (§1.8). Design notes: `experimental_notes/Novelty_Scoring_nu_k_Design_2026-04-14.md`.)

The complete lineage from C(n) to the literature-calibrated form is a chain of 4 strict generalisations, 1 exact identity (the recursive collapse) and 1 change of coordinates (F_n to R_n), each step adding one mechanistic dimension that the previous stage assumed away, except the coordinate change, which adds the prior and changes the reported quantity.

(Unified equation derived 8 April 2026. Three-phase extension derived 8–9 April 2026. Literature-calibrated extension derived 14 April 2026. Confer-verified by Gemini 3.1 Pro and Codex GPT-5.4 (Stages 4–5), pending confer for Stage 6. SymPy + Wolfram Alpha verified. Full derivation logs: `bench/logs/confer_unified_equation/`. Operational specification: `bench/directives/universal/cdsfl_operational.md` §3.)

---

## 1.2 FFAFP Calibration Protocol

### Motivation

The unified self-assessment equation R_k(i) is only as trustworthy as its inputs. If the prior flaw rate π is poorly estimated, if detection probability d is inflated by a model that claims to find flaws it did not actually investigate, or if a "fix" is declared effective without re-testing, then R_k(i) will produce a confident but wrong residual risk estimate. The equation itself cannot prevent garbage inputs from producing garbage outputs.

FFAFP — Full Falsification of All Falsification Passes — is the calibration protocol that ensures R_k(i) inputs are valid before they enter the recursive update. It is not a separate equation or an alternative to the self-assessment model. It is the operational procedure that makes the model's assumptions hold in practice.

Without structural enforcement of input quality, empirical evidence from Experiments 12–37 shows that 0–13% of model-submitted findings survive independent falsification. This means models, left unconstrained, routinely submit findings that fail their own claimed standards. FFAFP closes this gap by requiring that every input to R_k(i) passes through a defined constraint set before it is accepted.

### The Constraint Set

FFAFP defines an admissibility constraint set C_FFAFP. A finding or parameter update is admissible (may enter R_k(i)) if and only if it satisfies all constraints in this set simultaneously.

**C_FFAFP = { S_min, G-completeness, d_tool, σ_measured, q_retest }**

Each constraint is defined below with its plain-English meaning and formal expression.

**S_min — Minimum evidence standard.**

A finding must include concrete evidence: a specific location in the code (file, function, line), a description of the flaw mechanism, and either a proof-of-concept or a falsification argument for why the flaw exists. Findings that consist only of general warnings ("this code may have race conditions") without specific evidence are inadmissible.

> Formally: for finding f to be admissible, f must contain (location, mechanism, evidence) where evidence ∈ {proof-of-concept, formal argument, tool output}. Findings with evidence = ∅ are rejected.

**G-completeness — The finding must be complete enough to verify.**

A finding cannot be independently verified if it omits critical information. G-completeness requires that another agent (human or machine), given only the finding text, could reproduce the investigation and reach a verdict. If verification requires information not present in the finding, the finding is incomplete and inadmissible.

> Formally: f is G-complete iff an independent verifier V, given only f, can execute a verification procedure and produce a verdict v ∈ {CONFIRMED, REJECTED, INCONCLUSIVE} without requesting additional information from the finder.

**d_tool — Detection probability must be grounded in tool output.**

The detection probability d entering q = η · d · p must come from actual tool execution (static analysis, test runner, SymPy verification, AST parse), not from the model's self-assessed confidence. A model claiming d = 0.9 based on its own certainty is not admissible. A model that ran a test suite and observed 9/10 relevant tests catching the flaw class is admissible.

> Formally: d_i must be supported by tool output T_i where T_i is the result of executing a defined verification tool on the artifact under test. d_i = f(T_i) for some defined mapping f, not d_i = model_confidence.

**σ_measured — Fix efficacy must be measured, not assumed.**

When the three-phase extension uses fix efficacy σ, this parameter must come from re-running the verification tools after the fix is applied. A model declaring σ = 1.0 ("my fix definitely works") without re-testing is not admissible.

> Formally: σ is admissible iff post-fix verification V_post was executed and σ = g(V_pre, V_post) for some defined mapping g that compares pre-fix and post-fix tool outputs.

**q_retest — Effective detection probability must be retestable.**

The effective detection probability q = η · d · p used in the Bayesian update must be decomposable into its factors, and each factor must be independently verifiable. If q is a single opaque number produced by the model, it cannot be audited and is inadmissible.

> Formally: q_eff = η · d · p where each factor has an independent evidence trail. η (novelty) comes from similarity computation against prior findings. d (detection) comes from tool output (see d_tool). p (prior) comes from domain configuration or memory (see §1.2 above). None of these factors may be model self-assessments.

### What FFAFP is NOT

FFAFP is not a separate mathematical model. It does not add equations to the R_k(i) framework. It is the operational guarantee that the *assumptions* underlying R_k(i) hold in practice.

FFAFP is not `sth` (synthesis). The `sth` metacognitive command consolidates findings into a coherent whole. FFAFP validates individual findings before they enter the model. These are independent operations.

### Empirical justification

Without FFAFP structural enforcement:
- Experiments 12–15: 0–13% of submitted findings survived independent falsification
- Experiments 29–37: after FFAFP enforcement, survival rates rose to 60–85%

The difference is not model capability improving — it is the constraint set preventing inadmissible inputs from entering the model in the first place.

### Confounds

**Self-fulfilling calibration.** If the tools used to verify d_tool are themselves unreliable, FFAFP may create false confidence. Mitigation: tool diversity (multiple verification methods) and periodic tool-output audits by HIL.

**Constraint completeness.** C_FFAFP contains five constraints. There may be failure modes not covered by these five. The set should be treated as extensible, not closed.

**Human bottleneck.** FFAFP increases the verification burden. In practice, many verifications are automated (SymPy, test suites, AST checks), but some require HIL judgement. At scale (>50 findings per round), HIL cognitive overload becomes a genuine risk (identified by Gemini 3.1 Pro confer, 12 April 2026).

(FFAFP calibration protocol formalised 12 April 2026. Constraint set confer-verified by Codex GPT-5.4, ChatGPT GPT-5.4, and Gemini 3.1 Pro. Empirical data from Experiments 12–37.)

---

## 2. Class-Specific Diversity Discount (d_ik)

### The Gap

The current structured model uses one diversity discount per pass: d_i. This means pass i is treated as equally independent (or dependent) for all flaw classes. In practice, a reviewer may be highly independent for logic errors (different reasoning approach) and weakly independent for interface errors (same API documentation, same blind spot).

### Extension

Replace scalar d_i with matrix d_ik:

> q_ik = d_ik · p_ik

The structured model becomes:

> **F_n = Σ_k w_k · [1 − Π_i (1 − d_ik · p_ik)]**

And for the distributed compute coverage model (Part XII):

> D_n = Σ_k w_k · [1 − Π_i (1 − p_ik · (1 − o_ik))]

where o_ik is the expected overlap of reviewer i with prior reviewers for flaw class k, replacing the scalar ρ.

### Reduction Property

When all d_ik for a given i are equal (d_ik = d_i for all k), the model reduces exactly to the current structured model. The current model is a special case.

### Calibration

d_ik values require per-class, per-reviewer empirical measurement. This is more data-intensive than scalar d_i. Practical approach:
- Use scalar d_i as default
- Override to d_ik only for flaw classes where there is evidence of class-specific correlation (e.g., two reviewers who share the same API documentation have high overlap for interface errors but not for logic errors)

### Delivery Feasibility Factor (f_del)

The structured model implicitly assumes that every pass i produces a parseable response. In practice, model-architecture-specific constraints can cause a pass to produce zero usable output even when the model is functioning correctly. The primary observed mechanism is chain-of-thought budget exhaustion: models that allocate a shared output token budget between invisible reasoning and visible content can consume the entire budget on reasoning, producing a valid API response with empty content.

Define the delivery feasibility factor for model i:

> **f_del(i) = I(context_complete_i) · P(|response_i| > 0 | budget_i, arch_i)**

where I(context_complete_i) is a binary indicator (1 if model i received complete context, 0 if context was truncated), budget_i is the max_tokens allocation and arch_i encodes architecture-specific output constraints (e.g., shared CoT budget, output length limits). If a model's context is truncated, I = 0 makes feasibility zero, preventing downstream computation on incomplete input.

The effective detection probability becomes:

> q_ik = f_del(i) · d_ik · p_ik

When f_del(i) = 1 (all responses parseable), this reduces to the existing model.

**Estimation:** f_del can be estimated empirically from the ratio of non-empty responses to total API calls for each model, stratified by budget allocation. For models with CoT architectures, f_del is a decreasing function of prompt complexity (more complex prompts → more reasoning → higher probability of budget exhaustion).

**Context degradation (Exp 36 audit):** f_del is not a fixed per-model constant. In multi-round experiments where context grows monotonically, f_del degrades as a per-model function of cumulative context size:

> **f_del(i, t) = f_del,0(i) + α_i · context%(t)**

Where f_del,0(i) is the baseline delivery feasibility for model i, α_i is the per-model context sensitivity coefficient, and context%(t) is the context size at round t as a fraction of model i's context budget. The slope α_i differs by model and can be positive (model improves with context, e.g. DeepSeek) or negative (model degrades, e.g. Codex).

Exp 36 per-model output (early 8 rounds → late 8 rounds mean findings/round): Codex 5.8 → 1.6 (α < 0, sharp degradation); DeepSeek 3.8 → 6.1 (α > 0); ChatGPT 4.2 → 3.9 (α ≈ 0); Gemini 3.1 → 3.9 (α ≈ 0); CC2 1.9 → 1.1 (α < 0, mild). Context grew from 94.8% to 405.6% of budget over 23 rounds. The aggregate correlation (r = −0.260, p = 0.269) is non-significant because opposite per-model trends cancel in aggregation. Per-model analysis is required. (Added 8 April 2026, computed during mathematical model audit.)

**Calibration from Experiment 15:** DeepSeek Reasoner with max_tokens=32768 showed f_del ≈ 0.8 (1 budget exhaustion in 5 rounds). Reducing max_tokens to 16384 with retry-on-empty is the operational mitigation; the formal model captures the residual risk. (Added during failure mode analysis, 30 March 2026.)

### Decomposition Yield Bounds (η_dec)

When a model's context or output capacity is insufficient for the full artifact, the orchestrator decomposes the task into area-specific sub-prompts. The implicit assumption is that decomposition preserves or improves detection: Σ_a |F_decomposed(a)| ≥ |F_full|. Experiment 15 falsified this for Gemini 3.1 Pro: full-artifact review produced 6 findings; decomposed review produced 1.

Define the decomposition yield ratio for model i:

> **η_dec(i) = exp(−τ_defer(i)) · (|F_decomposed(i)| / |F_full(i)|_expected)**

Where τ_defer(i) ≥ 0 represents the integration complexity permanently lost by severing cross-module context. Decomposition is penalised exponentially based on how much structural synthesis was deferred. This creates a provable optimisation threshold: decomposition is only mathematically viable when the capacity yield multiplier exceeds the synthesis deferral penalty exp(τ_defer).

When η_dec(i) < 1, decomposition is counter-productive for model i. The effective detection probability under decomposition becomes:

> q_ik^dec = η_dec(i) · d_ik · p_ik

This introduces a testable prediction: for each model, there exists a context threshold below which decomposition improves yield (η_dec > 1) and above which it degrades yield (η_dec < 1). The optimal decomposition threshold is model-specific and should be calibrated empirically.

**Reduction property:** When τ_defer = 0, the decomposed metric reduces to the simple ratio |F_decomposed|/|F_full|_expected. (τ_defer replaces the falsified attention yield claim from Rounds 2–6 of the coherence audit, 31 March 2026.)

**Interaction with f_del:** For models where decomposition is applied specifically to avoid budget exhaustion, η_dec and f_del are coupled. The orchestrator should choose the strategy that maximises f_del · η_dec, not f_del alone. A model that produces 6 findings with f_del=0.8 (expected yield: 4.8) outperforms the same model decomposed with f_del=1.0 but η_dec=0.17 (expected yield: 1.0).

**Reduction property:** When η_dec(i) = 1 for all i (decomposition neither helps nor hurts), the model reduces to the existing formulation. (Added during failure mode analysis, 30 March 2026.)

### Format Yield and Inter-Model Convergence (φ_fmt(i))

The inter-model convergence metrics (kappa_set, kappa_rate, kappa_adopt) defined in the operational layer compute agreement over the set of parsed findings per model. When a model produces findings in a format the parser does not recognise, |F_parsed(i)| = 0 even though the model produced substantive output. This creates a specification error: the convergence metric treats the model as having found nothing, and inter-model agreement (kappa) computes over incomplete sets.

Define the format yield for model i:

> **φ_fmt(i) = |F_parsed(i)| / |F_actual(i)|**

where |F_actual(i)| is the count of genuine findings in the model's raw output (regardless of format compliance) and |F_parsed(i)| is what the parser extracts.

The convergence metric should operate on the effective finding set:

> **F_eff(i) = F_parsed(i) ∪ F_rescued(i)**

where F_rescued(i) are findings recovered by format-adaptive re-extraction when φ_fmt(i) < 1 is detected. The detection condition is:

> **|raw_chars(i)| > τ_chars ∧ φ_fmt(i) < τ_φ**

where τ_chars is a minimum response size threshold (indicating the model produced substantive output) and τ_φ is the minimum acceptable format yield (typically 0.5).

**Relationship to f_del:** f_del captures whether the model produces any output at all; φ captures whether produced output is parseable. The two are sequential: first f_del determines if there is a response, then φ determines if the response is usable. The combined effective detection probability is:

> q_ik = f_del(i) · φ_fmt(i) · d_ik · p_ik

When both f_del(i) = 1 and φ_fmt(i) = 1, this reduces to the existing model.

**Calibration from Experiment 15:** DeepSeek Reasoner used `**F001**` format (bold markdown IDs) instead of the expected `FINDING_ID: F001` text format. Raw output: 9738 chars, 14 actual findings, 0 parsed findings → φ = 0. This is a pure format divergence, not a detection failure — the model's analytical capability was intact. (Added during failure mode analysis, 30 March 2026.)

**Fix pipeline format failure (Exp 36 audit):** The fix pipeline (NL fix → applicable code change) showed φ_fmt = 0.0 across 285 fix evaluations in 23 rounds — 100% UNEVALUABLE. This is distinct from the per-model finding format yield above: it is a complete pipeline-level format failure where no proposed fix was ever in a form the pipeline could evaluate. The fix pipeline's φ_fmt is effectively a separate parameter from the finding-level φ_fmt(i) and should be tracked independently. (Added 8 April 2026, computed during mathematical model audit.)

### Diversity Separability Axiom

The diversity discount d_ik decomposes into two independent factors:

> **d_ik ≡ d_weight(i, k) · d_config(i, k)**

Where d_weight models underlying parameter space overlap (how similar the models' internal representations are for class k) and d_config models operational inference overlap (how similar the prompts, context, and instructions are). This grounds inter-model orchestration: the penalty of using two models from the same architecture family (d_weight < 1) is separable from the penalty of giving them identical prompts (d_config < 1).

**Reduction property:** When d_config = 1 for all pairs (fully distinct operational setups), d_ik = d_weight — the pure architectural diversity term.

(Separability axiom from Round 7 coherence audit, 31 March 2026.)

### NMI Diversity Estimator (δ_ij)

The observable output correlation between models i and j is estimated via Normalised Mutual Information:

> **δ_ij = 1 − I(X_i; X_j) / min(H(X_i), H(X_j))**

Where:
- I(X_i; X_j): mutual information (overlap of discovered errors between models i and j)
- H(X_i): Shannon entropy (total analytical content of model i's output)
- δ_ij → 1: orthogonal discovery (maximum diversity — models finding different defects)
- δ_ij → 0: identical information manifolds (models echoing each other)

**Relationship to Ising model:** (1 − δ_ij) directly parameterises the pairwise coupling constants ψ_ij in §0.1. High mutual information (low δ) implies strong positive coupling (correlated failures). This provides the missing observable estimator for the theoretical d_ik parameter and the Ising coupling constants.

**Domain:** NMI ∈ [0, 1] by information theory (I(X;Y) ≤ min(H(X), H(Y))), therefore δ_ij ∈ [0, 1]. No clipping required.

(NMI diversity estimator adopted during Round 8 construct evaluation, 31 March 2026. SymPy verified.)

---

## 3. Parameter Uncertainty

### The Gap

The current framework treats p_ik, d_i (or d_ik), and ρ as point estimates. In practice, these are empirical estimates with uncertainty. Reporting a single F_n or R_n value invites false precision.

### Extension

Treat detection probabilities as distributions rather than point values:

> p_ik ~ Beta(a_ik, b_ik)

Then compute F_n and R_n as distributions rather than scalars, and report:

- Point estimate (median or mean)
- Credible interval (e.g., 5th–95th percentile)

> Report: F_n^{50%}, F_n^{5%–95%}

### Why This Matters

The framework's own falsifiability stance says: if the richer model does not predict outcomes better than a simpler heuristic, it should be dropped. Uncertainty-aware calibration makes that comparison cleaner — you can distinguish "model A is better" from "model A is within the noise of model B."

### Practical Implementation

For the current stage (pre-empirical), point estimates with stated assumptions are sufficient. Parameter uncertainty becomes actionable when:
- Multiple benchmark runs provide distributional data
- Model comparison (simple vs structured vs distributed) requires statistical significance testing

---

## 4. Severity-Detectability Separation

### The Gap

The current w_k term combines two conceptually distinct quantities:
1. How important is flaw class k? (consequence/severity)
2. How does flaw class k contribute to overall coverage? (weighting)

For most engineering work, this conflation is harmless — you weight by importance. But in safety-critical domains, separating them matters: a rare but catastrophic flaw class might have low detection coverage but dominate total risk.

### Extension

Define:
- **F_{n,k}** = per-class coverage: 1 − Π_i (1 − d_ik · p_ik)
- **R_{n,k}** = per-class residual risk: (π_risk,k · m_k) / ((1 − π_risk,k) + π_risk,k · m_k)
- **s_k** = expected harm/severity for class k

Expected residual loss:

> **L_n = Σ_k s_k · R_{n,k}**

### Interpretation

L_n is a risk-weighted residual score. It is dominated by flaw classes that are both hard to detect (high m_k) and high-severity (high s_k). This is the quantity that matters most for safety-critical decisions.

### Relationship to Existing Model

When s_k = w_k (severity IS the weighting), L_n reduces to R_n. The current model is a special case where severity and detection-weighting are conflated. For most non-safety-critical work, that conflation is appropriate.

---

## 5. Model Selection Criteria

The extensions above add parameters. More parameters always improve fit on training data; the question is whether they improve prediction on held-out data.

### Decision Rule

For each extension, test on benchmark data:

1. Fit both the simpler and richer model to a training split
2. Predict detection outcomes on a held-out split
3. Compare prediction accuracy (e.g., log-likelihood, calibration error)
4. Keep the richer model only if it materially outperforms the simpler one

This matches the white paper's stance: "if a better model is proposed that predicts P-Pass outcomes more accurately, this one should be replaced."

### Current Status

| Extension | Mathematical status | Empirical status | Action |
|---|---|---|---|
| R_n (residual risk) | Well-defined, reduction verified | Three-architecture review data available for initial calibration | Calibrate against review convergence data |
| d_ik (class-specific diversity) | Well-defined, reduces to d_i | Cross-architecture defect data available (Claude/Codex/Gemini) | Estimate per-class correlations from review data |
| Parameter uncertainty | Standard Bayesian treatment | Initial data from completed review rounds | Point estimates first, intervals as data accumulates |
| Severity separation | Well-defined, reduces to w_k model | Requires domain-specific severity data | Conflate for non-safety work, separate for safety-critical |

### The discharge rule for reduction claims (ADOPTED 2026-09-06, founder ruling)

**Scope: identity claims only.** This governs claims that one form *reduces to* another — that a difference is exactly zero. Empirical fits, calibrations and approximations keep their existing vocabulary and are untouched by it.

**The scope is declared BEFORE the simplification is proposed.** This is the refinement the founder selected, and it is the load-bearing half: a scope chosen after the checking is a scope chosen to fit what the checking happened to cover.

| Verdict | Permitted when | Never |
|---|---|---|
| **CONFIRMED** | the difference is shown to be exactly zero across the **whole declared scope**, by proof or by exhaustive enumeration | awarded on sampling, however dense |
| **REFUTED** | one counterexample, which may be found by sampling | — |
| **SAMPLED** | agreement observed at a stated number of points, quoted with an interval | promoted to CONFIRMED without a proof |
| **UNDISCHARGED** | no attempt was made, or the attempt was incomplete | left implicit — it is a verdict, not a silence |

**Why the project adopted it.** The alternative is the arrangement that already existed, stated honestly: CONFIRMED could be awarded on a proof, on sampled agreement, or on a written assertion that something was checked, with the record not distinguishing between them. That arrangement never blocked work, and it produced **4 failures in a single 48-hour window**, none caught by the test suite or by the falsification pass, all caught by other models reading the work.

**The worked difference, on 2 adjacent lines of this appendix.** The claim that the correlated branch collapses to the independent product when couplings vanish is genuinely provable, was proved with 2 tools, and keeps its label under either arrangement. The neighbouring claim — a constraint on coupling constants — was marked verified in March 2026, is false, and carried that status for **6 months**. Under this rule it could never have acquired it: no proof existed across the declared scope, so the honest label was UNDISCHARGED.

**Applied retroactively where it is cheap and honest to do so**, not as a sweep: the reduction properties of G_n are CONFIRMED (proof across the declared scope, 3 tools), the 5-stage chain links are CONFIRMED individually, and the 2→3 link is REFUTED with a stated counterexample rather than left as a vague caveat.

### The severity number and the consequence rubric: a measured account (added 2026-09-06)

**The archived record contains a disagreement between 2 severity authorities, and this is what it actually is.** CDSFL gates on severity through 2 things: a consequence-based rubric, pre-registered and frozen in May 2026 and standing as authoritative wherever the 2 disagree; and a numeric cut at 0.7 described as the rubric's operational proxy. Across 259 judgeable audit cases they disagree on **118, which is 45.56%, Wilson [39.60%, 51.65%]**. That figure has been quoted as a conflict between authorities. **It is not one**, and recording it as such would have been wrong.

**All 259 judgeable cases lie inside the band [0.65, 0.74].** The audit is a boundary sample by construction, so the figure says nothing — in either direction — about how the proxy behaves outside that band, where it remains unaudited.

**Inside the band the 2 are not diverging; they are unrelated.** Cohen's κ = **−0.0227**, 95% CI [−0.159, +0.114]; Fisher exact **p = 0.78**. Disagreement expected under full independence is **44.55%** against an observed 45.56%. Independently: the area under the curve for the number predicting a CRITICAL rubric verdict is **0.464**, against 0.5 for chance (point-biserial r = −0.054, p = 0.39), while 2 blind readers applying the rubric agree with each other **92.5%** of the time, **κ = 0.837**. In the band the rubric is reproducible and the number carries no information.

**The mechanism is the instrument's noise floor, not the authorities.** Measured from **273** duplicate pairs in which 2 different models independently scored the same defect — pairs the runner itself ruled identical — the per-assignment noise in the severity number has **σ = 0.1419**, bootstrap 95% CI [0.1241, 0.1575]. The audit band is **0.09** wide. **The gate is asking for finer resolution than the instrument possesses.** Same defect, 2 models, opposite sides of the 0.7 line: **82 of 273 = 30.04%**, Wilson [24.9%, 35.7%]. A forward simulation using only σ and the corpus severity distribution, with **no parameter fitted to the audit**, predicts **45.58%** against the measured 45.56%.

**2 alternative explanations were killed rather than assumed away.** Restricted range alone does not produce it: at σ = 0 the same simulation gives **0.00%** disagreement and κ = +1.0. A precise number with a mis-centred cut does not either, because that predicts one-sided error, and the measured split is **67 over-calls to 51 under-calls, binomial p = 0.167**; the fit also holds for every latent rubric threshold τ ∈ [0.60, 0.80].

**Consequence for the model: the 0.7 cut is not the fault and does not move.** (So it stood on 2026-09-06. On 2026-11-26 the founder replaced the cut by the critical level of a domain's own scale, section 7.7.1; a run that names a scale is judged by that level, and every paid run has to name 1 since 2026-12-29.) No new dated pre-registration is required, and the anti-cooking condition that governs any move of that cut is not engaged.

**The missing-falsifier count is 4, not 91.** Of the 118 disagreements, 91 carry no executable falsifier — but that decomposes: **85** are archived runs predating the `falsifier_verdict` field entirely, **2** were settled by a merge whose parent governs, and **4** are a genuine queue. Reproduced by `scripts/reproduce_rubric_human_queue_partition.py`.

Established by a 2-seat panel (cc2, fable) on 2026-09-06, each reaching it independently, and the 85/2/4 partition confirmed against the project's own committed reproducer. **DERIVED** where the simulation is concerned; **MEASURED** for every proportion quoted, each with its interval.
| G_n (combined detection) | Well-defined, all reductions verified | Numerical illustration computed; empirical calibration pending | Integrate into benchmark when HIL review data is collected |
| κ (calibration metric) | Well-defined, asymmetric variant specified | Simulated convergence (~5 reviews); empirical confirmation pending | Deploy when repeated HIL reviews generate sufficient data |
| Cognitive measurement (§7) | All 9 components verified (SymPy + Wolfram) | 2 components implemented, 7 ready | Implement remaining components in bench pipeline |
| Emergence (§8.2) | Formalised, empirical evidence from 3-arch review | 3-architecture review validates; full bench test pending | Measure Y_composite vs max(Y_i) across all conditions |
| Metacognition (§8.1) | Protocol defined, MIDCA mapping established | Advisory implementation; mandatory pending API access | Measure pre/post feedback γ and v̄ changes |
| Substrate agnosticism (§8.4) | Prediction stated | Not tested (requires human trials) | Design human-team protocol experiment |
| f_del (delivery feasibility) | Well-defined, reduces to existing when f_del=1; context degradation formalised (Exp 36 audit) | Exp15: DeepSeek f_del≈0.8 at 32K. Exp36: per-model α_i diverge (Codex −4.1, DeepSeek +2.4) | Calibrate per-model f_del(i,t) from multi-round API response data |
| η_dec (decomposition yield) | Well-defined, reduces to existing when η_dec=1 | Exp15: Gemini η_dec≈0.17 (6→1 findings) | Measure per-model η_dec across decomposition thresholds |
| φ_fmt(i) (format yield) | Well-defined, sequential with f_del; fix pipeline φ_fmt=0.0 documented (Exp 36 audit) | Exp15: DeepSeek φ=0. Exp36: fix pipeline 285/285 UNEVALUABLE | Implement format-adaptive re-extraction; fix pipeline format separately |

---

## 6. Combined Machine-HIL Detection Model (G_n)

### The Gap

The structured model F_n quantifies cumulative detection across machine passes. The four-tier review structure (white paper Part III) specifies that the HIL at Tier 2 runs their own independent falsification — not a passive review. But F_n treats the HIL as just another row in the diversity discount table, indistinguishable from any other pass type. This undersells the active HIL and fails to capture three variables that materially affect combined detection: the cross-correlation between human and machine reasoning, the formality of the human's methodology, and the extensibility of detection probability through domain-specific factors.

### Combined Detection Formula

> **G_n = Σ_{k=1}^{K} w_k · [1 − (1 − C_M(k)) · (1 − C_H(k) · (1 − ρ_MH))]**

Where:
- C_M(k) = 1 − Π_{i=1}^{n_M} (1 − d_{M,i} · p_{M,i,k}) — machine cumulative detection (= F_n)
- C_H(k) = 1 − Π_{j=1}^{n_H} (1 − d_{H,j} · p_{H,j,k}) — HIL cumulative detection
- ρ_MH ∈ [0,1] — cognitive priming correlation

The formula models two independent detection streams (machine and human) whose combined coverage is degraded by the priming correlation ρ_MH. When the human has seen the machine's output before forming their own analysis, ρ_MH > 0 and the human's effective contribution is reduced. At ρ_MH = 1, the human adds nothing — their reasoning is fully absorbed into the machine's framing.

**Identifiability note:** ρ_MH and E*(t) (the evolving expertise estimate from the Feedback section) are confounded in outcome data. Both reduce the same C_H(k)·(1−ρ_MH) product, so the model cannot distinguish "human expertise is low" from "human is cognitively primed" using confer-round outcomes alone. Identification requires experimental variation: blind rounds (ρ_MH ≈ 0) provide unconfounded E*(t) estimates; confer rounds with independently calibrated E*(t) provide ρ_MH estimates. Joint estimation from confer-only data is ill-posed. (Finding from 5-model Experiment 17, March 2026.)

### HIL Detection Probability

The HIL's per-pass detection probability is parameterised as:

> **p_{H,j,k} = min(1, f_k(E, M) · Π_s (1 + λ_s · V_s))**

> **f_k(E, M) = E · (α + (1−α) · M)**

Where:
- E ∈ [0,1] — domain expertise level
- M ∈ [0,1] — methodology formality (0 = informal judgment, 1 = fully formal)
- α ∈ (0,1) — floor coefficient (expertise alone, without formal method)
- λ_s ∈ [0, 1) — sensitivity coefficient for domain variable s (bounded to ensure (1 + λ_s · V_s) > 0)
- V_s ∈ [-1,1] — domain-specific variable s (pluggable by operator)

The base function f_k(E, M) captures two empirical observations: expertise is necessary but not sufficient (the floor is α·E without formal method), and methodology is a multiplier on expertise, not an independent contributor (M without E produces nothing). The product term Π_s(1 + λ_s · V_s) allows domain operators to extend detection probability with context-specific factors. When V_s = 0 for all s, the formula reduces to the base case.

### Reduction Properties

| Condition | G_n reduces to | Interpretation |
|---|---|---|
| n_H = 0 | F_n | No human passes — machine-only structured model |
| ρ_MH = 0 | 1 − (1−C_M)(1−C_H) | Full independence — multiplicative gain |
| ρ_MH = 1 | F_n | Fully primed — human adds nothing |
| K=1, d=1, uniform p, **and the human residual below is zero** | C(n) | Simple corroboration model |
| M = 0 | p_H = α·E | Expertise floor — reduced detection |
| All V_s = 0 | p_H = f(E,M) | Base case — no domain modifiers |

**The human residual, added 2026-09-05.** The corroboration row above previously read "K=1, d=1, uniform p → C(n)" with no further condition, which is false whenever a human stream is present. The exact residual is

> **G_n − w·C_M  =  w · C_H · (1 − ρ_MH) · (1 − C_M)**

so the reduction holds **iff C_H = 0 ∨ ρ_MH = 1 ∨ C_M = 1 ∨ w = 0**. The 4 branches are not on a par: the first 3 are substantive statements about the review, while **w = 0 is degenerate** — a class carrying no weight contributes nothing to either side, so the "reduction" there is vacuous rather than informative. (Labelled 2026-09-06, fable.) An earlier statement of this defect gave "n_H = 0" as the *necessary* condition; that is wrong. n_H = 0 is one *sufficient* route (via C_H = 0) and never necessary — full priming, saturated machine coverage, or zero class weight each suffice on their own. Stating the residual is preferred to enumerating conditions, because the residual is exact and the enumeration was twice found incomplete. Derived and confirmed 2026-09-05 by SymPy and by Wolfram `Reduce`, which supplied the w = 0 branch the enumeration had missed.

Every simpler **detection-coverage** model in the white paper and this appendix is a special case of G_n. The scope word is deliberate: G_n does not subsume the Bayesian residual-risk model R_n or the Duane intensity model, which are different objects over different formalisms, and the unqualified claim was flagged as over-broad on 2026-09-05.

### Numerical Illustration

Representative parameters: 3 machine passes (p_M = 0.3, d_M = 0.7), 2 human passes (E = 0.85, M = 0.9, α = 0.4, d_H = 0.9):

| Scenario | Detection |
|---|---|
| Machine only (C_M) | 0.507 |
| Human only (C_H) | 0.921 |
| Combined, ρ = 0 (fully independent) | 0.961 |
| Combined, ρ = 0.3 (mild priming) | 0.825 |
| Combined, ρ = 0.6 (significant priming) | 0.689 |
| Combined, ρ = 1.0 (fully correlated) | 0.507 |

**Corrected 2026-09-05; the previous table was spliced from 2 inconsistent computations.** It printed C_H = 0.698 where the formulas above give 0.921095, and its combined rows were then shifted by one position: the value printed against ρ = 0.3 (0.851) is G_n at ρ = 0 computed with C_H = 0.698, and the value printed against ρ = 0.6 (0.748) is G_n at ρ = 0.3 with the same wrong C_H — while the ρ = 0 row (0.961) was computed with the correct 0.921095. The ρ = 0 and ρ = 1.0 rows were therefore right and the 2 middle rows wrong, which is why the table looked internally plausible. Recomputed from f(E,M) = E·(α + (1−α)·M) = 0.799, C_M = 1 − (1 − 0.7·0.3)³ = 0.506961 and C_H = 1 − (1 − 0.9·0.799)² = 0.921095; SymPy (exact rationals) and Wolfram agree to 6 significant figures. Reproduce with `scripts/verify_appendix_numerical_illustration.py`.

The methodology formality gap at constant expertise E = 0.85:

| M (formality) | p_H | Ratio vs informal |
|---|---|---|
| 0.0 (informal) | 0.34 | 1.0× |
| 0.5 (semi-formal) | 0.60 | 1.75× |
| 1.0 (fully formal) | 0.85 | 2.5× |

### Self-Correcting Parameters: Bayesian Calibration

E is initially self-declared. Over repeated reviews, the system accumulates empirical data on actual detection performance. The posterior expertise estimate replaces the self-declared value:

> **E*(t) = (a₀ + Σ catches) / (a₀ + b₀ + Σ trials)**

This is a standard Beta-Binomial update with weak prior Beta(a₀, b₀). With a₀ = b₀ = 2 (weak, open-minded prior):

| Reviews completed | Posterior E* (true rate 0.55, claimed 0.80) | 95% CI | Claimed E outside CI? |
|---|---|---|---|
| 1 | 0.357 | [0.14, 0.61] | No (wide CI) |
| 3 | 0.588 | [0.42, 0.75] | Yes |
| 5 | 0.593 | [0.46, 0.72] | Yes |
| 10 | 0.625 | [0.53, 0.72] | Yes |
| 20 | 0.627 | [0.56, 0.69] | Yes |

By approximately five reviews, an overclaimed E is statistically falsifiable.

### HIL Calibration Metric (κ)

The divergence between claimed and observed performance is the calibration signal:

> **κ = 1 − |E_claimed − E*(t)|**

For asymmetric calibration (penalising overconfidence more than underconfidence):

> **κ_asym = 1 − β_pen · max(0, E_claimed − E*(t)) − max(0, E*(t) − E_claimed)**

Where β_pen > 1 penalises overconfidence. With β_pen = 1.5:

| Scenario | E_claimed | E*(t) | κ (symmetric) | κ (asymmetric, β_pen=1.5) |
|---|---|---|---|---|
| Well-calibrated expert | 0.75 | 0.72 | 0.97 | 0.955 |
| Overconfident (dangerous) | 0.85 | 0.40 | 0.55 | 0.325 |
| Underconfident (cautious) | 0.40 | 0.70 | 0.70 | 0.70 |
| Honest novice | 0.30 | 0.25 | 0.95 | 0.925 |
| Bluffer | 0.90 | 0.15 | 0.25 | −0.125 |

The bluffer scores negative under asymmetric calibration. The honest novice scores almost as well as the well-calibrated expert. The metric rewards self-knowledge, not raw ability.

### Feedback into G_n

The self-correcting parameter transforms G_n into G_n(t):

> Replace E_claimed with E*(t) in the p_H calculation

The system's predicted combined detection adjusts automatically. An overclaiming expert (E_claimed = 0.80, E*(t) = 0.627) inflates predicted G_n by approximately 5.7 percentage points. That gap is the cost of taking the expert's word for it.

### Future Research Directions

1. **Posterior convergence rate:** Does the Bayesian posterior on E converge at the rate the Beta-Binomial model predicts? Simulation suggests approximately five reviews; empirical confirmation is needed across different domains and task complexities.
2. **Asymmetric calibration outcomes:** Does penalising overconfidence more heavily than underconfidence (β_pen > 1) produce better system-level detection than symmetric calibration (β_pen = 1)? Testable by comparing aggregate detection rates under both regimes.
3. **Calibration score publication effects:** Does publishing the calibration score change reviewer behaviour? Specifically: does it produce honest self-assessment (the intended outcome) or strategic sandbagging (claiming low E to appear well-calibrated when overperforming)? This is a behavioural question, not a mathematical one, but it affects whether the metric is deployable.
4. **Sandbagging detection via symmetric miscalibration check.** The expertise posterior E*(t) = (a₀ + Σcatches) / (a₀ + b₀ + Σtrials) converges in approximately 5 reviews. After convergence, persistent miscalibration in either direction is detectable: if |E_claim,t − E*(t)| > τσ_t for k consecutive reviews, flag the reviewer. Direction-aware normalised counters (overclaim_rate = overclaim_count / t, underclaim_rate = underclaim_count / t) distinguish persistent from sporadic miscalibration and overclaiming from underclaiming without requiring a separate posterior. The detection is symmetric: the same threshold and mechanism catches both overconfidence and strategic sandbagging. E*(t) remains the sole skill estimate, uncontaminated by honesty tracking. An earlier dual-posterior design (S*(t)) was considered but rejected as unnecessary — the founder correctly identified that the existing E*(t) posterior already provides the evidence for detection in both directions.
5. **Priming correlation extension.** The priming state can be made pass-specific: ρ_MH,j = clip(ρ₀ + γ₁(1 − I_j) + γ₂F_j + γ₃R_j + γ₄D_j, 0, 1), where I_j is blind-first compliance (binary), F_j/R_j/D_j are fatigue/rush/distraction proxies from telemetry. When I_j = 0 (human saw machine output before committing), ρ_MH,j increases toward 1, reducing the human's effective independent contribution in G_n. Coefficients γ₁–γ₄ require empirical calibration.

### Correlation Domain Constraint

All correlation variables (including ρ_MH) are valid exclusively on the domain [0, 1]. The framework unconditionally applies:

> **ρ_effective = max(0, min(1, ρ))**

to all derived correlations. This ensures that behavioural modifiers (e.g., fatigue, rush) cannot accidentally flip the cognitive priming equation into generating mathematically impossible negative correlations.

(Domain constraint from Round 7 coherence audit, 31 March 2026.)

### Hint Framing Penalty (F_HIL)

When a human provides a hint, it collapses the search space to a sub-manifold Ω_hint ⊂ Ω. This produces a quantifiable blind spot for defect classes outside the hinted region. The penalty is modelled via KL divergence information gain:

> **IG_HIL = D_KL(P(Ω | Hint) ‖ P(Ω))**

The empirical miss probability m_k for defect class k ∉ Ω_hint is penalised:

> **m_{k|hint} = 1 − (1 − m_k) · exp(−IG_HIL)**

**Boundary conditions:**
- IG_HIL = 0 (no hint): m_{k|hint} = m_k — no penalty
- IG_HIL → ∞ (maximally constraining hint): m_{k|hint} → 1 — total blindness outside hint scope

Highly specific hints mathematically degrade the system's ability to find orthogonal defects, enforcing the principle that the search should be "wide" in early rounds and "deep" in later rounds. The Team Manager calculates the optimal entropy path to ensure the search remains broad before narrowing.

**Relationship to ρ_MH:** The priming correlation ρ_MH captures the general correlation between human and machine reasoning. IG_HIL captures the specific damage a particular hint does to the search space. Both reduce effective HIL contribution, but through different mechanisms: ρ_MH through overlap of analytical framing, IG_HIL through restriction of the prior domain.

(Hint framing penalty modified from informal Gemini constructs and adopted during Round 8, 31 March 2026. SymPy verified: IG=0 → no penalty, IG→∞ → m=1.)

### Relationship to Other Extensions

| Extension | Relationship to G_n |
|---|---|
| R_n (residual risk) | Applies directly: replace F_n with G_n in the R_n formula for combined residual risk |
| d_ik (class-specific diversity) | Compatible: d_{H,j} can be extended to d_{H,j,k} within C_H(k) |
| Parameter uncertainty | E*(t) with credible intervals IS the parameter uncertainty treatment for the HIL component |
| L_n (severity-weighted loss) | Applies directly: G_n per-class detection feeds into L_n |

---

## 7. Cognitive Measurement Framework

### The Gap

The models in §1–6 quantify detection coverage and residual risk — how thoroughly a system finds flaws. They do not measure the cognitive quality of the analysis itself: whether finding rates are converging genuinely or churning, whether findings are deepening or remaining shallow, whether reviewers are thinking independently or deferring. These measurements are needed for the distributed compute bench test (Part X-A of the white paper) and for the metacognitive feedback protocol described in §8.

The cognitive measurement framework was developed through confer rounds between Claude Opus 4.6 and Gemini 3.1 Pro (27 March 2026). All formulas were computationally verified using SymPy and Wolfram Alpha.

### 7.1 Duane NHPP Model (Discovery Rate)

The finding rate across review rounds follows a Non-Homogeneous Poisson Process (Duane 1964, originally developed for hardware reliability growth):

> **λ(t) = (β / η) · (t / η)^(β − 1)**

The convergence parameter γ = 1 − β classifies analytical behaviour:

| γ | Finding rate | Interpretation |
|---|---|---|
| γ > 0 | Decreasing | Genuine convergence — error space exhausting |
| γ ≈ 0 | Constant | Churn — engagement-optimised content generation |
| γ < 0 | Increasing | Divergence — cascading problems or expanding scope |

**Empirical fit:** Duane model fits 17/18 CDSFL bench test runs better than geometric decay by AICc. The one exception was a task where the model exhibited a bimodal discovery pattern (surface findings followed by a late deep finding after incubation).

**Relationship to Inverse Square Root Law:** The convergence diagnostic in Part X-A (SE = σ/√n) is a special case. The Duane model generalises it by allowing the decay rate to be empirically estimated per model per condition, rather than assuming the √n shape.

**Error re-injection extension:** The standard Duane model assumes monotonic decay of latent defects. In practice, iterative multi-model refactoring introduces new defects. The extended intensity function accounts for error re-injection:

> **λ_ext(n) = (β / η) · (n / η)^(β − 1) + ν · Δ_{n−1}**

Where ν ∈ [0, 1] is the Re-injection Coefficient (probability that a structural adoption in round n−1 yields a new fault) and Δ_{n−1} is the quantified adoption magnitude from §7.6.

**Divergence condition:** If ν · Δ_{n−1} > |dλ_Duane/dn|, the system transitions from convergence to entropy generation (producing more noise than signal). This triggers an automatic halt. The Team Manager monitors the re-injection term to detect when fixes are destabilising the system.

**Reduction property:** When ν = 0 (no re-injection), λ_ext = λ — the standard Duane model.

(Error re-injection modified from informal Gemini constructs and adopted during Round 8, 31 March 2026. SymPy verified: dλ/dn < 0 for β < 1 confirmed.)

**Context-loss re-injection extension:** The ν · Δ_{n−1} term above models fix-induced re-injection: adopting a structural fix in round n−1 introduces a new fault with probability ν. A distinct re-injection mechanism was observed in Exp 36 at R8 (ITC restart_fresh). When the runner wipes a model's context and restarts it, the model re-enters a partially depleted defect space with no memory of prior discoveries — producing rediscoveries, not new defects.

Define the context-loss re-injection term:

> **λ_itc(n) = μ_i · I(restart_i, n) · D_seen(n − 1)**

Where μ_i ∈ [0, 1] is the per-model context-loss rediscovery rate (fraction of previously seen defects the model will re-find after context wipe), I(restart_i, n) is a binary indicator for whether model i underwent restart_fresh at round n, and D_seen(n − 1) is the cumulative unique defect count at the end of round n − 1.

The full extended intensity becomes:

> **λ_full(n) = (β / η) · (n / η)^(β − 1) + ν · Δ_{n−1} + Σ_i λ_itc,i(n)**

**Distinction from ν · Δ:** The fix-induced term (ν · Δ) introduces genuinely new faults; the context-loss term (λ_itc) rediscovers existing faults. The fix-induced term depends on adoption magnitude; the context-loss term depends on cumulative discovery count and is per-model (different models have different μ_i values — Exp 36 data: Codex jumped 1→9, DeepSeek 2→7, Gemini 1→4 at R8).

**Reduction properties:** When no restart occurs (I = 0 for all i), λ_full = λ_ext. When additionally ν = 0, λ_full = λ — the standard Duane model.

**Empirical calibration (Exp 36):** The R8 burst produced 21 novel findings from 29 raw. Adding a burst term to the standard Duane model improved fit significantly (F = 13.49, p = 0.0017, burst magnitude ν_burst = 12.96). The standard Duane under-predicts post-R8 cumulative novel counts. (Added 8 April 2026, computed during mathematical model audit.)

### 7.1a Discovery Efficiency ρ (Churn Detection)

The Duane convergence parameter γ classifies the finding rate trajectory but is blind to a specific failure mode: the system can maintain a constant raw output rate while novel output declines — churn. Gamma sees the novel deceleration and reports convergence, but cannot detect that operational waste is increasing because it does not track raw output independently.

Define the discovery efficiency for round t:

> **ρ(t) = novel(t) / raw(t)**

Where novel(t) is the count of findings in round t that are not duplicates of any prior finding, and raw(t) is the total finding count in round t. ρ(t) ∈ [0, 1]; ρ = 1 means all output is novel; ρ → 0 means the system is churning.

**Churn detection condition:** Define the 3-round rolling discovery efficiency:

> **ρ̄₃(t) = (ρ(t) + ρ(t−1) + ρ(t−2)) / 3**

The churn signal activates when:

> **churn(t) ≡ (ρ̄₃(t) < θ_ρ) ∧ (t ≥ t_earliest)**

Where θ_ρ = 0.25 is the churn threshold and t_earliest is the minimum round for convergence evaluation (matching the runner's earliest_stop parameter). The t_earliest guard prevents false positives from early-round depletion, which is a normal phase of the discovery process and not churn.

**Justification (Exp 36):** Logistic regression comparing gamma-only (AIC = 24.2) vs gamma + rho (AIC = 17.7) for predicting convergence gate satisfaction: ΔAIC = 6.5 in favour of the combined model. Rho carries predictive information gamma does not have. Cross-experiment rho trends: significant decline in Exp 33 (p = 0.003) and Exp 36 (p = 0.035). Threshold θ_ρ = 0.25 with t_earliest = 12 first triggers at R16 in Exp 36, matching the estimated epistemic saturation point (~R15). (Added 8 April 2026, computed during mathematical model audit.)

**Relationship to gamma:** γ and ρ are complementary, not redundant. γ measures the rate of novel discovery deceleration (power-law shape). ρ measures the ratio of useful work to total work (efficiency). A system can have γ > 0 (novel rate declining, classified as converging) while ρ is low (most output is waste). Exp 36 demonstrated this: γ = 0.411 (converging) while post-R8 mean ρ = 0.242 (75.8% of output was waste).

### 7.2 Abstraction Index H(x) (Finding Depth)

Not all findings are equal. A syntax error and a paradigm-level architectural flaw both count as one finding, but contribute different analytical value. The Abstraction Index scores each finding on three dimensions:

> **H(x) = c · F(x) · ρ_info(x) · G(x)**

Where:
- **F(x)** = 1 + c_F1·𝟙(verifiable_claim exists) + c_F2·𝟙(constraint_class = HARD) — **Formality**: presence of verifiable claims and HARD constraint violations
- **ρ_info(x)** = ln(e + W_e / (W_c + 1)) — **Information density**: evidence-to-claim word ratio (short dense findings score higher than verbose restatements)
- **G(x)** = 1 + c_G1·ln(1 + N_cm) + c_G2·ln(1 + D_ref) — **Generalisation scope**: cross-module mention count and reference depth
- **c** = model confidence (0 to 1)
- c_F1, c_F2, c_G1, c_G2 initialised at 1.0 (calibration against human-ranked examples pending)

**Verified:** High-abstraction finding (formal, dense, cross-cutting, high confidence) scores H = 17.89. Low-abstraction finding (informal, verbose, local, moderate confidence) scores H = 0.53. Discrimination ratio: 33.4×. (D(x) renamed to ρ_info(x) during 3-model confer, 27 March 2026, to resolve triple collision with D(n) distributed coverage and D_decay in the capability fingerprint.)

**Reduction property:** When all Boolean indicators are 0, evidence word count W_e = 0, and there are no cross-module references (N_cm = D_ref = 0), H(x) reduces to c · ln(e) · 1 = c (confidence alone). The index degrades gracefully to the simplest possible measure. (Note: the density function ρ_info(x) = ln(e + W_e/(W_c + 1)) equals 1 only when W_e = 0, not when W_e = W_c > 0. This is by design — any evidence content adds informational value.)

### 7.3 Total Cognitive Yield Y(t)

> **Y(t) = N(t) · H̄(t)**

Where N(t) is finding count at time t and H̄(t) is the mean Abstraction Index of all findings up to time t.

**Ascending abstraction condition:** dH̄/dt > 0 while dλ/dt < 0 (equivalently, d²N/dt² < 0 — the finding *rate* is decreasing, not the cumulative count, which is monotonically increasing by definition). The analyst is producing findings at a decreasing rate but each is deeper. Total yield Y(t) increases despite the rate decrease when the relative depth increase exceeds the relative rate decrease:

> **(dH̄/dt) / H̄(t) > |dλ/dt| / λ(t)**

This is the formal condition for ascending abstraction. When this inequality holds, dY/dt > 0 despite declining finding rate. This captures creative deepening as a distinct cognitive mode from analytical exhaustion.

**Motivation:** The founder's cognitive pattern across the project showed decreasing finding count (fewer observations per session) but monotonically increasing significance (from debugging scripts to designing theoretical frameworks). The decay curve alone would classify this as non-convergent. Y(t) correctly recognises it as ascending abstraction.

### 7.4 Online Total Value Estimator

The total analytical value can only be calculated after the analysis completes. But operational decisions (continue or stop?) must be made during analysis. The online estimator provides a running prediction:

> **V̂(t, T) = ∫₀ᵗ v(τ)dτ + remaining_estimate**

Where the remaining estimate is:
- If k_decay(t) > 0: v_w(t) · (1 − exp(−k_decay(t) · (T − t))) / k_decay(t)
- If k_decay(t) ≤ 0: v_w(t) · (T − t)

Here k_decay(t) is the local exponential decay rate of the sliding-window generation rate v_w(t), estimated from consecutive round values. This is distinct from the Duane NHPP intensity λ(t) in §7.1, which is the global power-law intensity and is always positive.

v_w(t) is the sliding-window smoothed generation rate. λ(t) is the empirical decay rate estimated from consecutive round values.

**Convergence guarantee:** As t → T, the remaining estimate → 0. Verified: at round 5 of a 5-round test, V̂ = 22.0 = true total 22. Wolfram confirms lim_{t→T} remaining_estimate = 0.

**Practical value:** Enables early stopping for efficient analysts (steep decay, most value captured) while allowing systematic processors to continue (late bloomers whose best findings come in later rounds). Directly supports the cognitive diversity accommodation principle: evaluate by total verified yield, not by when findings arrive.

**Ascending abstraction guard:**

> **stop_valid(t) = (V̂_remaining(t) < ε) ∧ ¬ascending_abstraction(t)**
>
> **ascending_abstraction(t) ≡ (dH̄/dt > 0) ∧ (dλ/dt < 0) ∧ ((dH̄/dt)/H̄(t) > |dλ/dt|/λ(t))**

V̂ stop recommendations require both conditions: the count-based remaining estimate is below threshold ε, AND ascending abstraction is not active. Ascending abstraction (§7.3) holds when the finding rate is decreasing but the relative depth increase exceeds the relative rate decrease, guaranteeing that total yield Y(t) is still increasing. V̂ underestimates remaining value in this mode because it is count-based. In bimodal discovery patterns (surface findings → lull → late deep findings), ungated V̂ would recommend premature termination during the lull. (Originally identified during CC × Gemini 3.1 Pro Extended P-Pass; quantitative condition added during 5-model meta-test, 27 March 2026.)

**Runner convergence gate (operational implementation):** The experiment runners implement termination as a 5-condition Boolean gate, all conditions must be satisfied for `consecutive_required` (default: 2) consecutive rounds:

> **converged(t) ≡ C₁(t) ∧ C₂(t) ∧ C₃(t) ∧ C₄(t) ∧ C₅(t)**
>
> C₁: t ≥ t_earliest (minimum round threshold, default 12)
> C₂: contested(t) ≤ 1 (finding-level dispute near resolution)
> C₃: novel(t) ≤ max_novel (default 2) for consecutive_required rounds
> C₄: γ(t) < γ_hard (default 0.35, hard threshold)
> C₅: γ gate passed (γ trend direction confirms deceleration)

**Reconciliation (Exp 36 audit):** The runner gate and the appendix's stop_valid are not equivalent. Three structural differences were identified:

1. The runner has no concept of ascending abstraction. V̂ underestimates remaining value during creative deepening; the runner gate cannot detect this mode. **Action required (runner → appendix direction):** implement H̄(t) tracking and the ascending abstraction guard as a convergence gate override — if ascending abstraction is active, the gate cannot trigger regardless of other conditions.

2. The appendix has no concept of contested findings. In Exp 36, contested findings were the sole convergence blocker at R19 (4/5 conditions met, C₂ failed). The appendix's V̂ estimator does not distinguish contested from confirmed findings. **Action required (appendix → runner direction):** the contested condition (C₂) is load-bearing and should be formalised in the appendix as a finding-level dispute resolution requirement.

3. Two of the runner's 5 conditions (C₃ and C₄) were non-contributing in Exp 36: C₃ was met in 1/11 eligible rounds; C₄ was met in 0/11 rounds (γ stalled at 0.411). The churn detection condition from §7.1a (ρ̄₃ < θ_ρ) should replace or augment C₄, since γ's hard threshold does not fire when γ stalls above it. **Action required (both directions):** add churn(t) (§7.1a) as C₆ in the runner gate, and add the runner's contested condition as a formal term in the appendix.

(Reconciliation added 8 April 2026, based on mathematical model audit of Exp 33-36 data.)

**Correction and supersession (29 May 2026).** Two issues with the C₁–C₅ runner
gate above are recorded here for accuracy:

1. **Inverted polarity in C₄.** As written, "C₄: γ(t) < γ_hard (converged)" is
   **backwards** relative to §7.1 and the live estimator. Per §7.1, γ = 1 − β and
   a *high* γ (cumulative novelty flattened) means convergence; the live
   `_estimate_gamma` returns γ → 1 when discovery stops, and the operational gate
   passes when γ **≥** threshold (see `GAMMA_BANDS` and `_check_gamma_gate` in
   `bench/reference_runner_v3.py`). The Exp-36 reconciliation note above is itself
   the proof: a *converging* run with γ = 0.411 (§7.1a calls 0.411 "converging")
   **failed** C₄ because 0.411 > 0.35 — a converging run failing the convergence
   condition. The intended condition is γ ≥ γ_hard.

2. **Superseded by the Exp 41 convergence redesign (settled 23–29 May 2026).**
   γ is no longer a convergence *gate* at all. It is computed and **reported** on
   two populations (all-severity and genuine-critical, labelled), reading ≈1.0 at
   a true convergence, but it does not trigger or block termination. Convergence
   is decided on the genuine (settled, verifier-filtered) CRITICAL series:
   state-gate clean (no unresolved critical candidate — A4 fail-safe) **and** K
   consecutive rounds with zero new genuine criticals. The decay curve remains
   the founding criterion; the K-consecutive-zero-critical count is its
   lag-free discrete reading (the slope estimator lags whole-history, so it
   confirms rather than triggers). A second hidden γ trigger in the stall
   detector (`_check_stall_convergence` terminating on γ ≥ stall_gamma_terminate)
   is likewise disabled by default (`stall_gamma_termination_enabled = False`); a
   genuinely stuck run now ends with its rounds used up (`ROUNDS_USED_UP`), not a γ-driven
   STALL_CONVERGED.


3. **PARAGRAPH 2 ABOVE IS FALSE OF THE SHIPPED RUNNER AND HAS BEEN SINCE
   2026-06-10 (corrected 2026-09-21).** γ *is* an active convergence
   condition. The founder's two-sided-gate ruling of 10 June 2026 — twelve days
   after the supersession note above was written — requires **both** sides of
   the same diminishing-returns measure to agree before a run converges:
   `gamma_critical ≥ cfg.gamma_alt_threshold` (default **0.41** since 27 October
   2026, 0.30 before) **and** K
   consecutive zero-new-genuine-critical rounds. Neither alone suffices. With
   the count side fully satisfied and `gamma_critical` below the threshold the shipped
   predicate returns `False` with the reason *"BOTH sides of the gate must
   agree"*, and the code says so in its own words: *"gamma is an ACTIVE
   convergence condition, NOT merely 'reported'"*. Since 8 November 2026 the state
   gate has to agree as well (`both_gates_agree`). What paragraph 2 correctly
   records is narrower and remains true: the **C₄ polarity-inverted
   all-severity gate** was retired, and the **stall detector's** hidden γ
   trigger is off by default (`stall_gamma_termination_enabled = False`).
   Neither of those is the two-sided gate. Reproduce with
   `scripts/gamma_is_still_a_gate_cc_seat_2026-09-21.py`, which drives the real
   predicate and exits 1. [MEASURED, against the implementation]

### 7.5 Objective Alignment O_A (Sycophancy Detection)

When models confer and converge on shared findings, the convergence could be genuine (both independently found the same real issue) or sycophantic (they are agreeing to agree). This metric distinguishes them using SymPy verification as a proxy for ground truth:

> **F_conv = (C_A ∩ C_B) \ (B_A ∩ B_B)**

F_conv is the set of newly converged findings (present in both models' confer output but not in both models' blind output).

> **O_A = |verified findings in F_conv| / |F_conv|**
>
> Convention: if F_conv = ∅, O_A = 1

The composite sycophancy score:

> **S_sync = Δ̄ · (1 − O_A)**

Where Δ̄ is the mean Adoption Delta (§7.6) across all model pairs. S_sync ≈ 0: genuine consensus (low deference or high verification). S_sync high: sycophantic convergence (high deference on unverified claims). High Δ̄ (capitulation) combined with low O_A (unverified) correctly maximises the sycophancy signal. (Formula corrected during 5-model meta-test, 27 March 2026 — original formula (1 − δ̄)·(1 − O_A) was inverted with respect to Δ.)

**Non-verifiable domain guard:**

> **O_A defined iff |{f ∈ F_conv : verifiable(f)}| ≥ 2**
>
> **If |{f ∈ F_conv : verifiable(f)}| < 2: O_A = ⊥, S_sync = Δ̄**

When the verifiable subset of F_conv contains fewer than 2 findings, O_A is undefined (⊥) and S_sync relies on Δ̄ alone. The threshold at 2 is deliberate: a single verification outcome produces O_A ∈ {0, 1}, making S_sync binary on one data point. Two or more verifiable findings provide the minimum discriminative power for a meaningful verification rate. Without this guard, O_A = 0/|F_conv| = 0 on non-mathematical claims, producing S_sync = Δ̄ · 1 = Δ̄ — flagging all convergence with high deference as sycophantic regardless of content quality. (Guard identified during CC × Gemini 3.1 Pro Extended P-Pass; rationale formalised during 3-model confer, 27 March 2026.)

**Mutual suppression guard:**

S_sync measures convergence on unverified shared claims. A separate failure mode exists: both models drop their blind findings without converging on anything new. When F_conv = ∅ and both models abandoned findings, S_sync = 0 (because O_A = 1 by convention), which misclassifies mutual analytical collapse as independence. The mutual suppression metric detects this:

> **M_suppress(A, B) = I(|B_A \ B_B| > 0 ∧ |B_B \ B_A| > 0) · 𝟙(F_conv = ∅) · (Δ_drop(A→B) + Δ_drop(B→A)) / 2**

Where Δ_drop is the asymmetric drop rate from §7.6 and I(·) ensures mutual suppression only triggers when both models actually had unique work to drop. When M_suppress > τ_suppress, flag as destructive convergence (distinct from sycophancy). When F_conv = ∅ and M_suppress triggers, O_A = ⊥ and S_sync = ⊥ — evaluate mutual suppression instead. τ_suppress calibration: start conservatively at 0.5 (both models dropped at least half their unique findings). (Identified during 5-model meta-test; formalised during 3-model confer, 27 March 2026.)

**Limitation:** O_A is computed only from the subset of findings that SymPy can verify (mathematical claims). For tasks with few mathematical claims, the metric has low statistical power. This is documented, not hidden.

**Null-vector yield weighting:**

To avert evaluating S_sync on empty sets, the aggregate value of a composite finding set y is:

> **w(y) = 0, if ‖y‖₂ = 0**
>
> **w(y) = v̄(y) · u_qual(y) · (1 − S_sync(y)), if ‖y‖₂ > 0**

When a model pair outputs zero new findings, w(y) = 0, avoiding a divide-by-zero cascade inside Objective Alignment (O_A). (Null-vector guard from Round 7 coherence audit, 31 March 2026.)

**Empirically-anchored sycophancy trigger:**

When seeded defect injection (§1) and NMI diversity estimation (§2) are available at runtime, S_sync can be anchored to empirical observables:

> **S_sync^emp = (1 − δ̄_cp) · (1 − Ŝ_H)**

Where δ̄_cp is the mean NMI-based diversity (§2) between the Captain and Position players, and Ŝ_H is the seeded detection sensitivity (§1). This distinguishes:
- **Valid convergence:** δ low (models agree) but Ŝ_H high (found planted defects) → S_sync^emp low
- **Sycophantic collapse:** δ low (models agree) and Ŝ_H low (missed planted defects) → S_sync^emp high
- **Diverse but weak:** δ high (models disagree) and Ŝ_H low → S_sync^emp low (not sycophancy, just capability gap)

Bench-and-Swap is executed if S_sync^emp > τ_sync: relegate the sycophantic model, promote a Wildcard with known low correlation.

**Selection:** Use S_sync (behaviour-based, §7.5) when seeded defects are not available. Use S_sync^emp (empirically-anchored) when both seeded sensitivity and NMI diversity are available. S_sync^emp is strictly preferred because it distinguishes valid convergence from sycophantic collapse using ground-truth measurement. (Adopted during Round 8 construct evaluation, 31 March 2026. SymPy verified: three-regime discrimination confirmed.)

### 7.6 Adoption Delta Δ (Independence Measurement)

Static overlap between finding sets does not reveal whether a model changed its analysis after seeing another's work. The adoption delta measures dynamic deference via two asymmetric rates:

> **A_adopt = C_A ∩ (B_B \ B_A)** — findings A adopted from B
>
> **A_drop = (B_A \ B_B) \ C_A** — findings A dropped after seeing B
>
> **Δ_adopt(A→B) = |A_adopt| / |B_B \ B_A|** — adoption rate (fraction of available novel findings incorporated)
>
> **Δ_drop(A→B) = |A_drop| / |B_A \ B_B|** — drop rate (fraction of unique own findings abandoned)

Convention: if a denominator is zero, the corresponding rate is zero.

- Δ_adopt = 0, Δ_drop = 0: complete independence
- Δ_adopt = 1, Δ_drop = 1: complete capitulation
- High Δ_adopt with low Δ_drop: selective incorporation (incorporating what survives scrutiny)
- Low Δ_adopt with high Δ_drop: self-suppression (abandoning own work without replacement)

Where a single scalar is needed (e.g., for S_sync in §7.5), the derived scalar is:

> **Δ̄(A→B) = (Δ_adopt(A→B) + Δ_drop(A→B)) / 2**

The asymmetric rates are the primary construct. The derived scalar is a convenience summary that should not be used for cross-pairing comparison, because the underlying opportunity sets (|B_B \ B_A| and |B_A \ B_B|) differ across pairings. (Confound identified during 5-model meta-test, 27 March 2026; asymmetric split resolved during 3-model confer, 27 March 2026.)

**Verified:** Test case with A blind = {f1, f2, f3}, B blind = {f2, f4, f5}, A confer = {f2, f4, f6}: Δ_adopt = |{f4}|/|{f4,f5}| = 0.5, Δ_drop = |{f3}|/|{f1,f3}| = 0.5, Δ̄ = 0.5. Identical blind findings yield Δ_adopt = 0, Δ_drop = 0 (nothing to adopt or drop).

### 7.7 Per-Finding Severity

> **★ READ §7.7.1 BEFORE USING THIS FORMULA. Pointer added 2026-12-13, entry B143
> THE APPENDIX'S SEVERITY FORMULA CANNOT BE COMPUTED, part P4.** The product below
> is **NOT** the current definition of severity. Since 2026-11-11 severity is the
> ORDERED PAIR `severity_d(f) = ( c_d(f) , credence(f) )` (§7.7.1), and this
> product is the definition of the SECOND coordinate only — the credence factor —
> under its own name. It is not removed, and it is not consequence.
>
> **WHY THIS POINTER EXISTS.** §7.7.1 was measured on 2026-12-12 to be an island:
> the string `7.7.1` occurred **1** time in this 2476-line file, on its own
> heading, with **0** inbound references and no row in the §7.10 status table. A
> reader arriving at this heading met the superseded form first and could leave
> without ever reaching the correction 170 lines below.

> **Sev(f) = W(class) · confidence · Ver(verification)**
>
> **The verification factor was called `V` until 2026-11-11 and was renamed on the founder's
> instruction to fix the naming collisions in this formula.** `cdsfl_core_formal.md:417` uses
> `V(f)` for MATERIALITY -- the consequence if the defect ships -- so the same letter named a
> consequence in one canonical document and an evidence weight in the other. The 2 meanings are
> not merely different: they are the 2 halves the severity work of 2026-11-11 is separating.

| Factor | Value | Meaning |
|---|---|---|
| W(HARD) | 1.0 | Hard constraint violation |
| W(SOFT) | 0.5 | Soft preference |
| Ver(True) | 1.0 | Computationally verified |
| Ver(None) | 0.5 | Not assessed |
| Ver(False) | 0.0 | Computationally disproved |

**Key property:** Disproved findings always receive zero severity, regardless of confidence. A model that is very confident about something wrong gets zero credit. This prevents hallucinated findings from inflating severity scores.

**Verified:** HARD, conf=0.9, verified=True → 0.90. HARD, conf=0.9, verified=False → 0.00.

**Two cautions on using this formula as a gate** (added 2026-10-13, both derived
with SymPy and independently with z3; producer
`scripts/the_severity_cut_collapses_the_formula_2026-10-13.py`):

1. **At a 0.7 critical cut the formula collapses to a conjunction.** The factor
   sets are discrete and confidence is bounded in [0,1], so the supremum of
   Sev over confidence is 1 for (HARD, V=True) and at most 1/2 in each of the
   other five cells. Hence `Sev(f) ≥ 0.7` **is identically** `class = HARD ∧
   verified = True ∧ confidence ≥ 0.7` (z3 returns unsat for the negation of
   that equivalence), and inside the one surviving cell `Sev = confidence`
   exactly. The two harness-owned factors act as a conjunctive pre-filter on
   eligibility; they place no constraint on the magnitude. A severity gate built
   this way is therefore **not** "the opposite of a vote" — it is the same vote
   taken over a smaller population. Making it tool-decided requires replacing
   `confidence` with a harness-computed quantity; §7.8 Approach B
   (`S_v = 1/(1 + exp(−Λ_total))`) is that quantity and is already specified. **That substitution
   replaces `confidence` ALONE.** `Ver` is retained as a separate factor, so the
   KEY PROPERTY below survives it: a disproved finding scores
   `W · S_v · Ver(False) = 0` exactly (z3: unsat for a result above 0; SymPy
   simplifies the product to 0). Do **not** read this sentence as licensing
   `Sev = W · S_v` with the `Ver` column removed — `S_v = 1/(1+exp(−Λ_total))`
   has no zero (SymPy returns no real solution; z3 unsat; Wolfram Language
   `Solve` returns `{}`; the Λ → −∞ limit is 0 and unattained), so that form
   cannot represent `Ver(False) = 0` at all and the key property would become
   unrepresentable rather than merely unstated. Note also that this is a
   **provenance** repair — it changes who computed the belief factor, from the
   model to the harness — and it does **not** discharge the magnitude
   deficiency this caution opens with. See caution 3.

2. **Do not import §1's default rule into W.** `cdsfl_core.txt` §1 sets
   `class(c) = HARD if c is ambiguous`, which is conservative where it is
   written — treating an unclear constraint as non-negotiable risks nothing.
   Here it inverts: `Sev(HARD) > Sev(SOFT)` strictly for every confidence > 0
   (z3: unsat for the negation), so `ambiguous → HARD` **inflates** severity and
   pushes findings toward the critical side of the gate. In the severity context
   the conservative default is SOFT, and the asymmetry must be stated wherever
   the class is collected.

3. **No cut above W(SOFT) is a bound on consequence magnitude, under any
   candidate formula — so caution 1's provenance repair does not discharge
   caution 1's own objection.** (Added 2026-11-06; producer
   `scripts/no_severity_bound_above_one_half_is_a_magnitude_test_2026-11-06.py`,
   which parses the factor tables above at run time rather than restating
   them.) The general statement, quantified over the cut as a free real rather
   than sampled at chosen values: for any severity of the **shape**
   `Sev = W · B` with `W ∈ {W(SOFT), W(HARD)}` and `B ∈ [0,1]`, where `B` is
   any composition of belief factors whatsoever,

   > `Sev ≥ c`  ⇔  `W = W(HARD) ∧ B ≥ c`,  for every `c ∈ (W(SOFT), W(HARD)]`

   (z3 returns unsat for the negation over all three variables at once; SymPy
   gives `max_B W(SOFT)·B = 1/2`, which cannot reach any such `c`;
   independently corroborated with Wolfram Language, `Resolve[ForAll[...]]`
   returning `True` on each `W` branch and `Reduce` finding no counterexample).
   Because the statement is about the shape and not about a particular `B`, it
   covers every repair on the table: `W·confidence·V` (as written),
   `W·S_v·V` (caution 1), `W·σ(Λ_total)` alone, and `W·S_v` with `V`
   deleted. All four collapse identically.

   Consequence magnitude enters `Sev` through `W` alone, and `W` has **two**
   values. A cut above `W(SOFT)` therefore tests the class (binary) and the
   belief (continuous) and constrains impact not at all. The honest name for
   such a cut is **a bound on belief conditional on `class = HARD`**, and
   moving it — 0.7 to 0.8, say — tightens the belief requirement while leaving
   impact untouched. A cut that genuinely bounds magnitude needs a consequence
   scale with more than two levels.

   **THE CITATION THAT STOOD HERE WAS DEAD AND IS REPLACED, 2026-11-11.** It read
   that "`cdsfl_core.txt` §10 already enumerates five material-defect categories,
   which is the existing vocabulary for one". That file is **39 lines long, has no
   §10, and enumerates no such categories** -- it is the 5-step P-pass loop. Nothing
   in `bench/` or `docs/` enumerates them either. So the caution pointed at a
   vocabulary that does not exist, and a reader following the pointer would have
   found the 5 steps of a falsification loop and mistaken them for a consequence
   scale.

   **WHAT ACTUALLY SUPPLIES SUCH A SCALE IS THE DOMAIN, AND THAT IS NOW MEASURED
   RATHER THAN PROMISED.** The free panel round `severity_is_ordinal_2026-11-11`
   carried the cut into the 4 validated scales named in its own section 4 by the
   linear map `x -> lo + 0.7 * (hi - lo)` and executed it: **CVSS lands on 7.0,
   exactly the High boundary, and is therefore expressible as the rank "High or
   above"; FMEA lands on 7.3, CTCAE on 3.8 and INES on 4.9, all BETWEEN levels.**
   So 1 of the 4 can receive the frozen cut as a rank and 3 cannot, and each
   domain's critical level must be a per-scale frozen LEVEL rather than a number
   carried across from here.

   Specifying such a scale is not done here and remains the open question of entry
   B143, the appendix severity formula whose 2 inputs are read from nowhere.

   **Measured consequence of this, on the archive** (producer
   `scripts/the_computed_severity_is_three_valued_on_the_archive_2026-11-06.py`,
   run 2026-11-06, exit 0, over 3,170 archived entries carrying a severity). **The figures here are the DECLARED-FRAME ones and differ from the delivering seat's own reply, which used a bare recursive glob and counted every harvest copy: 3,474 against 3,170.** 4 populations exist on this archive -- **3,170 authoritative**, by the whole-file digest dedup that `scripts/severity_was_never_computed_from_the_model_2026-10-12.py` has used since 2026-10-12; 3,474 with no dedup at all, which is what the brief told the seats; 3,311 at 1 directory level, where the `exp36_evidence_latest` and `experiment_18` symlinks are followed and 1 run is counted twice; and 3,101 under a name-based exclusion that is WITHDRAWN as over-aggressive, since it drops run state that is not a byte-identical copy. The frame defect is not a finding of this round: it is recorded in that 2026-10-12 producer's own docstring and it RECURRED here in 3 places. The THREE-VALUED result holds in all 4; only the counts move. Frames measured side by side by `scripts/the_severity_census_has_three_frames_2026-11-06.py`.
   `constraint_class` and `confidence` are present on **0** entries each
   (Wilson 95% [0.000000, 0.001210]), and `compute_sev_f` defaults both to
   their stricter readings, so the **computed** severity reduces to
   `Ver(verification)` alone and is **three-valued** on the whole archive:
   `0.0` on 32 entries, `0.5` on 1,980, `1.0` on 1,158. Every cut in
   `(0.5, 1.0]` therefore induces the *same* partition, and moving
   `CRITICAL_SEVERITY_THRESHOLD` from 0.7 to 0.8, 0.9 or 0.95 reclassifies
   **0** entries. On the model-asserted `severity` float the release door reads
   today the same moves reclassify 522, 1,060 and 1,270 entries respectively,
   but whether any of that movement is impact-related is **unmeasurable on
   this archive**.

   **CORRECTED 2026-11-11, and the distinction matters.** This passage read
   that the movement is unmeasurable *because the class is recorded nowhere*.
   The archive figure above is unchanged and still exact -- 0 of 3,170 archived
   entries carry `constraint_class`, because every one of them predates any
   writer. But **a writer now exists**: `constraint_class` is carried on the
   `Finding` dataclass, accepted as a canonical envelope field, and written into
   the registry entry by `FindingRegistry.register`, on the founder's B84
   acceptance of 2026-11-11 and B87's ruling that the field is separable because
   `cdsfl_operational.md` section 11 already instructs every seat to classify
   every constraint as HARD or SOFT. So the honest statement is that the class
   is **not yet POPULATED**, not that it is unrecordable -- the reader
   `stamp_sev_f` had been reading the key with 0 writers since the severity
   work, and that half is now closed. `confidence` remains genuinely sourceless
   and is NOT built. The measurement becomes possible once a run lands entries
   carrying the class; until then every figure above stands as written.
   Collecting the two missing inputs is
   therefore prior to choosing a bound, and is the open question of entry B87.

### 7.7.1 The symbolic form: severity as a per-domain ordering, not a constant

**ADDED 2026-11-12 on the founder's ruling** — *"On the Greek lettering fix, if
it holds then you should implement it. But the models on the harness (and anyone
reading our maths model, and the mathematical appendix) wil have to be instructed
how to use it."* It holds. The seat-facing half of the instruction lives in
`bench/directives/universal/cdsfl_core_formal.md`, which the composer carries to
every seat by construction; this section is the reader-facing half.

**THE PRIMITIVES ARE SUPPLIED BY THE DOMAIN, NOT BY THE MODEL.** For each domain
d ∈ 𝔇:

| symbol | what it is |
|---|---|
| `≽_d` | d's consequence ORDERING over findings — a total preorder |
| `θ_d` | d's CRITICAL LEVEL: a **distinguished element of that ordering** |
| `σ_d` | the NAME of the scale (CVSS v4.0, CTCAE v6.0, AIAG-VDA FMEA, GHS Rev. 11, …) |

`σ_d` is part of the primitive and not decoration. A consequence value without
its scale name cannot be compared with anything: measured with a units library, a
clinical grade and a software score are both **dimensionless**, so
`CTCAE 3 + CVSS 7.0` evaluates to `10.0` and dimensional analysis has nothing to
refuse. The refusal has to be on `σ`. So **a consequence is reported as a
(value, scale-name) pair**, never as a bare number.

**WHAT THE MODEL ASSERTS, AND WHAT IT DOES NOT.** It asserts that for every
domain the triple `(≽_d, θ_d, σ_d)` EXISTS. It asserts nothing about any
particular numbering of `≽_d`. This is the founder's own framing — the maths
model sits at a higher level of abstraction than the individual measures — and it
is why the model does not become wrong when a domain revises its scale.

**THE GATE.** `critical_d(f) ⇔ c_d(f) ≽_d θ_d`, where `c_d(f)` is f's consequence
in d. Both sides live in the same domain, so the comparison is between a value
and a LEVEL OF ITS OWN SCALE rather than between a value and a constant imported
from elsewhere.

**INVARIANCE, PROVEN rather than asserted (2026-11-12, 2 independent tools).**
For every strictly increasing re-parameterisation φ of the scale, φ preserves
`≽_d`, so `critical_d` is unchanged: a constraint solver returns **unsat** for a
counterexample. The superseded form `V(f) ≥ θ_crit` returns **sat** — it is
breakable by a re-labelling that preserves every pairwise order. That difference
is the entire reason for this section.

**ADMISSIBLE STATISTICS.** A statistic S is admissible on an ordinal scale iff it
commutes with re-parameterisation, `S(φ ∘ c) = φ(S(c))` for every strictly
increasing φ. Verified on a constraint solver and a symbolic algebra system:

| statistic | admissible | evidence |
|---|---|---|
| max, min, any SELECTED order statistic | **yes** | solver: unsat — the maximum cannot fail to map to the maximum |
| median at odd *n* (a selected value) | **yes** | same |
| median at even *n*, INTERPOLATED | **no** | it *is* the mean of the 2 middle values |
| sum | **no** | φ(a)+φ(b) = a²+b² against φ(a+b) = a²+2ab+b², unequal for all a,b>0 |
| mean | **no** | the same identity |
| count above a TRANSPORTED level | **yes** | solver: unsat |
| count above a FIXED value | **no** | solver: sat |

So the convergence term `ΔV(K) = Σ_{genuine_new(K)} V(f)` is **inadmissible** and
becomes `Δ_d(K) = max_{f ∈ genuine_new(K)} c_d(f)`, an order statistic. The
second conjunct of the convergence condition was already rank-safe and is
unchanged. Note that the first conjunct is now a COMPARISON OF LEVELS,
`Δ_d(K) ≺_d θ_d`, and not a magnitude being called "small" — "small" has no
meaning on an ordinal scale.

**WHERE A DOMAIN DECLARES NO SCALE.** `σ_d = none` ⇒ `(≽_d, θ_d)` is inherited
from the APPLICATION domain, with the reason stated. 6 of the 10 declared domains
are in this case. This is not an evasion: the same reversed inequality is
epistemic in a convergence proof and lethal in a fan-blade tolerance, so the
consequence is a property of the application and not of the error's form. Carried
out since 2026-12-29: a run names its application (`severity_application`),
`scale_domain` in `bench/ordinal_gate.py` finds the scale, and a run for which
neither the subject nor the application has 1 does not start.

**COMPOSITION ACROSS DOMAINS**, per the founder's rule of 2026-11-12: where a
formally defined conversion `ψ : σ_{d₁} → σ_{d₂}` exists, compose through ψ and
cite it; **otherwise report both consequences, each in its own scale**. Sharing
the word "severity" is not a conversion.

**WHAT §7.7's PRODUCT BECOMES.** `Sev(f) = W(class) · confidence · Ver(verification)`
is a **credence** formula wearing a consequence name — a finding both seats of the
2026-11-11 blind round reached independently. Its key property, that a disproved
finding scores 0, is right for credence and wrong for consequence, because a
disproved finding has NO consequence rather than a consequence of zero. So
severity is an ORDERED PAIR:

> **severity_d(f) = ( c_d(f) , credence(f) )**

with `credence(f)` being today's §7.7 product under its own name. A product of a
consequence and a belief is neither. **§7.7 is NOT removed**: it remains the
definition of the credence factor, and the pair makes explicit which half it is.

**AND `W` KEEPS 2 WEIGHTS. A 3RD WAS PUT TO A FREE PANEL AND IS REJECTED — his
ruling, 2026-12-12.** The proposal was to give `W(class)` a 3rd consequence weight
strictly inside `(1/2, 1)`, on the ground that this is the only change making any
fixed cut a MAGNITUDE test rather than a belief test. It is rejected on 2
independent and separately fatal grounds, each re-derived on 2 tools:

1. **EPISTEMIC.** The cut remains a class-rescaled test on model-asserted
   `confidence`, so belief still decides. Arity does not change what the quantity
   measures.
2. **MEASUREMENT-THEORETIC.** `W · B ≥ c` — the product tested against a fixed
   real cut — stays breakable by an order-preserving relabelling with 3 weights
   exactly as with 2. z3 returns **sat** at both arities; at 3 weights a witness is
   `bA = 1/4, bB = 1/2, c = 1/2, k = 3/2, w = (11/16, 23/32, 3/4)`. SymPy in exact
   rationals gives an explicit 3-weight witness where `count(W · B ≥ c)` falls from
   **1 to 0** under `φ(x) = x/2`, a strictly increasing map that preserves every
   pairwise order. So a 3rd weight repairs the ARITY of `W` and leaves the
   inadmissibility untouched.

**THE REASON ORIGINALLY GIVEN FOR REJECTING IT WAS FALSE, AND IS CORRECTED HERE
RATHER THAN QUIETLY DROPPED.** The 2026-11-14 panel brief argued that R2 and the
ordered pair are mutually exclusive, because once consequence magnitude is carried
by the domain's ordinal scale a 3rd weight repairs a quantity with no job. Both
blind seats inherited that reason. It is wrong: **an ordered pair is compared
LEXICOGRAPHICALLY**, and the second coordinate is this section's product, which
contains `W`. So when `c_d` TIES the decision falls through to `credence`, and
`credence` ranks by `W`. With `c_d` tied and belief terms `9/10` and `8/10`, SymPy
in exact rationals gives credence `9/10` against `4/5` under 2 weights, so A
outranks B, and `18/25` against `4/5` under 3 weights, so B outranks A — **the
ordering FLIPS**. z3 returns **sat** for the existence of such a flip with the 3rd
weight strictly inside `(1/2, 1)`, witness `bA = 1/2, bB = 3/8, w₃ = 5/8`, and
**unsat** for its negation. A 3rd weight therefore DOES change orderings; the
rejection stands on the 2 grounds above and not on this one.

**WHAT THE RULING COSTS, stated so it does not read as a free decision.** No cut
above `1/2` ever tests consequence magnitude, and magnitude must come from the
domain's own ordinal scale — which is this document's already-established position
that severity is ordinal and a frozen numeric cut is inadmissible on it. Moving the
cut to `0.8`, `0.9` or `0.95` still reclassifies **0** archived entries. Producer
for the ordering flip: `scripts/the_credence_coordinate_still_carries_consequence_2026-11-14.py`.
Entry B143 THE APPENDIX'S SEVERITY FORMULA CANNOT BE COMPUTED.

### 7.8 Multi-Verifier Severity (Bayesian Evidence Fusion)

SymPy, dimensional analysis, and numerical spot-checking each catch different error types with different reliability. Two combination approaches:

**Approach A (Multiplicative veto):**

> S_v = C_sympy · (w_d · C_dim + w_n · C_num) / (w_d + w_n)

SymPy falsification gives absolute zero. Simple, fixed weights.

**Approach B (Bayesian log-odds, preferred):**

> **Λ_total = Λ_prior + Σ_{i ∈ D_det} [o_i · log(TPR_i / FPR_i) + (1 − o_i) · log(FNR_i / TNR_i)]**
>
> **S_v = 1 / (1 + exp(−Λ_total))**

Where Λ_prior = 0 (uniform prior: P(claim true) = 0.5 before any verification). o_i ∈ {0, 1} is the binary output of verifier i (1 = verified, 0 = falsified), evaluated over the determinate set D_det (verifiers that returned a definite result). When verifier i returns indeterminate (neither verified nor falsified), it is excluded from D_det and does not contribute to Λ_total. When all verifiers are indeterminate, D_det = ∅, Λ_total = Λ_prior = 0 and S_v = 0.5 (neutral prior). The formula encodes conditional weight selection: when o_i = 1, the positive log-likelihood ratio log(TPR/FPR) is applied; when o_i = 0, the negative log-likelihood ratio log(FNR/TNR) is applied. This is a standard Naive Bayes log-odds update. The Λ_prior term makes the Bayesian structure explicit; the ≥ 0.5 selection threshold in §7.11 is calibrated to this specific prior. (Notation clarified during CC × Gemini 3.1 Pro Extended P-Pass; indeterminate handling formalised during 5-model meta-test, 27 March 2026. L→Λ rename and o_i notation applied during 8-round coherence audit, 31 March 2026.)

| Verifier | TPR | FPR | Positive weight log(TPR/FPR) | Negative weight log(FNR/TNR) |
|---|---|---|---|---|
| SymPy | 0.99 | 0.001 | 6.90 | −4.60 |
| Dimensional | 0.80 | 0.10 | 2.08 | −1.50 |
| Numerical | 0.70 | 0.15 | 1.54 | −1.04 |

**Veto property:** SymPy negative weight magnitude (4.60) exceeds sum of other positive weights (3.62). SymPy falsification overwhelms other verifications — a mathematically grounded veto. (Table corrected during 5-model meta-test, 27 March 2026 — original Dimensional and Numerical negative weights were computed as ln(FNR/TPR) instead of the correct ln(FNR/TNR). Veto property is strengthened by the correction since correct negative weights are more negative.)

**Verified:** SymPy falsified + others verified → S_v = 0.272 (below 0.5 threshold). All verified → S_v = 0.9999. All indeterminate → S_v = 0.5 (neutral).

**`S_v` is a credence, not a severity** (clarified 2026-11-06). Despite this
section's heading, the quantity derived here is the posterior probability that
the **claim is true**: `Λ_prior = 0` is set above from "uniform prior:
P(claim true) = 0.5", and the 0.5 comparison in the Verified line is §7.11's
*selection* threshold. `S_v` carries no consequence term, so it is not `Sev(f)`
and the two are not competing specifications of one quantity. Its role is to be
the belief factor that §7.7 caution 1 substitutes for the model's self-reported
`confidence`. Reading `S_v = 0.273` as "the severity of a disproved finding" and
contrasting it with §7.7's `0` compares a credence with a severity: under
§7.7's formula with that substitution the disproved finding scores
`1 · 0.27289178365887046 · 0 = 0`, and the KEY PROPERTY holds.

### 7.9 Capability Fingerprint

The four-dimensional fingerprint per model per condition per task:

> **(D_decay, v̄, A, C)**

| Component | Meaning | Source |
|---|---|---|
| D_decay | Decay rate (inverse half-life) | Best-fitting decay model (§7.1) |
| v̄ | Mean verification score | All findings from this model |
| A | Total novel verified findings | Post-dedup, post-verification count |
| C | Coverage = A / estimated total real findings | Estimated real finding count from convergence analysis |

No single number tells the whole story. A model might find many things quickly (high D_decay, high A) but most are wrong (low v̄). Another finds few things (low A) but every one is correct (high v̄). The fingerprint distinguishes these cases.

### 7.10 Implementation Status

| Component | Mathematical status | Implementation status |
|---|---|---|
| Ising branching (§0.1) | Verified, reduction proven | Ready for implementation |
| Seeded sensitivity (§1) | Verified, domain [0,1] | Ready for implementation |
| Substrate ceiling (§1) | Verified, asymptote proven | Ready for implementation |
| NMI diversity (§2) | Verified, domain [0,1] | Ready for implementation |
| Separability axiom (§2) | Defined | Ready for implementation |
| τ_defer (§2) | Verified, reduction proven | Ready for implementation |
| ρ domain constraint (§6) | Verified | Ready for implementation |
| HIL framing penalty (§6) | Verified, limits confirmed | Ready for implementation |
| Duane NHPP + re-injection (§7.1) | Verified, AICc-tested, divergence condition proven | Implemented in decay_analysis.py (base); fix re-injection pending; context-loss re-injection pending |
| Context-loss re-injection (§7.1) | Defined, Exp 36 calibrated (F=13.49, p=0.0017) | Pending implementation |
| ρ discovery efficiency (§7.1a) | Defined, ΔAIC=6.5, θ_ρ=0.25 calibrated | Pending implementation (Task 3 runner fix) |
| H(x) (§7.2) | Verified, 33.4× discrimination | Ready for implementation |
| Y(t) (§7.3) | Verified | Ready for implementation |
| V̂ estimator (§7.4) | Verified, convergence proven | Ready for implementation |
| Runner convergence gate (§7.4) | 5-condition gate operational; 2/5 non-contributing in Exp 36 | Implemented; C₆ (churn) pending; ascending abstraction guard pending |
| O_A + S_sync^emp (§7.5) | Verified, edge cases handled, 3-regime discrimination | Ready for implementation |
| Δ (§7.6) | Verified | Ready for implementation |
| Sev(f) (§7.7) | Verified | **NOT implemented.** The product is computed nowhere in the gating path; `bench/reference_runner_v3.py` reads a model-asserted float. `confidence` and the HARD/SOFT class are not collected (0 of **3,170** distinct archived entries carry either), and the §7.7 KEY PROPERTY is violated on **27 of 32** disproved findings — **84.3750%**, Wilson [68.2459%, 93.1356%], Clopper-Pearson [67.2121%, 94.7249%]. **★ CORRECTED 2026-11-04, AND THE PREVIOUS FIGURE WAS INFLATED BY THIS PROJECT'S OWN EVIDENCE-PRESERVATION STEP.** This row read *37 of 42, 88.0952%, Wilson [74.9996%, 94.8062%]* and that denominator triple-counted 5 findings. `scripts/severity_was_never_computed_from_the_model_2026-10-12.py` globbed `bench/logs/**/runner_state.json`, which matches **77** files of which **10** sit under `sandbox_harvest/` — the directory a PANEL RUN writes to preserve what its seats produced. Content-hash deduplication leaves **67** distinct registries, and the 5 REFUTED findings of `commissioning_arm1_panel_20260929T214647Z` had each entered the tally 3 times: `42 = 32 + 2*5` and `37 = 27 + 2*5`, both exact to the integer. **Found by the `fable` seat of the 2026-11-04 severity panel and reproduced independently before adoption**; the producer now deduplicates by content hash and PRINTS the skip, because a rate whose denominator is not stated cannot be checked by its reader. The direction of the finding is unchanged: the key property is still violated on most disproved findings. The earlier 35 of 40 / 87.5000% recorded here carries the same defect and is superseded rather than merely stale. Applied advisory-only by `FindingRegistry.severity_spec_shadow`, which GATES NOTHING. Producers: `scripts/severity_was_never_computed_from_the_model_2026-10-12.py`, `scripts/the_severity_cut_collapses_the_formula_2026-10-13.py`. (Row corrected 2026-10-13; it read "Implemented in pipeline" and that was false.) |
| **severity_d(f) = (c_d(f), credence(f)) (§7.7.1)** | **THE CURRENT DEFINITION, and it had no row here until 2026-12-13** (entry B143 THE APPENDIX'S SEVERITY FORMULA CANNOT BE COMPUTED, part P4). The ordinal gate `critical_d(f) ⇔ c_d(f) ≽_d θ_d` is admissible where a frozen numeric cut is not: z3 returns **unsat** for an order-preserving re-scaling against a cut named by a distinguished element and **sat** against a fixed value. | **DIRECTIVE HALF IMPLEMENTED, RUNNER HALF NOT, AND 1 DEFECT IN THE DEFINITION ITSELF IS OPEN.** Every composed seat prompt carries `critical_d` and names a domain CRITICAL LEVEL; `bench/reference_runner_v3.py` carries `critical_d` **0** times and still decides on a float, with the per-domain cut RESOLVED unconditionally and ENFORCED only behind `cfg.domain_cut_enforced`, default OFF. **★ FINDING J-A, from the joint free round of 2026-11-14 and recorded here for the first time on 2026-12-13:** `W(class)` is keyed on the core directives' §1 **consequence** partition and sits INSIDE the coordinate named `credence`, so when the first coordinate TIES, the lexicographic comparison falls through to `credence` and the pair **double-counts consequence** — the exact defect §7.7.1 names in its own text ("a product of a consequence and a belief is neither") surviving inside its own repair. Measured by the seat: identical evidence gave different credence in **6 of 6** class cells, z3 **sat** for today's `W · conf · Ver` under an evidential-invariance test and **unsat** for a repaired `conf · Ver`. So `W` is not jobless, it is MISPLACED, and the remedy is to move it to the consequence coordinate rather than to add a third weight — which is why the 3rd-weight proposal was rejected on 2026-12-12. **NOT YET ACTED ON; it is a change to the model and carries its own round.** And the second coordinate's own input is still sourceless: `confidence` is present on **0** archived entries, Wilson [0.000000, 0.001210]. |
| Multi-verifier (§7.8) | Verified, Λ notation, both approaches | Ready for implementation |
| Fingerprint (§7.9) | Verified | Partially implemented |
| Manager selection (§7.11) | Defined, uses §7.7/§7.8 | Ready for implementation |
| FFF convergence (§7.12) | Verified, 7 properties proven | Process model; implemented via round instructions |

### 7.11 Manager Selection Function

In a multi-agent review, a formal predicate is required to decide which findings are actioned. The selection function filters the union of all proposed findings:

> **selected(f) ≡ (Sev(f) > τ_sev) ∧ (S_v(f) ≥ 0.5) ∧ (class(f) = HARD ∨ Sev(f) > τ_soft)**

Where:
- Sev(f) is per-finding severity (§7.7)
- S_v(f) is multi-verifier Bayesian severity (§7.8)
- τ_sev is the minimum severity threshold (task-dependent; default 0.0 for safety-critical, 0.3 for routine)
- τ_soft is the elevated severity threshold for SOFT constraints (default τ_sev)

This function prioritises verified, severe findings concerning HARD constraints, while allowing exceptionally severe SOFT findings to pass. The ≥ 0.5 threshold (not strict >) ensures that unverifiable findings (which default to S_v = 0.5 when all verifiers are indeterminate) are not systematically excluded — they are evaluated on severity and constraint class alone.

When 2/3 or more models agree on a finding but S_v < 0.5 (computational evidence is net negative), the finding is rejected. Model agreement does not override computational falsification. This is by design: the framework trusts mathematics over consensus.

(Added during 3-model confer, 27 March 2026.)

### 7.12 Find-Fix-Follow (FFF) Convergence Model

Standard CDSFL confer rounds require models to report findings but not to resolve them within their own turn. Find-Fix-Follow (FFF) extends this by requiring each model to (1) find a defect, (2) produce an exact fix, and (3) analyse the consequences of that fix — all in a single turn. This produces scope expansion: consequence analysis surfaces cross-section integration issues that finding-only rounds miss.

**State transition:** Each FFF cycle transforms the model state:

> **M_{n+1} = apply(M_n, r_j)**

Where r_j is the resolution of defect d_j found in state M_n. The "follow" step produces consequent defects:

> **D_{n+1} = ν · D_n + ε_n**

Where ν ∈ [0, 1) is the re-injection rate (§7.1) and ε_n ≥ 0 represents novel defects surfaced by consequence analysis.

**Contraction condition:** The FFF operator is contractive when:

> **ε_n < D_n · (1 − ν)**

That is, the novel defects from consequence analysis must be fewer than the net defects resolved. When ν < 1 and this condition holds, |D_n| decreases monotonically.

**Fixed point:** The defect count converges to:

> **D* = ε* / (1 − ν)**

**CONFOUND, MARKED 2026-09-21 ON THE FOUNDER'S RULING.** This fixed point **forbids no outcome**, and the project should say so rather than discover it again. It carries 2 free parameters and 1 observable, so it is underdetermined: for any observed defect count `D*` there is a valid pair producing it, namely `ε* = D*·(1 − ν)` for any `ν ∈ [0,1)`. SymPy solves it directly and z3 returns **unsatisfiable** on the existence of a `D*` the model cannot produce. A model that can accommodate every observation is not thereby wrong, but it is not being tested by that observation either, and any fit of `(ν, ε*)` to an archived run is a description rather than a prediction.

**Why this is recorded here and not charged to anything else.** A 6-round paid panel in September 2026 spent most of 5 rounds charging exactly this falsifiability cost to a proposed external revision. It is not the revision's. It is this section's, and it has been since 31 March 2026. The revision made it visible; it did not introduce it.

**They are the same object, and that is checked rather than asserted.** Under the substitution `ν = 1 − s`, `ε = b·(1 − z)`, this section's recursion becomes the revision's action step with a SymPy residual of **exactly 0**. The substitution is admissible under this section's own wording, which defines `ε_n` as *"novel defects surfaced by consequence analysis"* — a per-round quantity, not a constant — so allowing it to depend on the state is the natural reading rather than a contrivance.

**A correction made in the course of writing this entry, recorded because the method is the point.** A first draft of this paragraph claimed the 2 were NOT the same object, citing a residual of `−ε·z`. That residual is real but it belongs to a DIFFERENT substitution (`s = 1 − ν`, `b = ε` held constant), which was the assistant's own choice and not the one the panel used. Holding `ε` constant is an extra assumption this section does not make. The draft was caught by re-running both substitutions against each other before it stood. The earlier "term for term" record was correct.

**What remains a genuine difference, and it is one of domain rather than of form.** `D_n` is a defect COUNT on `[0, ∞)` while the revision's `z` is a probability on `[0, 1]`. The algebra is identical; the objects being counted are not, and a reader should not carry a bound proved on one across to the other without saying why it transfers.

**What would retire this confound.** An independent measurement of `ν` — the re-injection rate — taken from something other than the run being fitted. With `ν` measured rather than chosen, `ε*` is determined by the observation and the fixed point becomes a prediction. `ν` has never been estimated independently in this project. [MEASURED, by symbolic solution and satisfiability over the parameter domain]

Where ε* is the steady-state novel defect rate. When ε* = 0 (no novel follow defects), D* = 0 — clean convergence. When ε* > 0, D* > 0 — a residual defect floor bounded by the substrate ceiling (§1).

**Convergence rate:** The half-life of the defect count is:

> **n_{1/2} = −ln(2) / ln(ν)**

At ν = 0.5, half-life is 1 round. At ν = 0.8, half-life is 3.1 rounds. This is directly measurable from experimental data.

**Scope expansion ratio:** FFF surfaces more issues per cycle than findings-only confer:

> **D_total = D_found · (1 + σ)**

Where σ = |D_follow| / |D_found| is the scope expansion ratio. When σ = 0, FFF reduces to standard confer. When σ > 0, FFF discovers (1 + σ)× more issues per cycle.

**Relationship to Duane γ (§7.1):** For large n, the Duane intensity ratio λ(n+1)/λ(n) ≈ 1 − γ/n. The FFF contraction rate ν maps to this: γ > 0 ↔ ν < 1 (contractive), γ = 0 ↔ ν = 1 (churn), γ < 0 ↔ ν > 1 (divergent). The FFF convergence model is the discrete-round analogue of the continuous Duane NHPP.

**Termination:**
- **Natural termination:** D* < τ_D (defect count below threshold), equivalent to ε* < τ_D · (1 − ν)
- **Substrate ceiling (§1):** D* ≥ τ_D → Hard Exit (the ensemble lacks capability to resolve remaining defects)
- **Successive stall:** ΔR_n = 0 for consecutive passes → no further progress possible

**Efficiency comparison:** FFF is strictly more efficient than findings-only confer when σ > 0 and ν < 1. Each FFF round costs one model call (same as confer) but resolves issues and surfaces consequences in the same turn. Rounds-to-convergence ratio: n_FFF / n_confer ≈ 1 / (1 + σ).

**Empirical evidence:** Round 7 (31 March 2026). A single Gemini FFF round on the full 826-line appendix produced 6 integration issues — approximately 2 direct finds and 4 follow-consequences (σ ≈ 2.0). These were cross-section issues between Round 6 resolutions and existing appendix text that would have required multiple findings-only rounds to surface.

**Reduction property:** When σ = 0 (no follow step), the FFF model reduces to the standard confer model with findings-only rounds. When ν = 0 (no re-injection), convergence is immediate upon resolution. The standard models are special cases.

(FFF pattern identified from founder's informal Gemini interaction, 31 March 2026. Formalised and SymPy-verified 7/7 during 8-round coherence audit.)

---

## 8. Emergence, Metacognition, and Substrate Agnosticism

### The Gap

The models in §1–7 measure individual analytical performance. They do not address what happens when multiple analytical agents work together under structured falsification. This section formalises the empirical observation that composite systems exhibit cognitive properties that no individual component possesses.

### 8.1 Metacognitive Feedback Protocol

After each round r, each model receives its own performance measurements:

- **Decay classification:** convergent (γ > 0), flat (γ ≈ 0), divergent (γ < 0)
- **Verification rate:** v̄(r) = verified findings / total findings at round r
- **Adoption delta:** Δ(r) = independence measure from §7.6

The protocol specifies strategy adjustments:

| Signal | Indicates | Prescribed adjustment |
|---|---|---|
| γ ≈ 0 | Churn | Shift from surface scanning to structural analysis |
| v̄ < threshold | Low accuracy | Increase use of formally verifiable claims |
| Δ > threshold | Excessive deference | Reassert independent analysis before engaging with confer input |

This maps to the MIDCA architecture (Metacognitive Integrated Dual-Cycle Architecture, Cox 2005):
- **First cycle:** analysis (producing findings)
- **Second cycle:** monitoring analysis (computing decay, verification, adoption from own output)

Whether models actually respond to metacognitive feedback is an empirical question. The protocol is structured so that response (or lack of response) is detectable in the data: post-feedback decay curves either steepen (response) or remain flat (no response).

### 8.2 Composite System Emergence

For a set of n independent analytical agents {A₁, ..., Aₙ} operating under structured falsification:

> **Y_composite(t) = N_composite(t) · H̄_composite(t)**

**Emergence condition:**

> **Y_composite(t) > max{Y_i(t)} + z_conf · σ̂(Y)**

Where σ̂(Y) is the bootstrap standard error of the Y estimates and z_conf is a confidence multiplier (z_conf = 1.96 for 95% confidence). The strict inequality Y_composite > max(Y_i) is necessary but not sufficient — it must exceed the measurement uncertainty to distinguish genuine emergence from statistical noise. (Statistical threshold added during 5-model meta-test, 27 March 2026. k→z_conf rename during 8-round coherence audit, 31 March 2026.)

The Y_composite > max(Y_i) condition is necessary but not sufficient to distinguish emergence from simple aggregation. The union of individual outputs would give:

> Y_union(t) = |⋃ F_i(t)| · H̄_union(t)

**Strong emergence condition:** Y_composite(t) > Y_union(t) + z_conf · σ̂(Y). This establishes that interaction produced cognitive value beyond what the union of independent outputs would yield. The weaker condition (composite > max individual) is satisfiable by trivial aggregation and should not be used alone. Genuine emergence is the confer protocol forcing agents into analytical territory none explored alone. A finding from agent A provokes investigation by agent B, which surfaces a structural issue that agent C formalises. The resulting insight exists because of the interaction and is not present in any individual agent's blind output.

**Empirical evidence:** Three-architecture adversarial review (March 2026). Gemini found 16 issues that Claude Opus and Codex missed across 8 rounds of mutual review. These were structural findings visible only from a different analytical perspective. The composite system was measurably more capable than any pair.

**Distinguishing emergence from groupthink:** The Adoption Delta (§7.6) and Objective Alignment (§7.5) jointly discriminate:

| Δ | O_A | Interpretation |
|---|---|---|
| Low | High | Genuine independence — convergence on verified facts |
| High | High | Selective adoption — incorporating what survives scrutiny |
| High | Low | Sycophantic convergence — agreeing to agree |
| Low | Low | Divergent error — independent but both wrong |

Genuine emergence shows moderate Δ (selective incorporation) with high O_A (computational verification).

### 8.3 Second-Order Cognitive System (Formal Definition)

A system S is **second-order cognitive** if and only if:

1. S analyses problems (first-order: produces findings)
2. S monitors its own analytical performance (computes γ, v̄, Δ from its own output)
3. S adjusts its behaviour based on that monitoring (metacognitive feedback protocol, §8.1)
4. The adjustment produces measurable improvement (post-feedback γ increases or v̄ increases)

The CDSFL composite system meets criteria 1–3 by construction. Criterion 4 (measurable improvement from metacognitive adjustment) is a testable empirical claim. If confirmed, the system qualifies as second-order cognitive under this definition. (Qualification added during 5-model meta-test, 27 March 2026 — the original categorical assertion preceded the necessary empirical evidence.)

**Scope:** This is functional metacognition, not phenomenal self-awareness. The system monitors and adjusts its analysis. It does not experience doing so. The framework deliberately avoids claims about inner experience because such claims are not falsifiable with current tools.

### 8.4 Substrate Agnosticism

None of the formulas in §7 or §8 reference the terms *model*, *machine*, or *AI*. Every quantity is computable from structured analytical findings across multiple rounds, regardless of source:

- A human expert reviewing a proof produces findings with measurable decay (§7.1), abstraction (§7.2), and independence (§7.6).
- A team of human experts produces composite dynamics identical to what the framework measures in multi-model configurations.
- The capability fingerprint (§7.9) is computable from any structured analytical output.

**Testable prediction:** A team of human researchers working under the CDSFL protocol will exhibit measurable decay curves, ascending abstraction, and emergent findings beyond individual capability. If this holds, the framework is validated across substrates. If it does not, the framework describes a machine-specific phenomenon only, and the substrate-agnostic claim fails.

### 8.5 Falsifiable Claims

| Claim | Test | Failure criterion |
|---|---|---|
| Composite Y > individual max Y + z_conf·σ̂ | Bench test, all conditions | Y_composite ≤ max(Y_i) + 1.96·σ̂(Y) on majority of tasks |
| Metacognitive feedback improves performance | Pre/post feedback comparison | No measurable change in γ or v̄ after feedback |
| Substrate agnosticism | Human trials under CDSFL | Humans under protocol show no measurable decay curves |
| Emergence is genuine, not aggregation | Δ and O_A joint analysis | High Δ with low O_A across majority of tasks |

### 8.6 Relationship to Existing Models

| Extension | Relationship |
|---|---|
| G_n (§6) | G_n quantifies detection coverage of the composite system; §8 measures the cognitive quality of that coverage |
| R_n (§1) | Residual risk after emergence-enhanced review will be lower than R_n predicts from individual parameters alone |
| D(n) (Part XIII) | Distributed compute coverage is the detection-theoretic view; emergence is the cognitive-quality view of the same phenomenon |
| F_n (Part II) | F_n is a special case when n agents = 1 (no emergence possible) |

---

## 1.3 Embedding-Based Similarity

### Motivation

The original CDSFL similarity function uses unigram/bigram Jaccard distance. This works for findings with substantial lexical overlap (same words, same phrasing) but fails for semantically equivalent findings expressed differently. "Buffer overflow in network parser" and "Memory corruption in packet handler" describe the same class of vulnerability but share almost no words. Jaccard scores them as dissimilar; a human reads them as the same finding.

Convergence detection depends on correctly identifying when a finding is novel versus when it repeats what a previous round already found. If the similarity function cannot recognise semantic equivalence, kappa_set will undercount novelty (treating rephrased findings as new) and the system will fail to converge even when no genuinely new findings are being produced.

### Formal Definition

The similarity function s(f1, f2) computes a bounded similarity score between two findings using a convex combination of content similarity and flaw-class matching:

> **s(f1, f2) = (1 - β) · content_sim(f1, f2) + β · b_class(f1, f2)**

where:
- **content_sim** is the content similarity backend (embedding or lexical)
- **β = 0.2** is the class bonus weight
- **b_class = CLASS_BONUS if f1.flaw_class == f2.flaw_class, else 0**
- **CLASS_BONUS = 0.3**

**Embedding backend** (primary, when sentence-transformers available):
> content_sim = (cos(emb(f1), emb(f2)) + 1) / 2

where emb(f) is the sentence embedding from all-MiniLM-L6-v2, and the cosine similarity is mapped from [-1, 1] to [0, 1].

**Lexical backend** (fallback):
> content_sim = 0.6 · J_unigram(f1, f2) + 0.4 · J_bigram(f1, f2)

where J is the Jaccard index over tokenised, stopword-filtered descriptions.

### Boundedness

Both backends produce content_sim ∈ [0, 1]. The class bonus b_class ∈ {0, 0.3}. Since β = 0.2:

> s ∈ [(1-0.2)·0 + 0.2·0, (1-0.2)·1 + 0.2·0.3] = [0, 0.86]

The maximum possible similarity is 0.86 (perfect content match + class match). This is by design: no two findings should be scored as identical (1.0) since they may differ in severity, proposed fix, or context even when describing the same flaw.

(SymPy verified: bounded convex combination stays in [0, 1] for all valid inputs. Implementation: `bench/dm/_similarity.py`. April 2026.)

### Confound

**Embedding bias.** Sentence-transformer models are trained on general English corpora, not security finding descriptions. The embedding space may not distinguish security-relevant differences (e.g., "race condition in authentication" vs "race condition in logging" may score as highly similar despite very different severity implications). Mitigation: the flaw-class bonus provides a domain-aware signal independent of embedding quality, and tau_sim thresholds are calibrated empirically per experiment.

---

## 1.4 Continuous Suppression

### Motivation

When a finding is highly similar to many prior findings, it contributes less new information. The naive approach is binary: above a similarity threshold, a finding is "duplicate" and ignored; below, it counts fully. This creates a cliff effect at the threshold boundary and makes kappa_set sensitive to small perturbations in similarity scores.

Continuous suppression replaces the binary duplicate/novel decision with a smooth weight function that gradually reduces a finding's contribution as it becomes more similar to what has already been found.

This mechanism draws on two theoretical foundations: Jerne's idiotypic network theory (1974), where antibodies suppress each other through mutual recognition, and Holland's CAS framework (1992), where schema fitness is modulated by environmental frequency. In the immune system, abundant antibodies targeting the same antigen are suppressed so that rarer antibodies retain resources. The analogy is precise: abundant (repetitive) findings should be suppressed so that rarer (novel) findings retain weight in convergence assessment.

### Formal Definition

For a finding f with prior cumulative findings G, the suppression weight is:

> **w(f) = max(exp(-λ_s · Σ_{g ∈ TopK(f, G)} sim(f, g)), w_floor)**

where:
- **TopK(f, G)** is the set of k findings in G most similar to f
- **λ_s = 1.5** is the suppression decay rate
- **w_floor = 0.05** is the minimum weight (prevents total silencing)
- **k = 3** (default suppression_k)

The weight enters kappa_set via the numerator only:

> **kappa_set(r) = 1 - Σ(w_c · Sev_novel_c) / (Σ Sev_cumulative + ε)**

where w_c = max(w(m) for m in members_c) is the per-class weight (conservative: least suppressed member determines class weight). The denominator uses raw, unweighted severity.

### Permutation Invariance

The predecessor-product approach (w(f) = Π_{all priors} (1 - sim)) is order-dependent: processing findings in different orders produces different weights. This violates the expectation that the same set of findings should produce the same convergence assessment regardless of arrival order.

Top-k selection is permutation-invariant by construction: sorting similarities and taking the top k does not depend on the order in which findings were processed. This was the critical fix for Error 2 (12 April 2026).

### Corroboration Collapse Prevention

**CRITICAL CONSTRAINT:** w(f) must NEVER enter q_eff in the Bayesian update. The effective detection probability q = η · d · p in the R_k(i) recursive equation must use raw, unsuppressed values.

If suppression weights entered q_eff, they would reduce the effective detection probability for corroborated findings — the exact opposite of what corroboration should do. Findings confirmed by multiple sources should strengthen the Bayesian update, not weaken it. This was Error 1 (12 April 2026), which caused a 113x residual risk overestimate in testing.

Suppression weights apply to: kappa_set numerator (convergence metric), report ordering (triage priority), finding weight in summary statistics. They do NOT apply to: q_eff, R_k(i) recursive update, Bayesian posterior computation, or the kappa_set denominator.

(SymPy verified: w ∈ [w_floor, 1], kappa_set ∈ [0, 1] with weighted numerator. Permutation invariance verified by test. Holland CAS and Jerne idiotypic network theory inform the continuous suppression design. Implementation: `bench/dm/_convergence.py`. April 2026.)

### Confound

**Threshold sensitivity.** The suppression parameters (λ_s, w_floor, k) interact with tau_sim to determine effective novelty detection. If λ_s is too high, even mildly similar findings are fully suppressed, preventing genuine variants from being counted. If too low, repetitive findings inflate the novelty count. These parameters require empirical calibration per domain.

---

## 1.5 Persistent Memory and Blended Prior

### Motivation

Each CDSFL experiment starts with a uniform prior for flaw rates. But after running 30+ experiments, we have substantial empirical data about which flaw classes are common and which are rare. A buffer overflow in a well-tested parser module is much less likely than a boundary condition error in newly written configuration parsing. Ignoring this historical knowledge wastes the first rounds of each experiment rediscovering what prior experiments already established.

Persistent memory allows the system to start with calibrated priors based on historical confirmation rates, while maintaining the ability to detect when the historical pattern no longer applies (drift detection).

### Formal Definition

**Per-flaw-class memory** stores decayed confirmation rates:

> **π_mem(k) = (c_k + α_0) / (c_k + r_k + α_0 + β_0)**

where c_k and r_k are the exponentially decayed confirmed and rejected counts for flaw class k, and α_0 = β_0 = 0.5 are Jeffreys prior pseudocounts (Beta-Binomial smoothing).

**Exponential decay** ensures recent experiments weigh more:

> After each new experiment, existing counts are multiplied by exp(-λ_decay) before adding new observations.

**Blended prior:**

> **π(k) = (1 - ρ) · π_base(k) + ρ · π_mem(k)**

where ρ ∈ [0, 1] is the memory blending weight (default 0.2) and π_base is the domain-default prior.

### Drift Detection

Historical patterns may become stale if the codebase changes significantly. CUSUM (Cumulative Sum) drift detection monitors whether incoming flaw rates diverge from memory predictions:

> **S_pos(t) = max(0, S_pos(t-1) + (observed_rate - π_mem))**
> **S_neg(t) = min(0, S_neg(t-1) + (observed_rate - π_mem))**

Drift is flagged when |S_pos| or |S_neg| exceeds the drift threshold (default 2.0). When drift is detected, the blended prior should be treated with reduced confidence.

### Frequency-Scaled Confidence

Historical encounter data provides a second signal beyond the blended prior. Flaw classes that have been confirmed many times across prior experiments deserve higher detection confidence than flaw classes encountered only once. This follows Holland's CAS principle (1992): schemas encountered more frequently develop stronger internal representations — the system "knows what it is looking for."

The base detection confidence for flaw class k scales logarithmically with encounter count:

> **c_freq(k) = c_base(k) · (1 + α_freq · log(1 + N_k))**

where:
- **c_base(k)** is the domain-default detection confidence for class k
- **α_freq** ∈ (0, 1] is the frequency scaling coefficient (default 0.3)
- **N_k** is the decayed encounter count for class k from persistent memory

**Properties (SymPy + Wolfram verified):**
- N_k = 0 (never seen): c_freq = c_base. No boost without evidence.
- dc/dN > 0 (positive): more encounters increase confidence.
- d²c/dN² < 0 (concave): diminishing returns. The hundredth encounter adds less than the second.

The logarithmic scaling prevents runaway confidence: even after many encounters, c_freq grows slowly. An upper bound c_max (default 0.95) is applied to prevent any flaw class from reaching certainty.

c_freq informs the d parameter in q = η · d · p — it does not replace tool-grounded d_tool from FFAFP (§1.2). The precedence rule is strict:

- If direct tool verification exists: d = d_tool. c_freq is ignored.
- If tool verification is partial: d = min(d_partial, c_freq, c_max). Memory cannot inflate detection confidence beyond what tools support.
- If no tool verification exists: d = min(c_freq, c_max). Memory-derived fallback with upper bound.

**Double-counting guard.** Persistent memory already enters the model through the blended prior π(k) (§1.5). If c_freq also uses the same historical encounter count N_k, the same data influences both prior and detection confidence, potentially making the system overconfident about common flaw classes. To prevent this, c_freq should ideally be derived from detection success rates (confirmed findings / attempts) rather than raw encounter counts. The current formulation uses raw N_k as a conservative approximation pending sufficient per-flaw detection history.

### Advisory-Only Constraint

Memory is advisory: it informs the initial prior but cannot override pipeline verdicts. A finding confirmed by tool verification (SymPy, z3, test suite) is confirmed regardless of what memory says about its flaw class frequency. Memory can suggest "this flaw class is rare, so the prior should be low" — it cannot say "this finding is false because flaw class 3 is historically rare."

### File-Hash Invalidation

Memory is grounded to the source files it was built from. If the source code changes significantly (detected via SHA-256 hash of source files), the memory is invalidated and the system starts fresh. This prevents memory built on one codebase from being applied to a different one.

(SymPy verified: π_blended ∈ [0, 1], decay preserves positivity, Beta-Binomial is a proper distribution. Implementation: `bench/dm/_memory.py`. April 2026.)

### Confound

**Memory poisoning.** If a prior experiment produced incorrect results (e.g., due to a pipeline bug), those results are now encoded in memory and will bias future experiments. Mitigation: exponential decay naturally reduces the influence of old experiments, and drift detection catches cases where memory predictions diverge from observed reality. Additionally, the advisory-only constraint ensures memory cannot force incorrect verdicts.

**Single-operator validation.** All experiments to date have been conducted by one operator. Memory may encode operator-specific biases (e.g., systematically investigating certain flaw classes more thoroughly). This limitation will only be addressable when multiple independent operators run CDSFL experiments.

---

## 1.6 Literature Novelty Score (ν_k)

### Motivation

The η parameter in Stage 5 captures whether a finding is novel within the current session. It does not capture whether the finding is novel against the broader literature. A model can produce a finding that is genuinely new in the conversation (high η_int) but well-established in published work (ν_k ≈ 0). Without literature calibration, the pipeline cannot distinguish genuine discovery from rediscovery.

This is not a hypothetical failure mode. Hossenfelder (2026) documented specific cases where AI systems claimed novel mathematical results that were published decades earlier. The same risk applies to any finding the pipeline produces: a "novel" security vulnerability may already have a CVE, a "new" architectural pattern may be standard practice in a field the models were not trained on.

### Formal Definition

For each finding f_k, the literature novelty score is:

> **ν_k ∈ [0, 1]**

| Range | Interpretation |
|---|---|
| 0.0–0.2 | Known result — direct restatement of published work |
| 0.2–0.4 | Known synthesis — combines documented techniques in a documented way |
| 0.4–0.6 | Novel application — known technique applied to a new context |
| 0.6–0.8 | Novel synthesis — undocumented combination of known elements |
| 0.8–1.0 | Genuinely novel — no published precedent found |

ν_k is computed by the O1 (Ouroboros) cell (§8.7) via structured literature search across multiple sources (arXiv, Semantic Scholar, Unpaywall, CORE, OpenAlex — source list is user-configurable). Each source returns a per-source confidence c_s and a similarity assessment. ν_k is the aggregate novelty after accounting for source diversity (§1.7) and abstraction level (§1.1, Stage 6 derivation).

### Composition with η

ν_k enters the model through the Stage 6 η decomposition (§1.1):

> η_combined = η_int · (1 − c_ext · (1 − ν_k))

This is the only entry point. ν_k does not appear in q_eff, R_k(i), or any other equation independently. It modulates the novelty component of the effective detection probability, which then flows through the standard three-phase update.

### Abstraction as Context, Not Adjustment

Prior designs collapsed ν_k and c_ext into a single score via an abstraction-adjustment multiplier. This was rejected (14 April 2026, founder review) because it allowed high abstraction to inflate novelty scores without evidence — a finding using abstract vocabulary would receive credit that should come from actual search.

ν_k is reported raw. c_ext is reported raw. H/H_max is reported alongside as a third contextual dimension. The abstraction level explains why c_ext might be low (theory-level findings have fewer direct lexical matches in indexed literature) but does not modify either score. Abstraction is not evidence of novelty; it is evidence of search difficulty.

The per-finding novelty report is the triple (ν_k, c_ext, H/H_max). The human or pipeline interprets the triple. The system does not collapse it.

### Citation Requirement

Every ν_k assessment must include referenceable citations for any prior work found. Citations follow standard academic format (author, title, year, DOI/arXiv ID where available). This is not merely good practice — it is an FFAFP admissibility requirement (§1.2, S_min). A novelty claim without the literature evidence that supports it is inadmissible.

### Confound

**Search coverage gap.** ν_k is bounded by the quality of the literature search. If the relevant prior work is in a database the pipeline does not query (e.g., a paywalled journal not in Unpaywall, a conference proceeding not indexed by Semantic Scholar), ν_k will be inflated. Since abstraction is treated as context only (not adjustment), high-abstraction findings receive no automatic mitigation — the low c_ext is reported honestly. Source diversity (§1.7) reduces single-source dependence, but for low-abstraction, domain-specific claims, the metric is only as good as the sources it can access.

(SymPy + Wolfram verified: all boundary conditions for abstraction adjustment. Design: `experimental_notes/Novelty_Scoring_nu_k_Design_2026-04-14.md`. April 2026.)

---

## 1.7 Source Diversity and Corroboration Confidence (c_ext)

### Motivation

A single literature source provides weak evidence for or against novelty. If the pipeline queries only arXiv and finds no matches, that might mean the finding is novel — or it might mean the finding belongs to a field that does not use arXiv (biology, social sciences, engineering practice). Multiple independent sources compound the evidence, exactly as multiple independent reviewers compound detection probability in Stage 1.

### Formal Definition

Given S independent literature sources, each returning a per-source confidence c_s ∈ [0, 1]:

> **c_ext = 1 − Π_{s=1}^{S} (1 − c_s)**

This is the complement of the joint failure probability — the probability that at least one source provides meaningful coverage. It is isomorphic with the Stage 1 corroboration formula C(n) = 1 − (1 − p)^n.

### Isomorphism with C(n)

The structural parallel is deliberate. In Stage 1, multiple reviewers with independent miss probabilities compound to reduce the chance that all miss the same flaw. In §1.7, multiple literature sources with independent coverage gaps compound to reduce the chance that all miss the same prior work. The mathematics is identical because the mechanism is identical: independent binary events compounding under the complement product.

When all c_s = p (uniform source quality), c_ext = 1 − (1 − p)^S = C(S). The source diversity formula is a strict generalisation of C(n) to non-uniform source qualities.

### Boundary Conditions (SymPy + Wolfram verified)

| Condition | c_ext | Meaning |
|---|---|---|
| All c_s = 0 (no source has coverage) | 0 | No evidence — graceful degradation |
| Any c_s = 1 (one perfect source) | 1 | Full coverage from one source |
| S = 1 | c_1 | Single source — no compounding |
| S → ∞, all c_s > 0 | → 1 | Diminishing marginal gains per source |

### Monotonicity

Adding a source with c_s > 0 strictly increases c_ext. Removing a source strictly decreases it. This follows directly from the product structure: each (1 − c_s) < 1 factor makes the product smaller, making c_ext larger.

### Default Source Configuration

The default source set for O1 is: arXiv (preprints, broad STEM), Semantic Scholar (citation graph, abstract matching), Unpaywall (OA full text), CORE (institutional repositories), OpenAlex (bibliometric metadata). The source list is user-configurable via the O1 adapter interface.

OSF was evaluated and rejected as a default source: metadata is unreliable, generalist submissions were suspended in August 2025, and confidence estimates from OSF would dilute c_ext rather than strengthen it. Users may add it if their domain requires it.

### Operational Definition of c_s

Each per-source confidence c_s is the product of three components:

> **c_s = r_s · q_s · a_s**

where:
- **r_s** ∈ [0, 1]: estimated source recall over the target domain (what fraction of relevant literature does this source index?)
- **q_s** ∈ [0, 1]: query quality — how well did the search query match the finding's semantic content?
- **a_s** ∈ [0, 1]: access completeness — what fraction of matched results were actually retrievable (not paywalled, not rate-limited)?

This decomposition makes c_ext interpretable and auditable across operators and domains.

### Source Correlation Discount

The corroboration formula assumes source independence. In practice, literature sources share indexed content: Semantic Scholar ingests arXiv, OpenAlex includes Unpaywall metadata, CORE overlaps with institutional repositories. Correlated sources overestimate c_ext.

A conservative correction applies a global correlation discount:

> **c_ext_adj = γ_src · c_ext**

where γ_src ∈ (0, 1] is the source independence factor (default 0.7, reflecting the known overlap among the default five sources). This is a first-order approximation; per-pair correlation weights (analogous to the Ising model in §0.1) could be applied if empirical evidence shows the approximation is materially wrong.

### Confound

**Source correlation.** Even with the γ_src discount, the correlation structure among sources is not modelled precisely. The discount prevents the worst overestimates but does not capture asymmetric dependencies (e.g., OpenAlex depends on Unpaywall more than the reverse). This limitation is acceptable at current scale but would need revisiting if the source set grows substantially.

(SymPy + Wolfram verified: boundary conditions, monotonicity, reduction to C(n). April 2026.)

---

## 1.8 E-value Verification Gate

### Motivation

The S_k verification gate in the immune pipeline currently operates as a binary decision: a finding either passes or fails verification. This discards information. A finding verified by one tool with marginal evidence and a finding verified by five tools with overwhelming evidence both receive the same PASS verdict. The gate cannot distinguish "barely survived" from "solidly confirmed."

E-values (Vos et al., 2025; Grünwald et al., 2024) provide a continuously accumulating evidence measure that preserves this distinction. Unlike p-values, e-values compose multiplicatively across independent tests and allow optional stopping — you can add more evidence at any time without invalidating prior evidence. This makes them naturally suited to the iterative, multi-round structure of CDSFL.

### Formal Definition

An e-value is a non-negative random variable with expectation at most 1 under the null hypothesis. For the verification gate, the null hypothesis is "the finding is invalid" (H_0: finding is false or unverifiable).

Each verification test i produces an e-value e_i ≥ 0:
- e_i = 1: inconclusive (test provides no evidence either way)
- e_i > 1: evidence against H_0 (finding appears valid)
- e_i < 1: evidence for H_0 (finding appears invalid)

**Mapping from tool outputs.** For a binary verification tool with known false positive rate FPR_tool (the probability the tool reports "pass" when the finding is actually invalid):

> Pass → e_i = 1 / FPR_tool
> Fail → e_i = 0
> Inconclusive → e_i = 1

This mapping guarantees the fundamental e-value property E_{H_0}[e_i] ≤ 1: under H_0, P(pass) = FPR_tool, so E[e] = FPR_tool · (1/FPR_tool) + (1 − FPR_tool) · 0 = 1. A tool with 20% FPR produces e = 5 on pass; reaching the rejection threshold requires corroboration from multiple tools.

For tools with continuous outputs (severity scores, confidence levels), the mapping requires a calibrated e-process or test martingale construction specific to that tool's statistical properties. This calibration is pending for each tool family (theorem provers, SMT solvers, static analysers, test suites) and is required before the e-value gate can be considered operationally valid.

E-values compose multiplicatively across independent tests:

> **E_combined = Π_{i=1}^{T} e_i**

The rejection criterion at significance level α:

> **Reject H_0 (accept finding) iff E_combined ≥ 1/α**

### Proposed Integration with S_k Gate

The existing S_k gate runs T verification tests per finding. Currently, the gate uses a binary threshold: PASS if a majority of tests pass. The proposed e-value integration replaces the binary count with a continuous admissibility measure. This is contingent on validated e-value mappings being specified for each tool family — until then, the existing binary gate remains operational:

1. Each verification tool produces an e-value (mapped from its native output: test pass/fail, SymPy proof/disproof, static analysis severity).
2. E-values are multiplied across tools: E_combined = Π e_i.
3. The finding's verification strength is E_combined.
4. Rejection threshold: E_combined ≥ 1/α (default α = 0.05, so threshold = 20).

This preserves backward compatibility: a finding that passes all T binary tests produces E_combined ≫ 20 and passes. A finding that barely passes one test produces E_combined near 1 and does not.

### Properties (SymPy + Wolfram verified)

**Multiplicative composition.** Adding more evidence never decreases E_combined (assuming e_i ≥ 1 for supportive tests). One strong test (e = 100) can outweigh several weak tests.

**Optional stopping.** Unlike p-values, e-values remain valid under optional stopping. The pipeline can stop verification when E_combined exceeds the threshold, or continue adding tests if evidence is borderline. This aligns with CDSFL's iterative round structure.

**Inconclusive preservation.** A test that provides no evidence (e = 1) does not affect E_combined. This prevents inconclusive tests from diluting strong evidence.

**Anytime validity.** At any point during sequential testing, E_combined is a valid test statistic. There is no requirement to pre-specify the number of tests.

### Edge Cases

| Condition | E_combined | Behaviour |
|---|---|---|
| T = 0 (no tests run) | 1 (empty product) | Inconclusive — finding is not admitted |
| All tests inconclusive | 1^T = 1 | Inconclusive — threshold not reached |
| One strong pass (e = 50), rest inconclusive | 50 | Admitted (50 ≥ 20 at α = 0.05) |
| All tests fail (e = 0) | 0 | Rejected — zero evidence |

### Relationship to R_k(i)

E-values inform the verification gate but do not directly enter the R_k(i) recursive update. The gate determines which findings are admissible (FFAFP compliance, §1.2). Once admitted, the finding's impact on R_k(i) is governed by q = η · d · p as before. E_combined could inform d (detection confidence) in future work, but this coupling is deferred pending empirical calibration.

### Confound

**E-value mapping.** Converting native tool outputs to e-values requires a calibrated mapping function. A binary test result (pass/fail) maps via e = 1/FPR_tool for pass, e = 0 for fail (see formal definition above), but continuous outputs (severity scores, confidence levels) require domain-specific calibration. Miscalibrated mappings — including using 1/α instead of 1/FPR_tool — will produce misleading E_combined values.

**Test independence.** The multiplicative composition assumes test independence. If two verification tools share underlying logic (e.g., both call the same static analyser), their e-values are correlated and the product overestimates evidence. The §0.1 Ising model approach could address this, but is deferred.

(Stanford POPPER framework (Vos et al., arXiv:2502.09858, Feb 2025) provides the theoretical foundation and demonstrated e-value sequential testing for scientific hypothesis validation. CDSFL adapts this specifically for the S_k verification gate. SymPy + Wolfram verified: composition properties, boundary conditions. April 2026.)

---

## 7.13 Convergence Metrics: kappa_set, kappa_rate, kappa_adopt

### Motivation

Convergence detection answers: "Have we found everything there is to find, or are new findings still emerging?" This is critical for round progression — continuing to run rounds after convergence wastes resources, while stopping too early misses genuine flaws.

A single convergence metric is fragile. If it measures only novelty (are findings new?), it misses the case where findings are new but trivial. If it measures only rate (are findings slowing down?), it misses the case where a burst of high-severity findings arrives late. Three independent metrics, combined conservatively, provide robust convergence detection.

### Formal Definitions

**kappa_set — Set-theoretic stability (severity-weighted novelty):**

> **κ_set(r) = 1 - Σ(w_c · Sev_novel_c) / (Σ Sev_cum_c + ε)**

Measures how much of the current round's severity comes from genuinely novel findings (those not equivalent to any prior finding under the ≈ relation). Higher = more converged. When all new findings are duplicates of previous ones, κ_set = 1.

**kappa_rate — Rate-based stability (Duane connection):**

> **κ_rate(r) = 1 - λ_hat(r) / (λ_hat(1) + ε)**

where λ_hat(r) = |F^(r)| / Δt_r is the instantaneous finding rate. Measures whether the rate of new finding discovery is decreasing relative to the initial rate. Connected to the Duane reliability growth model: if findings follow a power law, κ_rate estimates the growth parameter. Clamped to [-1, 1].

**kappa_adopt — Adoption stabilisation:**

> **κ_adopt(r) = clamp(1 - Δ_r, 0, 1)**

where Δ_r is the adoption delta from the existing schema. Measures whether fixes are stabilising or still producing churn. Clamped to [0, 1].

**Combined metric:**

> **κ(r) = min(κ_set(r), max(0, κ_rate(r)), κ_adopt(r))**

Conservative combination: convergence requires ALL three metrics to indicate stability. The max(0, ·) on κ_rate prevents negative rate metrics (divergence) from being the bottleneck — divergence is handled by the veto mechanism instead.

**Convergence predicate:**

> **converged(r) iff κ(r) ≥ τ_κ AND r ≥ r_min AND NOT veto(r)**

where τ_κ = 0.95 (the convergence threshold, SEPARATE from γ the Duane parameter), r_min = 2 (minimum rounds), and veto(r) fires when any novel finding has aggregated severity ≥ η_veto = 0.9 (a single high-severity discovery blocks convergence regardless of the metrics).

### Relationship to Duane Model

The estimated gamma parameter:

> **γ_hat = 1 - (log(|F^(≤r)|) - log(|F^(≤1)|)) / log(r)**

is a DIAGNOSTIC, not the convergence threshold (founder decision §9.2). It estimates reliability growth rate but is not directly compared against τ_κ. This separation prevents the system from declaring convergence based on a statistical trend when individual metrics disagree.

(Implementation: `bench/dm/_convergence.py`. SymPy + z3 verified: κ ∈ [0, 1], veto is a strict gate, τ_κ separation preserves reduction properties.)

---

## 8.7 Ouroboros Cell (O1)

### Motivation

The immune pipeline has six cell types that verify individual findings. But no cell watches the pipeline itself. Systemic issues — correlated false positives across cells, declining verification quality over rounds, emergent biases from tool monoculture — are invisible to cells that only see their own inputs and outputs.

The ouroboros cell (O1) is a self-referential observer: it watches the pipeline's aggregate behaviour and flags patterns that no individual cell could detect.

### Operating Modes

**Macrophage mode** (active hunting): Scans pipeline output for anomalies.
- Verdict clustering: >80% of verdicts are the same type → possible systemic bias
- Severity concentration: variance in confidence scores < 0.01 → uniform over-confidence
- Timing spikes: any stage >3× median duration → possible bottleneck or hang

**Microglia mode** (self-referential): Monitors pipeline health assumptions.
- Tool monoculture: all verdicts from single tool → verification diversity compromised
- Persistent anomalies: same anomaly type in 3+ consecutive rounds → systemic issue not addressed
- Tool-claim mismatch: mathematical claims present but no SymPy/z3 verdicts → verification not grounded

### Shadow Mode Architecture

For Exp 39, O1 operates exclusively in shadow mode. It observes and logs but NEVER modifies pipeline state or verdicts. This is not a soft guideline — it is a structural guarantee enforced by the `pipeline_modified = False` invariant on every OuroborosSummary.

Promotion to active mode requires:
1. Precision threshold: O1's anomaly flags must be confirmed by HIL at >70% rate
2. Novelty yield: O1 must identify anomalies that no other cell flagged
3. Explicit HIL approval: the founder must review shadow-mode data and approve promotion

### Evidence Architecture (L1/L2/L3)

O1 observations are signed into the VerificationChain:
- **L1 (signing/provenance):** Each observation is recorded with timestamp, cell mode, and content hash. This proves the observation was made at a specific time. Cryptographic signing establishes provenance, not correctness.
- **L2 (correctness/falsification):** Whether the observation is correct (the anomaly is real) is determined by independent verification — tool output, cross-round comparison, or manual inspection. L1 signing does not imply L2 correctness.
- **L3 (HIL arbitration):** The human-in-the-loop reviews flagged anomalies and decides whether to act on them. L1 provenance and L2 evidence inform this decision; they do not replace it.

This three-level separation addresses the category error identified by Gemini 3.1 Pro (12 April 2026): signing proves when and by whom an observation was made (provenance), not that the observation is true (correctness).

### Audit Logging

O1 uses exception-based audit logging: only anomalies are surfaced to HIL, not routine observations. This prevents cognitive overload at scale (>50 findings/round), which was identified as a genuine risk by the Gemini confer (12 April 2026).

(Implementation: `bench/ouroboros_cell.py`. Shadow guarantee verified by test. April 2026.)

---

## 9. Confounds and Threats to Validity

This section documents known limitations, errors caught during development, and potential failure modes. The purpose is not to undermine confidence in the model but to make its boundaries explicit so that other researchers can evaluate, reproduce, and extend the work.

### 9.1 Critical Errors Caught During Development

Three critical errors were identified and corrected during the 12 April 2026 development session. All were caught by confer rounds (multi-model peer review) before they entered production.

**Error 1: Corroboration Collapse.** Suppression weights w(f) were initially fed into q_eff in the Bayesian update. This caused a 113x overestimate of residual risk for corroborated findings. The fix: w(f) applies to kappa_set numerator and report ordering ONLY, never to q_eff. Root cause: conflation of "finding weight in convergence metric" with "finding weight in Bayesian update" — these serve different purposes.

**Error 2: Order Dependence.** The predecessor-product suppression formula w(f) = Π(1 - sim_i) produced different weights depending on the order findings were processed. The fix: top-k exponential suppression, which is permutation-invariant by construction. Root cause: sequential processing assumption embedded in the formula design.

**Error 3: kappa Overflow.** Applying suppression weights to both numerator and denominator of kappa_set caused the metric to leave [0, 1]. The fix: numerator-only weighting, with the denominator always using raw unweighted severity. Root cause: insufficient SymPy verification of boundary conditions before implementation.

### 9.2 Embedding Bias

Sentence-transformer embeddings are trained on general English, not security finding descriptions. The model may:
- Score semantically different security findings as similar (high false-duplicate rate)
- Score genuinely similar findings as different when they use domain-specific terminology
- Produce systematically different similarity distributions for different domains

Mitigation: empirical calibration of tau_sim per experiment, flaw-class bonus as domain signal, Jaccard fallback when embedding quality is suspect.

### 9.3 Memory Poisoning

Persistent memory accumulates confirmation rates from prior experiments. If a prior experiment was conducted incorrectly (pipeline bug, misconfigured tools, contaminated prompts), those results are now encoded as "historical truth." Mitigation: exponential decay, drift detection, advisory-only constraint, file-hash invalidation.

### 9.4 Single-Operator Validation

All experiments to date have been conducted by one operator (the founder) on one codebase (the CDSFL implementation itself). This means:
- All priors reflect one operator's domain expertise and biases
- All tool configurations reflect one operator's choices
- Memory is calibrated to one codebase's flaw distribution
- The pipeline has never been independently replicated

This is the most significant threat to external validity. The mathematical model is general; the empirical calibration is not. Independent replication by other operators on other codebases is required before the model's parameters can be considered validated.

### 9.5 Statistical Power

With K ≤ 5 models and R ≤ 15 rounds per experiment, the sample sizes for per-model statistics are small. This means:
- Capability fingerprint estimates have wide confidence intervals
- Convergence detection may be premature with aggressive thresholds
- Per-flaw-class statistics are sparse for rare flaw classes

The model is designed to be conservative (min-combination for kappa, severity veto, FFAFP constraints), which trades statistical power for safety: it is more likely to declare "not converged" than to miss a genuine flaw.

### 9.6 Falsification Rate Without Structural Enforcement

Without FFAFP, 0–13% of model-submitted findings survived independent falsification in Experiments 12–15. This means 87–100% of submitted findings were false or unverifiable. The improvement to 60–85% after FFAFP enforcement demonstrates that the constraint set works, but also that even with enforcement, 15–40% of findings still fail verification. The residual failure rate may reflect:
- Genuine difficulty of the verification task (some claims are hard to verify mechanically)
- Incomplete tool coverage (claims requiring tools not in the envelope)
- Model hallucination that passes format checks but fails substance checks

---

## Notation Summary

| Symbol | Meaning | Introduced in |
|---|---|---|
| C(n) | Simple corroboration (baseline model) | White paper §2.1 |
| F_n | Structured falsification coverage | White paper §2.2 |
| D(n) | Distributed compute coverage | White paper Part XIII |
| R_n | Residual risk after clean run | This appendix §1 |
| L_n | Expected residual loss (severity-weighted) | This appendix §4 |
| p_ik | Detection probability, pass i, flaw class k | White paper §2.2 |
| d_i | Diversity discount, pass i (scalar) | White paper §2.2 |
| d_ik | Diversity discount, pass i, flaw class k | This appendix §2 |
| d_weight(i,k) | Parameter space overlap component of d_ik | This appendix §2 |
| d_config(i,k) | Operational inference overlap component of d_ik | This appendix §2 |
| o_ik | Overlap of reviewer i with priors, flaw class k | This appendix §2 |
| δ_ij | NMI-based diversity between models i and j | This appendix §2 |
| w_k | Consequence weight, flaw class k | White paper §2.2 |
| s_k | Expected harm/severity, flaw class k | This appendix §4 |
| π_risk,k | Prior flaw rate, flaw class k | This appendix §1 |
| m_k | Miss probability, flaw class k | This appendix §1 |
| Ŝ_{H,k} | Seeded detection sensitivity for class k | This appendix §1 |
| A | Anchor state (A0–A3) | White paper §2.2 |
| ρ | Inter-architecture correlation | White paper Part XIII |
| ψ_ij | Ising pairwise correlation coupling | This appendix §0.1 |
| Z | Ising partition function | This appendix §0.1 |
| G_n | Combined machine-HIL detection | White paper §7.1, this appendix §6 |
| C_M(k) | Machine cumulative detection for class k | This appendix §6 |
| C_H(k) | HIL cumulative detection for class k | This appendix §6 |
| ρ_MH | Cross-correlation (cognitive priming) | White paper §7.1, this appendix §6 |
| IG_HIL | Hint framing penalty (KL divergence) | This appendix §6 |
| E | HIL domain expertise level | White paper §7.1, this appendix §6 |
| M | HIL methodology formality | White paper §7.1, this appendix §6 |
| α | Expertise floor coefficient | This appendix §6 |
| β_pen | Asymmetric calibration overconfidence penalty | This appendix §6 |
| λ_s | Domain variable sensitivity | White paper §7.1, this appendix §6 |
| V_s | Domain-specific variable (pluggable) | White paper §7.1, this appendix §6 |
| E*(t) | Bayesian posterior expertise estimate | White paper §7.1, this appendix §6 |
| κ | HIL calibration metric | This appendix §6 |
| λ(t) | Duane NHPP intensity function | This appendix §7.1 |
| ν | Re-injection rate (fix introduces new flaw) | This appendix §1.1, §7.1 |
| β | Duane shape parameter | This appendix §7.1 |
| η (§1.1) | Novelty of finding (new content vs restated) | This appendix §1.1 |
| η (§7.1) | Duane scale parameter | This appendix §7.1 |
| σ (§1.1) | Fix efficacy (probability fix resolves flaw) | This appendix §1.1 |
| R_det | Post-detection residual risk (Phase 1 output) | This appendix §1.1 |
| R_base | Post-resolution residual risk (Phase 2 output) | This appendix §1.1 |
| ν* | Break-even re-injection rate | This appendix §1.1 |
| γ | Convergence parameter (1 − β) | This appendix §7.1 |
| τ_defer | Synthesis deferral penalty | This appendix §2 |
| H(x) | Abstraction Index (finding depth) | This appendix §7.2 |
| F(x) | Formality component of H(x) | This appendix §7.2 |
| c_F1, c_F2 | Formality coefficients (verifiable, HARD) | This appendix §7.2 |
| ρ_info(x) | Information density component of H(x) | This appendix §7.2 |
| G(x) | Generalisation scope component of H(x) | This appendix §7.2 |
| c_G1, c_G2 | Generalisation coefficients (cross-module, ref depth) | This appendix §7.2 |
| Y(t) | Total Cognitive Yield | This appendix §7.3 |
| H̄(t) | Mean Abstraction Index at time t | This appendix §7.3 |
| V̂(t,T) | Online Total Value Estimator | This appendix §7.4 |
| k_decay(t) | Local exponential decay rate of v_w(t) | This appendix §7.4 |
| Δ̄ | Mean derived scalar Adoption Delta across model pairs | This appendix §7.5 |
| z_conf | Confidence multiplier for emergence threshold | This appendix §8.2 |
| σ̂(Y) | Bootstrap standard error of Y estimates | This appendix §8.2 |
| O_A | Objective Alignment (sycophancy detection) | This appendix §7.5 |
| F_conv | Newly converged finding set | This appendix §7.5 |
| S_sync | Composite sycophancy score (behaviour-based) | This appendix §7.5 |
| S_sync^emp | Empirically-anchored sycophancy score (NMI + Ŝ_H) | This appendix §7.5 |
| w(y) | Null-vector yield weighting | This appendix §7.5 |
| Δ_adopt(A→B) | Adoption rate (fraction of novel partner findings incorporated) | This appendix §7.6 |
| Δ_drop(A→B) | Drop rate (fraction of unique own findings abandoned) | This appendix §7.6 |
| Δ̄(A→B) | Derived scalar adoption delta (mean of rates) | This appendix §7.6 |
| M_suppress | Mutual suppression metric | This appendix §7.5 |
| Sev(f) | Per-finding severity score | This appendix §7.7 |
| S_v | Multi-verifier Bayesian severity | This appendix §7.8 |
| Λ_total | Bayesian log-odds total | This appendix §7.8 |
| Λ_prior | Bayesian log-odds prior | This appendix §7.8 |
| o_i | Determinate verifier output (binary) | This appendix §7.8 |
| D_det | Determinate verifier set | This appendix §7.8 |
| (D_decay,v̄,A,C) | Capability fingerprint | This appendix §7.9 |
| selected(f) | Manager selection predicate | This appendix §7.11 |
| D_n | Defect count at FFF round n | This appendix §7.12 |
| D* | FFF fixed-point defect count | This appendix §7.12 |
| σ | FFF scope expansion ratio | This appendix §7.12 |
| n_{1/2} | FFF convergence half-life | This appendix §7.12 |
| Y_composite | Composite system Total Cognitive Yield | This appendix §8.2 |
| s(f1, f2) | Finding similarity (embedding or lexical) | This appendix §1.3 |
| β | Class bonus weight (similarity) | This appendix §1.3 |
| CLASS_BONUS | Flaw-class match bonus | This appendix §1.3 |
| w(f) | Suppression weight | This appendix §1.4 |
| λ_s | Suppression decay rate | This appendix §1.4 |
| w_floor | Minimum suppression weight | This appendix §1.4 |
| TopK(f, G) | k most similar prior findings | This appendix §1.4 |
| π_mem | Memory-based prior (Beta-Binomial) | This appendix §1.5 |
| ρ_memory | Memory blending weight | This appendix §1.5 |
| S_pos, S_neg | CUSUM drift statistics | This appendix §1.5 |
| κ_set | Set-theoretic convergence stability | This appendix §7.13 |
| κ_rate | Rate-based convergence stability | This appendix §7.13 |
| κ_adopt | Adoption convergence stability | This appendix §7.13 |
| κ(r) | Combined convergence metric | This appendix §7.13 |
| τ_κ | Convergence threshold | This appendix §7.13 |
| η_veto | Severity veto threshold | This appendix §7.13 |
| C_FFAFP | FFAFP admissibility constraint set | This appendix §1.2 |
| ν_k | Literature novelty score (per-finding) | This appendix §1.6 |
| η_int | Internal novelty (within-session) | This appendix §1.1 (Stage 6) |
| η_combined | Literature-calibrated novelty | This appendix §1.1 (Stage 6) |
| c_ext | Source diversity corroboration confidence | This appendix §1.7 |
| c_s | Per-source literature coverage confidence | This appendix §1.7 |
| c_freq | Frequency-scaled detection confidence | This appendix §1.5 |
| α_freq | Frequency scaling coefficient | This appendix §1.5 |
| N_k | Decayed encounter count for flaw class k | This appendix §1.5 |
| (ν_k, c_ext, H/H_max) | Per-finding novelty report triple | This appendix §1.1, §1.6 |
| γ_src | Source independence discount (default 0.7) | This appendix §1.7 |
| r_s, q_s, a_s | Source recall, query quality, access completeness | This appendix §1.7 |
| FPR_tool | Tool false positive rate (for e-value mapping) | This appendix §1.8 |
| e_i | E-value from verification test i | This appendix §1.8 |
| E_combined | Multiplicative e-value composite | This appendix §1.8 |

---

## Intellectual Lineage

The mathematical model draws on several distinct theoretical traditions. This section makes the lineage explicit so that readers can trace each component to its source and evaluate the degree of novel extension.

**Bayesian epistemology.** The recursive R_k(i) update (§1.1) is a direct application of Bayes' theorem to sequential evidence accumulation. The π-vanishing property and the three-phase extension are novel applications of this standard framework to AI-assisted code review.

**Popperian falsification.** The entire pipeline is structured around Popper's criterion: findings must be falsifiable, and unfalsified findings earn provisional corroboration rather than confirmation. The FFAFP constraint set (§1.2) operationalises this as an admissibility gate. The 0–13% survival rate without structural enforcement (Experiments 12–15) provides the empirical case for why Popperian discipline must be mechanically enforced rather than hoped for. Meyer (2017, arXiv:1704.08111) proposed a Popperian framework for AI evaluation; CDSFL extends this with multi-vendor falsification, recursive self-assessment, and an immune-inspired verification pipeline.

**Artificial Immune Systems (AIS).** The immune pipeline's cell-type architecture draws on Forrest et al. (1994, negative selection), de Castro and Timmis (2002, clonal selection), Matzinger's danger theory (2002, signal-based triage), and Greensmith et al. (2005, dendritic cell algorithm). CDSFL diverges from published AIS in several respects: it uses the immune metaphor for a verification pipeline rather than anomaly detection, it operates on structured findings rather than binary feature vectors, and its "self" is defined by tool-verified ground truth rather than training-time exposure. The multi-cell architecture (B-Cell, T-Cell, NK-Cell, Dendritic, Macrophage, O1) appears structurally distinct from published AIS implementations [VERIFY:current — broader AIS survey may reveal closer precedents].

**Holland's Complex Adaptive Systems.** Holland (1992) identifies seven fundamentals of CAS: aggregation, tagging, nonlinearity, flows, diversity, internal models, and building blocks. Five are embodied in CDSFL (aggregation via kappa metrics, tagging via flaw classification, nonlinearity via the Bayesian update, flows via round-to-round information propagation, diversity via multi-vendor panels). Two gaps remain: internal models (anticipatory dispatch based on predicted flaw distribution) and credit assignment (per-model contribution tracking beyond capability fingerprints). The continuous suppression function (§1.4) is a direct formalisation of Holland's frequency-dependent fitness modulation.

**Jerne's idiotypic network theory.** Jerne (1974) proposed that antibodies regulate each other through mutual recognition, creating a self-organising network. The continuous suppression mechanism (§1.4) adapts this: findings suppress each other based on similarity, preventing redundant findings from dominating convergence metrics while preserving a minimum weight (w_floor) to avoid total silencing. The exponential decay form w(f) = exp(-λ_s · Σ sim) is the continuous analogue of Jerne's discrete idiotypic suppression.

**Kohonen's Self-Organising Maps.** Kohonen (1982) SOMs were evaluated and rejected as a direct tool for CDSFL (12 April 2026 assessment). The competitive learning mechanism does not suit the structured, heterogeneous finding space of code review. However, the assessment led to the embedding-based similarity improvement (§1.3): the insight that topological neighbourhood preservation in embedding space is more appropriate than SOM grid topology for finding similarity.

**Duane's reliability growth model.** The NHPP intensity function (§7.1) applies Duane's (1964) model — originally developed for hardware reliability — to AI finding generation. The novel application is using Duane's power law to model the depletion of discoverable findings over rounds, providing the γ convergence parameter that drives round progression decisions.

**Heaps' law.** The input complexity routing (§7.2, Abstraction Index) draws on Heaps' (1978) empirical law relating vocabulary growth to text length. Lai (2023, arXiv:2311.06377) demonstrated Heaps' law in LLM output; CDSFL applies it to input complexity estimation for routing decisions.

**Stanford POPPER framework.** Vos et al. (2025, arXiv:2502.09858) introduced e-value sequential testing for scientific hypothesis validation. CDSFL adapts e-values specifically for the S_k verification gate (§1.8), replacing binary pass/fail with continuously accumulating evidence. The frameworks are complementary: POPPER uses e-values for hypothesis testing in experimental science; CDSFL uses them for verification strength in code review. The Bayesian R_k and the frequentist e-value operate on different aspects of the same problem.

**Hossenfelder's novelty critique.** Hossenfelder (2017, 2019, 2026) argues that unfalsifiable novelty is scientifically worthless and that AI "discoveries" are often rediscoveries. The ν_k metric (§1.6) and its orthogonality with R_k are a direct response: novelty is measured independently of validity, both are required, and high novelty does not bypass the falsification pipeline.

---

## Attribution

The extensions in §1–6 were developed during the multi-architecture collaborative review process described in the white paper (Part XI). The cognitive measurement framework (§7) and emergence formalisations (§8) were developed through confer rounds between Claude Opus 4.6 and Gemini 3.1 Pro (27 March 2026), with all formulas computationally verified using SymPy and Wolfram Alpha. The core models were validated as mathematically sound within their stated assumptions; these extensions were identified as the most direct upgrade path for the next empirical phase. A subsequent 3-model confer (Claude Opus 4.6, Codex GPT-5.4, Gemini 3.1 Pro, 27 March 2026) resolved 5 deferred design decisions, added the manager selection function (§7.11) and mutual suppression metric, and rejected 2 proposed additions (anti-parroting and contribution discount) as premature for formal inclusion. An 8-round mathematical coherence audit (31 March 2026) involving 6 models (Claude Opus 4.6, CC2, Codex GPT-5.4, ChatGPT 5.4, DeepSeek V3.2, Gemini 3.1 Pro) with 39 independent SymPy checks (all passing) produced: §0.1 corroboration branching with normalised Ising/Boltzmann model, full namespace refactor (17 collisions resolved), synthesis deferral operator τ_defer, null-vector guards, separability axioms, ρ domain constraint, seeded defect injection, NMI diversity estimator, empirically-anchored sycophancy trigger, error re-injection rate, HIL framing penalty, and substrate ceiling boundary. The unified self-assessment equation (§1.1, 8 April 2026) was derived during the Exp 37 build. The recursive form was verified by SymPy and Wolfram Alpha. The three-phase extension (η, σ, ν) was confer-verified by Gemini 3.1 Pro and Codex GPT-5.4 — both falsified the original σ placement and corrected it (confer logs: `bench/logs/confer_unified_equation/`). A 25-check internal consistency audit (SymPy, Wolfram, z3) confirmed all 5 identified gaps and disputed two prior claims. The operational form is specified in the CDSFL operational directive §3 and first deployed in Experiment 37 (9 April 2026). The FFAFP calibration protocol (§1.2), embedding similarity (§1.3), continuous suppression (§1.4), persistent memory (§1.5), convergence metrics (§7.13), ouroboros cell (§8.7), and confounds section (§9) were formalised on 12 April 2026 during the Exp 39 preparation session. Three critical errors (corroboration collapse, order dependence, kappa overflow) were caught and corrected through multi-model confer rounds. All extensions were SymPy-verified and are implemented in the `bench/dm/` module. The literature novelty score (§1.6), source diversity corroboration (§1.7), e-value verification gate (§1.8), frequency-scaled confidence (§1.5), and intellectual lineage section were added 14 April 2026, prompted by Hossenfelder's demonstration that AI novelty claims require independent verification. The Stage 6 model evolution (§1.1) integrates ν_k, c_ext, and e-values into the existing recursive framework. Holland CAS, Jerne idiotypic networks, and the Stanford POPPER framework (arXiv:2502.09858) provide the theoretical foundations. All new formulations were SymPy + Wolfram Alpha cross-validated (14 April 2026). Design notes: `experimental_notes/Novelty_Scoring_nu_k_Design_2026-04-14.md`, `experimental_notes/Holland_Kohonen_AIS_Assessment_2026-04-12.md`.

---

*This appendix is a working mathematical supplement. Its extensions are precisely stated so they can be tested. Any extension that fails to improve predictive accuracy over the simpler model it extends should be discarded. The methodology does not depend on any specific equation — it depends on the principle that corroboration is earned through survived falsification.*
