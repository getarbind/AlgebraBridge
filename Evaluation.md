# AlgebraBridge Learning Evaluation Plan

## 1. Purpose and evaluation scope

This plan describes a **synthetic-only evaluation** of AlgebraBridge. Strict school policy and the absence of IRB approval prohibit recruiting students or collecting student interaction data for this project. Accordingly, the current evaluation does not involve human participants, classroom observations, surveys, or real learner records.

The current purpose is to:

1. exercise the data-generation and analysis workflow;
2. verify that the planned data fields and summary statistics can be produced reproducibly; and
3. demonstrate how the measures would be interpreted if an approved study were possible.

This is a simulation and analysis-pipeline check, **not an empirical test of learning effectiveness**. Synthetic profiles are generated software test cases; they are not actual students or representations of children.

## 2. Evaluation questions

The current synthetic evaluation addresses workflow questions, not causal learning questions:

- Does the generator produce the intended number of synthetic records, with condition, step, error, scaffold, scale-dependency, and latency fields?
- Can the analysis script summarize error and accuracy measures at the condition and profile levels?
- Can the planned group-comparison, fade-window, and error-taxonomy analyses run and produce a reproducible report?
- Does the report clearly distinguish simulated patterns from evidence about real learning?

It cannot answer whether AlgebraBridge improves achievement, supports transfer, increases independence, or benefits any real learner group.

## 3. Participants and ethics

**Human participants recruited: none.** No access to students is requested or assumed. No identifying or protected information is collected.

The generator creates 90 pseudonymous synthetic profiles with IDs prefixed by `SYN-`. Every CSV row includes `synthetic=true` and the fixed seed. These identifiers and records are artificial and must remain labeled as synthetic if copied or analyzed elsewhere. Do not combine this dataset with real classroom exports or present its simulated profiles as recruited participants.

## 4. Synthetic study design

### Conditions

The generator includes three comparison scenarios:

| Synthetic condition | Simulated representation and support |
|---|---|
| `Pure_Symbolic` | Symbolic work only; scale-dependency score (`sds`) is 0.00 and scaffold level is 3. |
| `Static_Dual` | Fixed dual representation; mean scale-dependency score is approximately 0.55 and scaffold level is 1. |
| `Adaptive` | Visual support is simulated for the first three step positions, then fades; scale dependency and scaffold level decrease in the later positions. |

These are **data-generation scenarios only**. The live GitHub Pages app does not have a condition selector. Its **Teacher override** changes the scaffold level, not the experimental condition, and its problem presets select equations, not conditions. The live experience is the adaptive visual-to-symbolic design.

### Simulated profiles and activity

- Generate 30 synthetic profiles per condition (90 total).
- Give each profile three simulated problem attempts.
- Create six step records per attempt.
- Produce 18 rows per profile and 1,620 rows total (540 per condition).
- Assign each row a problem ID, attempt ID, step index, error outcome/type, scale-dependency score (`sds`), post-fade flag, scaffold level, latency, and synthetic marker.

The records are generated from assumptions rather than replayed app sessions. In particular, step positions are not proof that a real learner completed the corresponding equation sequence, and these rows are not raw UI event logs.

### Explicit generation assumptions

The deterministic script is [analytics/synthetic_evaluation.py](./analytics/synthetic_evaluation.py). It uses seed `20261127`. Its principal assumptions are:

| Input | Simulation rule |
|---|---|
| Base step-error probability | 0.32 for `Pure_Symbolic`; 0.24 for `Static_Dual`; 0.30 for `Adaptive` before fade and 0.18 after fade. |
| Individual profile variation | One normally distributed profile effect is generated per synthetic profile (mean 0, standard deviation 0.055). |
| Problem and step effects | Error chance increases with later problem difficulty and step position, with a small programmed practice adjustment for later problems. |
| Error-type mix | See the per-category weights below. |
| Scale dependency (`sds`) | 0.00 for `Pure_Symbolic`; approximately 0.55 for `Static_Dual`; approximately 0.75 before and 0.20 after the adaptive fade point. |
| Fade timing | Adaptive records at step positions 1-3 are pre-fade; positions 4-6 are post-fade. Levels are L1 before fade, L2 at positions 4-5, and L3 at position 6. |
| Latency | Drawn from a log-normal distribution, with a programmed small decrease across later problems. |

The generator clamps step-error probabilities to a valid range and samples a procedural error type only when the row is marked as an error. Because these differences are deliberately encoded, group contrasts and p-values primarily reflect the script's assumptions and random seed.

Error types are sampled only on simulated error rows:

| Error category | Probability among error rows |
|---|---:|
| Asymmetric operation | 18% |
| Sign error | 27% |
| Incorrect division | 20% |
| Arithmetic error | 20% |
| Invalid transformation | 15% |

These weights total 100%.

## 5. Data and measures

The generated file is [analytics/algebrabridge_telemetry.csv](./analytics/algebrabridge_telemetry.csv). It is a synthetic **step-level analysis dataset** intended to match fields used by the draft [statmodel.py](./statmodel.py). It is not interchangeable with authentic app event exports processed by [analytics/analyze.py](./analytics/analyze.py).

| Measure | Operational definition in the synthetic analysis |
|---|---|
| `is_error` | Binary outcome for each simulated step (1 = error, 0 = no error). |
| Step accuracy | One minus the error proportion, summarized by condition. |
| Learner-level error rate | Mean of `is_error` across each synthetic profile's step records; this is the unit used for between-condition rank tests. |
| `error_type` | One of the five AlgebraBridge procedural categories, assigned to error rows using the programmed weights. |
| `sds` | Simulated scale-dependency score from 0 (symbolic only) to 1 (all steps visual). |
| `post_fade_window` | Marks Adaptive rows at step positions 4-6; it is assigned by the generator, not triggered by a learner's actual streak. |
| `scaffolding_level` | Simulated level: 1 (full support), 2 (partial fading), or 3 (symbolic independence). |
| `latency_ms` | Simulated time associated with the step, in milliseconds. |

The data does not currently contain independent pre/post test scores, delayed-retention scores, actual hint use, or authentic app event traces. Therefore, those outcomes cannot be analyzed from this dataset.

## 6. Analysis plan

Run the generator and analysis from the repository root:

```bash
python3 analytics/synthetic_evaluation.py
```

The script requires SciPy. It writes the CSV above and [analytics/synthetic_evaluation_report.md](./analytics/synthetic_evaluation_report.md).

The current analysis uses the following steps:

1. **Descriptive summaries:** For each condition, report the number of profiles and step records, overall step accuracy, mean learner-level error rate, a 95% bootstrap confidence interval for that mean (2,000 resamples of profiles), mean `sds`, and mean latency.
2. **Overall condition comparison:** Apply a Kruskal-Wallis test to the three groups of 30 learner-level error rates.
3. **Pairwise comparisons:** Apply two-sided Mann-Whitney U tests to each condition pair. Adjust the three p-values using Holm's method and report rank-biserial effect sizes.
4. **Adaptive fade-window comparison:** For each Adaptive profile, calculate a pre-fade error rate from step positions 1-3 and a post-fade rate from positions 4-6 across its three attempts. Use a paired Wilcoxon signed-rank test.
5. **Error taxonomy:** Form a condition-by-error-type contingency table and apply a chi-square test to the distribution of error categories.

Repeated steps are summarized to the synthetic-profile level for the rank tests so each profile contributes one rate per condition. Even so, these procedures only characterize the generated data. The p-values are not inferential evidence about a student population because the profiles are not sampled from people and the condition effects are built into the generator.

The separate `statmodel.py` file contains draft model code. The reproducible synthetic report is generated by `analytics/synthetic_evaluation.py`; do not describe the draft model as run or as producing the linked report.

## 7. Validation and reproducibility checks

For each run, verify that:

- the script exits successfully and records seed `20261127`;
- the output contains 1,620 rows, with 540 rows in each condition;
- every generated row is marked `synthetic=true`;
- identifiers, condition names, step indices, probabilities, and error categories are valid;
- the report and dataset are regenerated from the same script run; and
- rerunning with the same code and seed reproduces the same data and numerical results.

The generated report includes descriptive and inferential outputs and an interpretation boundary. The current example results are also summarized in [Instructions.md](./Instructions.md), but the generated report is the detailed result record.

### Current generated run (synthetic only)

The following values are copied from the current generated report. They are simulated outputs, not findings about learners:

| Synthetic condition | Step accuracy | Mean error rate (95% bootstrap CI) | Mean scale dependency (`sds`) |
|---|---:|---:|---:|
| Pure Symbolic | 63.3% | 36.7% (33.0%-40.4%) | 0.00 |
| Static Dual | 69.4% | 30.6% (27.0%-34.3%) | 0.55 |
| Adaptive | 75.9% | 24.1% (20.0%-28.7%) | 0.47 |

The Kruskal-Wallis result is `H = 14.530, p = 0.00069957`. In Adaptive, the simulated mean error rate is 27.0% before the fade window and 21.1% after it; the paired Wilcoxon result is `W = 90.500, p = 0.085001`. Pairwise tests and the error-taxonomy result are in [analytics/synthetic_evaluation_report.md](./analytics/synthetic_evaluation_report.md).

## 8. Interpretation and limitations

The current run reports different error rates among the synthetic conditions and a lower programmed error probability after the simulated Adaptive fade point. Those patterns are expected because the generator explicitly sets those probabilities. A statistically significant omnibus test in this setting only confirms that the generated distributions differ under these assumptions; it does not show that the adaptive product is more effective.

The synthetic analysis can support claims about code execution, data shape, reproducibility, and reporting behavior. It cannot support claims about real learner accuracy, accessibility, usability, transfer, retention, or causal impact. Latency and error-type frequencies are generated values, not observed behaviors.

## 9. Future human-subject evaluation (not part of this deliverable)

Any future study with students would require the appropriate IRB approval, school authorization, guardian consent, and student assent before recruitment or data collection. Such a study should use a pre-registered protocol, privacy-preserving identifiers, independent pre/post transfer assessments, and a comparison design appropriate to the approved setting. Its participant data must be stored and analyzed separately from the synthetic demonstration dataset. No such recruitment or study is proposed or conducted here.
