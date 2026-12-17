# AAIE — Adaptive Academic Intelligence Engine: architecture (v0.1, proposed)

AAIE is a set of pure Python packages with typed inputs and outputs. It knows nothing about KCST except what the per-university configuration tells it, and nothing about the LLM.

## Layers
```mermaid
flowchart TB
  IN[Academic record snapshot<br/>attempts, assessments, meeting & exam snapshots, plan, policy, config] --> L1
  L1[1. Rules layer — deterministic<br/>GPA, credits, retakes, T, foundation, requirement satisfaction] --> L2
  L2[2. Graph layer — deterministic<br/>eligibility, unlock counts, critical path, bottlenecks, cycle checks] --> L3
  L3[3. Evidence layer — statistical<br/>reliability, AnalyzableCourseCount, per-factor n_eff, stage, confidence] --> L4
  L4[4. Profile layer — adaptive<br/>shrunk estimates per category, time band, exam pressure, submission timing] --> L5
  L5[5. Decision layer<br/>schedule optimiser CP-SAT, progression recommender, grade forecaster] --> OUT
  OUT[Outputs: values + confidence + abstained flag + explanation codes]
  OUT --> API[Backend API] --> UI[Student UI: approved bilingual phrases only]
  OUT --> AST[Assistant: explains outputs, cannot change them]
```

| Package | Layer | Main libs |
|---|---|---|
| `academic-engine/rules` | 1 | stdlib Decimal |
| `academic-engine/graph` | 2 | NetworkX |
| `academic-engine/evidence`, `profile`, `patterns`, `exams` | 3–4 | NumPy, SciPy, pandas |
| `schedule-engine` | 5 | OR-Tools CP-SAT |
| `prediction-engine` | 5 | NumPy/SciPy; scikit-learn only after baselines are beaten |

## Contracts
- Input: `AcademicSnapshot` (immutable, versioned by `record_version_hash`) + `PolicyConfig` + `AaieConfig`.
- Output envelope for every analytic: `{value, interval?, confidence ∈ [0,1], abstained: bool, evidence: {n_eff, sources}, explanation_codes: [..]}`.
- Same input → same output (deterministic seeds). Every output stores the config version used.

## Visibility rule
The student API exposes values (GPA, eligibility, schedules, grade ranges when not abstained) and explanation codes mapped to phrases like "ستصبح التوصيات أدق مع إضافة نتائج مواد أكثر". It never exposes weights, factor scores, penalties, stage letters or AnalyzableCourseCount. Admin users with `aaie_config` permission can view and version parameters.

## Learning loop
New reliable record → recompute evidence → profile snapshot. Predictions are logged; when the real grade arrives the residual feeds calibration monitoring (AI Validation agent owns drift reports). No student is labelled; profiles are recomputed from data every time, so early results fade as evidence grows (recency weighting).

## Research hygiene
docs/research/ keeps four lists: known methods used (empirical Bayes shrinkage, CP-SAT, DAG analysis, conformal intervals), proposed adaptations, implementation decisions, unvalidated hypotheses. No novelty or patent claims without prior-art and legal review.
