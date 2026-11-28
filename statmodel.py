import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM
from scipy import stats

# 1. Load & Prepare Data
df = pd.read_csv("algebrabridge_telemetry.csv")
df["condition"] = pd.Categorical(
    df["condition"],
    categories=["Pure_Symbolic", "Static_Dual", "Adaptive"],
    ordered=False
)
df["step_scaled"] = (df["step_index"] - df["step_index"].mean()) / df["step_index"].std()

# ---------------------------------------------------------
# A. Step-Level Binomial Mixed Model (Variational Bayes GLMM)
# ---------------------------------------------------------
random_effects = {"learner": "0 + C(learner_id)"}
glmm_model = BinomialBayesMixedGLM.from_formula(
    "is_error ~ C(condition) * step_scaled",
    random_effects,
    data=df
)
glmm_res = glmm_model.fit_vb()
print("=== Step-Level Binomial GLMM ===")
print(glmm_res.summary())

# ---------------------------------------------------------
# B. Error Rate vs. SDS (Linear Mixed-Effects Model)
# Comparing Static_Dual vs. Adaptive
# ---------------------------------------------------------
df_dual = (
    df[df["condition"].isin(["Static_Dual", "Adaptive"])]
    .groupby(["learner_id", "condition", "problem_id"], observed=True)
    .agg(error_rate=("is_error", "mean"), mean_sds=("sds", "mean"))
    .reset_index()
)

lmm_sds = smf.mixedlm(
    "error_rate ~ mean_sds * C(condition)",
    data=df_dual,
    groups=df_dual["learner_id"]
).fit(reml=True)
print("\n=== Error Rate vs. SDS LMM ===")
print(lmm_sds.summary())

# ---------------------------------------------------------
# C. Post-Fade Stability Check (Within Adaptive Condition)
# ---------------------------------------------------------
df_adaptive = df[df["condition"] == "Adaptive"].copy()
fade_glmm = BinomialBayesMixedGLM.from_formula(
    "is_error ~ post_fade_window + C(scaffolding_level)",
    {"learner": "0 + C(learner_id)"},
    data=df_adaptive
).fit_vb()
print("\n=== Post-Fade Stability Model ===")
print(fade_glmm.summary())

# ---------------------------------------------------------
# D. Non-Parametric Kruskal-Wallis & Mann-Whitney Pairwise
# ---------------------------------------------------------
df_learner = (
    df.groupby(["learner_id", "condition"], observed=True)
    .agg(overall_error_rate=("is_error", "mean"))
    .reset_index()
)

groups = [
    g["overall_error_rate"].values
    for _, g in df_learner.groupby("condition", observed=True)
]
kw_stat, kw_p = stats.kruskal(*groups)
print(f"\nKruskal-Wallis H = {kw_stat:.4f}, p = {kw_p:.4f}")

# Pairwise Mann-Whitney U with Holm-Bonferroni correction
conds = ["Pure_Symbolic", "Static_Dual", "Adaptive"]
pairs = [(conds[i], conds[j]) for i in range(len(conds)) for j in range(i + 1, len(conds))]
for c1, c2 in pairs:
    x = df_learner[df_learner["condition"] == c1]["overall_error_rate"]
    y = df_learner[df_learner["condition"] == c2]["overall_error_rate"]
    u_stat, p_val = stats.mannwhitneyu(x, y, alternative="two-sided")
    # Rank-biserial correlation effect size
    r_rb = 1 - (2 * u_stat) / (len(x) * len(y))
    print(f"{c1} vs {c2}: U = {u_stat:.2f}, raw p = {p_val:.4f}, rank-biserial r = {r_rb:.3f}")

# ---------------------------------------------------------
# E. Error Taxonomy Contingency Table (Chi-Square)
# ---------------------------------------------------------
err_ct = pd.crosstab(
    df[df["is_error"] == 1]["condition"],
    df[df["is_error"] == 1]["error_type"]
)
chi2, p_chi2, dof, _ = stats.chi2_contingency(err_ct)
print(f"\nError Taxonomy Chi-Square = {chi2:.4f}, dof = {dof}, p = {p_chi2:.4f}")