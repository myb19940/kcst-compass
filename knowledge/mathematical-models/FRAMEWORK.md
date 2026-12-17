# Initial mathematical modelling framework (v0.1)
Owner: 11 Mathematical Modeling. Reviewer: 28 AI Validation. All constants are **configurable priors**, not validated findings.

## 1. Normalised grade
For a letter-graded attempt i: `g_i = grade_points_i / max_grade_points` ∈ [0,1].
Only attempts whose scale entry has `counts_in_gpa = true` and kind `letter` produce `g_i`. T, P/F, exempt and W produce no `g_i`.

## 2. Reliability and AnalyzableCourseCount
Reliability `ρ_i` by source: official 1.0, admin/imported(approved) 1.0, student_entered 0.8 (prior). An attempt is *analysable* if it has `g_i`, is completed, and `ρ_i ≥ ρ_min` (0.5).
`AnalyzableCourseCount = |{analysable attempts}|` (latest attempt per course plus earlier attempts as separate observations, flagged).
Stage: A 0–1, B 2–3, C 4–7, D ≥ 8 (config). The stage caps what is *allowed*; each factor still needs its own evidence (§3).

## 3. Per-factor evidence
For factor k with relevant observations i, weight `w_i = ρ_i · rel_ik · rec_i`, where
- `rel_ik` relevance ∈ [0,1] (e.g. category overlap weight, prerequisite link 1.0, same category 0.7, adjacent 0.3, none 0)
- `rec_i = 0.5^(Δterms_i / H)`, half-life H = 4 terms.
Effective sample size `n_eff,k = (Σw_i)² / Σw_i²` (Kish). Factor confidence `c_k = n_eff,k / (n_eff,k + κ_k)`, κ default 3.
Abstain if `n_eff,k < n_min,k` (default 2 for category means, 3 distinct courses across ≥2 terms for time-band and exam-pressure effects).

## 4. Shrinkage estimates
Student overall level: `μ_s = (Σw_i g_i + κ·μ_pop) / (Σw_i + κ)` where μ_pop is the course- or university-level mean (if unknown, 0.5 neutral prior and the factor is marked low-confidence).
Category level: `θ_s,c = (Σw_i g_i + κ·μ_s) / (Σw_i + κ)` → shrinks to the student's own overall level, never to a stereotype.
Pattern effects (time band b, exam-pressure level, submission timing) are estimated on **residuals** to avoid double counting difficulty and ability:
`r_i = g_i − ĝ_i`, with `ĝ_i = μ_s + d_course` (d = course difficulty offset when known, else 0);
`δ_b = Σ_{i∈b} w_i r_i / (Σ_{i∈b} w_i + κ)`. Reported only when the 90 % interval excludes 0 and §3 thresholds hold. Correlational only; wording never implies cause.

## 5. Schedule scoring (soft objective)
Hard constraints live in the CP-SAT model and are never scored.
Each soft factor is centred: `f_k ∈ [−1, 1]`, 0 = neutral. **Missing data → f_k = 0** and `c_k = 0`, so missing information can never lower a score.
`S(schedule) = Σ_k ω_k · c_k · f_k`, with `Σ|ω_k| = 1` across *families*.
Families (one weight budget each, to prevent counting correlated signals twice):
| Family | Factors |
|---|---|
| Progression | unlock score, critical-path slack, required-vs-elective |
| Fit | category fit θ, time-band δ |
| Load | credit load vs typical, difficulty sum, schedule density |
| Exams | exam pressure (only if exam timetable known) |
| Preference | stated time, course and count preferences |
Within a family, factors are combined then clipped to [−1,1]. Default weights are equal across families and must be documented as an unvalidated starting point.

### 5a. Unlock score
For candidate course c in remaining DAG G: `U(c) = Σ_{d ∈ desc(c)} γ^(dist(c,d)−1) · req_d`, γ = 0.6, `req_d` = 1 required, 0.5 elective. Normalised by max over candidates. Plus critical-path slack: `slack(c) = T_remaining − (longest path through c in terms)`; low slack → higher priority.

### 5b. Workload
`L = Σ_i credits_i · (1 + d_i)` vs the student's own median past load `L̃` (or plan default). `f_load = −tanh((L − L̃)/L̃)`.

### 5c. Exam pressure (descriptive)
For exams sorted by start time: `P = Σ_{i<j} (1+d_i)(1+d_j) · exp(−Δt_ij / τ)`, τ = 24 h, Δt in hours between end of i and start of j. Same-day pairs and consecutive days fall out naturally. Shown to students as plain facts ("two exams on 12 Jan"); a *personal* effect is used only via §4 residuals with enough evidence. No fixed grade penalty.

## 6. Grade forecasting
**Current course.** Recorded weighted score `R = Σ_a w_a s_a / Σ_a w_a` over completed weight `W = Σ w_a`. Only when the grading structure is known (weights sum to 100 ± 0.5): expected final `F = W·R + (1−W)·m`, with `m` = shrunk blend of R and the student's category level θ, and interval `F ± z·σ·(1−W)`, σ from the student's assessment dispersion shrunk to a prior. Without a known structure, show only recorded performance.
**Future course.** Baseline B1: `ŷ = μ_course + β·(θ_s,cat − μ_pop)`, β = 1 initially. Intervals from residual quantiles (split-conformal) once ≥ 200 historical outcomes exist; before that, wide prior intervals, and Stage A students always abstain.
**Model gate.** Any more complex model must beat B0 (course mean) and B1 on chronological validation in MAE and interval coverage, without worse calibration in any category or data-quality band.

## 7. Validation plan
Chronological train/test by term, no future leakage (features computed only from records before the target term). Metrics: MAE, 80/90 % interval coverage, calibration curve, per-category and per-stage breakdowns, stability under record perturbation, group bias checks on permitted attributes only. Synthetic data first; real data only with KCST authorisation.

## Factor card template
See factors/_TEMPLATE.md. Every factor above needs a card before implementation.
