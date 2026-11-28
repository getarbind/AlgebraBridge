#!/usr/bin/env python3
"""Generate and analyze a reproducible, synthetic AlgebraBridge evaluation."""

import csv
import random
from collections import Counter, defaultdict
from pathlib import Path

from scipy import stats


SEED = 20261127
LEARNERS_PER_CONDITION = 30
PROBLEMS_PER_LEARNER = 3
STEPS_PER_PROBLEM = 6
CONDITIONS = ("Pure_Symbolic", "Static_Dual", "Adaptive")
ERROR_WEIGHTS = (
    ("asymmetric_operation", 0.18),
    ("sign_error", 0.27),
    ("incorrect_division", 0.20),
    ("arithmetic_error", 0.20),
    ("invalid_transformation", 0.15),
)
OUTPUT_DIR = Path(__file__).resolve().parent
CSV_PATH = OUTPUT_DIR / "algebrabridge_telemetry.csv"
REPORT_PATH = OUTPUT_DIR / "synthetic_evaluation_report.md"
FIELDS = (
    "learner_id",
    "condition",
    "problem_id",
    "attempt_id",
    "step_index",
    "is_error",
    "error_type",
    "sds",
    "post_fade_window",
    "scaffolding_level",
    "latency_ms",
    "synthetic",
    "seed",
)


def _condition_values(condition, step_index, rng):
    """Return the simulated error chance, scale dependency, fade state, and level."""
    post_fade = condition == "Adaptive" and step_index >= 4
    if condition == "Pure_Symbolic":
        return 0.32, 0.0, False, 3
    if condition == "Static_Dual":
        return 0.24, max(0.0, min(1.0, rng.gauss(0.55, 0.04))), False, 1
    if post_fade:
        return 0.18, max(0.0, min(1.0, rng.gauss(0.20, 0.04))), True, 2 if step_index < 6 else 3
    return 0.30, max(0.0, min(1.0, rng.gauss(0.75, 0.04))), False, 1


def generate_rows():
    rng = random.Random(SEED)
    rows = []
    for condition in CONDITIONS:
        for learner_number in range(1, LEARNERS_PER_CONDITION + 1):
            learner_id = f"SYN-{condition[:3].upper()}-{learner_number:03d}"
            learner_effect = rng.gauss(0.0, 0.055)
            for problem_number in range(1, PROBLEMS_PER_LEARNER + 1):
                attempt_id = f"{learner_id}-P{problem_number}"
                for step_index in range(1, STEPS_PER_PROBLEM + 1):
                    base_error, sds, post_fade, level = _condition_values(
                        condition, step_index, rng
                    )
                    difficulty = (problem_number - 1) * 0.025
                    step_effect = (step_index - 1) * 0.008
                    practice_effect = (problem_number - 1) * 0.012
                    error_chance = max(
                        0.03,
                        min(
                            0.85,
                            base_error
                            + learner_effect
                            + difficulty
                            + step_effect
                            - practice_effect,
                        ),
                    )
                    is_error = int(rng.random() < error_chance)
                    error_type = (
                        rng.choices(
                            [name for name, _ in ERROR_WEIGHTS],
                            weights=[weight for _, weight in ERROR_WEIGHTS],
                            k=1,
                        )[0]
                        if is_error
                        else ""
                    )
                    latency_ms = round(
                        rng.lognormvariate(10.55 - 0.08 * (problem_number - 1), 0.35)
                    )
                    rows.append(
                        {
                            "learner_id": learner_id,
                            "condition": condition,
                            "problem_id": f"P{problem_number}",
                            "attempt_id": attempt_id,
                            "step_index": step_index,
                            "is_error": is_error,
                            "error_type": error_type,
                            "sds": round(sds, 4),
                            "post_fade_window": int(post_fade),
                            "scaffolding_level": level,
                            "latency_ms": latency_ms,
                            "synthetic": "true",
                            "seed": SEED,
                        }
                    )
    return rows


def _percentile(sorted_values, fraction):
    position = fraction * (len(sorted_values) - 1)
    lower = int(position)
    upper = min(lower + 1, len(sorted_values) - 1)
    weight = position - lower
    return sorted_values[lower] * (1 - weight) + sorted_values[upper] * weight


def _bootstrap_mean_interval(values, rng, iterations=2000):
    means = sorted(
        sum(rng.choice(values) for _ in values) / len(values)
        for _ in range(iterations)
    )
    return _percentile(means, 0.025), _percentile(means, 0.975)


def _holm_adjust(p_values):
    indexed = sorted(enumerate(p_values), key=lambda item: item[1])
    adjusted = [0.0] * len(p_values)
    running_max = 0.0
    count = len(p_values)
    for rank, (original_index, p_value) in enumerate(indexed):
        running_max = max(running_max, min(1.0, (count - rank) * p_value))
        adjusted[original_index] = running_max
    return adjusted


def analyze(rows):
    condition_rows = defaultdict(list)
    learner_errors = defaultdict(lambda: defaultdict(list))
    adaptive_windows = defaultdict(lambda: {"pre": [], "post": []})
    error_counts = defaultdict(Counter)

    for row in rows:
        condition = row["condition"]
        condition_rows[condition].append(row)
        learner_errors[condition][row["learner_id"]].append(row["is_error"])
        if condition == "Adaptive":
            window = "post" if row["post_fade_window"] else "pre"
            adaptive_windows[row["learner_id"]][window].append(row["is_error"])
        if row["is_error"]:
            error_counts[condition][row["error_type"]] += 1

    learner_rates = {
        condition: [
            sum(values) / len(values)
            for values in learner_errors[condition].values()
        ]
        for condition in CONDITIONS
    }

    rng = random.Random(SEED + 1)
    summaries = {}
    for condition in CONDITIONS:
        group = condition_rows[condition]
        rates = learner_rates[condition]
        low, high = _bootstrap_mean_interval(rates, rng)
        summaries[condition] = {
            "learners": len(rates),
            "steps": len(group),
            "accuracy": 1 - sum(row["is_error"] for row in group) / len(group),
            "mean_error": sum(rates) / len(rates),
            "ci_low": low,
            "ci_high": high,
            "mean_sds": sum(row["sds"] for row in group) / len(group),
            "mean_latency": sum(row["latency_ms"] for row in group) / len(group),
        }

    kw_result = stats.kruskal(*(learner_rates[c] for c in CONDITIONS))
    pair_specs = (
        ("Pure_Symbolic", "Static_Dual"),
        ("Pure_Symbolic", "Adaptive"),
        ("Static_Dual", "Adaptive"),
    )
    raw_pair_results = [
        stats.mannwhitneyu(
            learner_rates[first], learner_rates[second], alternative="two-sided"
        )
        for first, second in pair_specs
    ]
    adjusted_p = _holm_adjust([result.pvalue for result in raw_pair_results])

    pre_rates = []
    post_rates = []
    for windows in adaptive_windows.values():
        pre_rates.append(sum(windows["pre"]) / len(windows["pre"]))
        post_rates.append(sum(windows["post"]) / len(windows["post"]))
    fade_result = stats.wilcoxon(pre_rates, post_rates, alternative="two-sided")
    taxonomy_table = [
        [error_counts[condition][error_type] for error_type, _ in ERROR_WEIGHTS]
        for condition in CONDITIONS
    ]
    taxonomy_result = stats.chi2_contingency(taxonomy_table)

    return {
        "summaries": summaries,
        "kw": kw_result,
        "pairs": [
            {
                "first": first,
                "second": second,
                "u": result.statistic,
                "p_raw": result.pvalue,
                "p_holm": adjusted,
            }
            for (first, second), result, adjusted in zip(
                pair_specs, raw_pair_results, adjusted_p
            )
        ],
        "adaptive_pre": sum(pre_rates) / len(pre_rates),
        "adaptive_post": sum(post_rates) / len(post_rates),
        "fade_test": fade_result,
        "taxonomy": taxonomy_result,
        "taxonomy_types": [name for name, _ in ERROR_WEIGHTS],
        "taxonomy_counts": error_counts,
    }


def write_report(results, row_count):
    summaries = results["summaries"]
    lines = [
        "# Synthetic AlgebraBridge Evaluation (Demonstration Only)",
        "",
        f"- Random seed: `{SEED}`",
        f"- Synthetic learner profiles: `{LEARNERS_PER_CONDITION * len(CONDITIONS)}` "
        f"({LEARNERS_PER_CONDITION} per condition)",
        f"- Simulated step records: `{row_count}`",
        "- No human participants or real learner records were used.",
        "- These generated outcomes are illustrative pipeline checks, not evidence "
        "that AlgebraBridge improves learning.",
        "",
        "## Descriptive results",
        "",
        "| Simulated condition | Profiles | Steps | Step accuracy | Mean error rate (95% bootstrap CI) | Mean scale dependency | Mean latency/step (ms) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for condition in CONDITIONS:
        item = summaries[condition]
        lines.append(
            f"| {condition} | {item['learners']} | {item['steps']} "
            f"| {item['accuracy']:.1%} "
            f"| {item['mean_error']:.1%} "
            f"({item['ci_low']:.1%}–{item['ci_high']:.1%}) "
            f"| {item['mean_sds']:.2f} | {item['mean_latency']:.0f} |"
        )

    kw = results["kw"]
    lines.extend(
        [
            "",
            "## Statistical checks on the synthetic data",
            "",
            f"- Kruskal–Wallis test on learner-level error rates: "
            f"`H = {kw.statistic:.3f}`, `p = {kw.pvalue:.5g}`.",
            "- Pairwise Mann–Whitney U tests (two-sided), with Holm adjustment:",
            "",
            "| Contrast | U | Raw p | Holm-adjusted p | Rank-biserial r |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for item in results["pairs"]:
        n_first = summaries[item["first"]]["learners"]
        n_second = summaries[item["second"]]["learners"]
        effect = 1 - (2 * item["u"] / (n_first * n_second))
        lines.append(
            f"| {item['first']} vs {item['second']} | {item['u']:.1f} "
            f"| {item['p_raw']:.5g} | {item['p_holm']:.5g} | {effect:.3f} |"
        )

    fade = results["fade_test"]
    taxonomy = results["taxonomy"]
    lines.extend(
        [
            "",
            f"- Adaptive simulated profiles: mean error rate was "
            f"`{results['adaptive_pre']:.1%}` before the simulated fade window and "
            f"`{results['adaptive_post']:.1%}` after it; paired Wilcoxon "
            f"`W = {fade.statistic:.3f}`, `p = {fade.pvalue:.5g}`.",
            f"- Error-type distribution across simulated conditions: "
            f"chi-square `χ² = {taxonomy.statistic:.3f}`, "
            f"`df = {taxonomy.dof}`, `p = {taxonomy.pvalue:.5g}`.",
            "",
            "## Interpretation boundary",
            "",
            "The generator deliberately assigns different error probabilities to "
            "conditions and a lower simulated error probability after the adaptive "
            "fade point. The tests therefore demonstrate that the data and analysis "
            "pipeline run; their p-values and effect sizes must not be interpreted as "
            "findings about real learners, causal effects, or learning gains. The "
            "adaptive pre/post comparison is also a programmed simulation pattern, "
            "not observed learner behavior.",
            "",
            "Reproduce with `python3 analytics/synthetic_evaluation.py`. The generated "
            "CSV is marked with `synthetic=true` and includes the columns consumed by "
            "`statmodel.py`.",
            "",
        ]
    )
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main():
    rows = generate_rows()
    with CSV_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    results = analyze(rows)
    write_report(results, len(rows))
    print(f"Wrote {CSV_PATH}")
    print(f"Wrote {REPORT_PATH}")
    print(f"Generated {len(rows)} synthetic step records (seed {SEED}).")
    for condition, summary in results["summaries"].items():
        print(
            f"{condition}: accuracy={summary['accuracy']:.1%}, "
            f"learner-mean error={summary['mean_error']:.1%}, "
            f"95% bootstrap CI=({summary['ci_low']:.1%}, {summary['ci_high']:.1%})"
        )
    print(
        f"Kruskal-Wallis: H={results['kw'].statistic:.3f}, "
        f"p={results['kw'].pvalue:.5g}"
    )
    print(
        "Adaptive simulated pre/post error rates: "
        f"{results['adaptive_pre']:.1%} / {results['adaptive_post']:.1%}"
    )


if __name__ == "__main__":
    main()
