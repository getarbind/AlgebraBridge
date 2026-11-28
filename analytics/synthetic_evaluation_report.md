# Synthetic AlgebraBridge Evaluation (Demonstration Only)

- Random seed: `20261127`
- Synthetic learner profiles: `90` (30 per condition)
- Simulated step records: `1620`
- No human participants or real learner records were used.
- These generated outcomes are illustrative pipeline checks, not evidence that AlgebraBridge improves learning.

## Descriptive results

| Simulated condition | Profiles | Steps | Step accuracy | Mean error rate (95% bootstrap CI) | Mean scale dependency | Mean latency/step (ms) |
|---|---:|---:|---:|---:|---:|---:|
| Pure_Symbolic | 30 | 540 | 63.3% | 36.7% (33.0%–40.4%) | 0.00 | 37783 |
| Static_Dual | 30 | 540 | 69.4% | 30.6% (27.0%–34.3%) | 0.55 | 38237 |
| Adaptive | 30 | 540 | 75.9% | 24.1% (20.0%–28.7%) | 0.47 | 37188 |

## Statistical checks on the synthetic data

- Kruskal–Wallis test on learner-level error rates: `H = 14.530`, `p = 0.00069957`.
- Pairwise Mann–Whitney U tests (two-sided), with Holm adjustment:

| Contrast | U | Raw p | Holm-adjusted p | Rank-biserial r |
|---|---:|---:|---:|---:|
| Pure_Symbolic vs Static_Dual | 592.0 | 0.034025 | 0.068051 | -0.316 |
| Pure_Symbolic vs Adaptive | 691.5 | 0.00032585 | 0.00097754 | -0.537 |
| Static_Dual vs Adaptive | 589.0 | 0.038596 | 0.068051 | -0.309 |

- Adaptive simulated profiles: mean error rate was `27.0%` before the simulated fade window and `21.1%` after it; paired Wilcoxon `W = 90.500`, `p = 0.085001`.
- Error-type distribution across simulated conditions: chi-square `χ² = 14.684`, `df = 8`, `p = 0.065599`.

## Interpretation boundary

The generator deliberately assigns different error probabilities to conditions and a lower simulated error probability after the adaptive fade point. The tests therefore demonstrate that the data and analysis pipeline run; their p-values and effect sizes must not be interpreted as findings about real learners, causal effects, or learning gains. The adaptive pre/post comparison is also a programmed simulation pattern, not observed learner behavior.

Reproduce with `python3 analytics/synthetic_evaluation.py`. The generated CSV is marked with `synthetic=true` and includes the columns consumed by `statmodel.py`.
