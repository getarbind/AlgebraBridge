# AlgebraBridge Assessments

## 1. Purpose and scope

Assessment in AlgebraBridge is primarily formative and embedded in the interactive Workspace. The app checks each submitted move or typed equation, gives feedback, and records evidence that can be reviewed in the Instructor dashboard.

The app does **not** currently include a separate quiz screen, built-in pre/post test, or delayed-retention test. This document also specifies an optional four-item transfer check that an instructor may administer separately on paper or in a form after the learning experience. That check is an instructor-provided extension, not a feature of the app.

This assessment design is for demonstrating the prototype and its intended instructional use. The project does not recruit Grade 7-8 students or collect student assessment data: school policy and the absence of IRB approval preclude that. Synthetic records are not student results and cannot be used to claim learning gains.

## 2. Assessment overview

| Assessment | Where it happens | Purpose | Evidence |
|---|---|---|---|
| Step-level formative checks | AlgebraBridge Workspace | Give immediate feedback while learners practice equation transformations. | Validity, productivity, error category, equation before/after, input source, hints, and scaffold level. |
| Attempt and progress review | Instructor dashboard | Help an instructor inspect patterns across completed app problems. | Attempt status, step accuracy, latency, error counts, scale dependency, scaffold level, and interaction trace. |
| Optional transfer check | Paper or separate form after the walkthrough | Check whether a learner can solve equations with new arrangements independently of the app interface. | Four final answers (0-4 points) and written work for qualitative review. |

The first two assessments are part of the learning experience. The transfer check is separate and optional; it is the only assessment described here that requires a separate handout or form.

## 3. Intended learning outcomes

After guided practice, a learner should be able to:

1. Explain or demonstrate that an equation remains balanced only when an equivalent operation is applied to both sides.
2. Select inverse operations to isolate the variable in one- and two-step linear equations with integer coefficients.
3. Perform the arithmetic needed to reach a solution and verify that solution in the original equation.
4. Recognize common non-equivalent transformations, including one-sided operations and sign or division errors.
5. Continue solving symbolically as visual support fades.
6. Apply these procedures to an equation whose terms are arranged differently, including variables on both sides.

These are intended outcomes for the prototype. The synthetic evaluation does not establish that learners have achieved them.

## 4. Embedded formative assessment

### What the app checks

When a learner submits a move or enters a new equation, AlgebraBridge checks whether the new equation is equivalent to the prior committed equation. It distinguishes whether a step is valid and whether it makes productive progress toward isolating the variable. An unchanged equation is excluded from attempted-step accuracy; a valid but unproductive move is not treated as an error.

When a submitted step is incorrect, the app classifies the procedural error and gives principle-focused feedback. Hints may prompt the learner to consider the balance relationship or an inverse operation, but feedback is not intended to reveal the final answer.

| Error category | Evidence used for classification | Instructional focus |
|---|---|---|
| Asymmetric Operation | An operation changed one side without applying the same operation to the other side. | Preserve equality by making the same change to both sides. |
| Sign Error | A term was transferred across the equals sign without changing its sign, or the equivalent operation has the wrong sign. | Use the inverse operation and track signs. |
| Incorrect Division | Division was applied to only some terms, used in place of multiplication, attempted before isolating the variable term, or performed with a zero divisor. | Isolate the variable term first, then divide every term on both sides by the same nonzero coefficient. |
| Arithmetic Error | The intended operation is appropriate on both sides, but the numerical calculation is wrong. | Recheck the arithmetic while preserving the chosen operation. |
| Invalid Transformation | The new equation is not equivalent to the prior equation and does not fit a more specific category. | Revisit equivalence and verify the transformation. |

The app’s feedback is formative: learners can use it to revise their next step. It is not a summative score or a complete measure of understanding.

### Criteria for reviewing an attempt

Use the following criteria when examining a learner's work in the Workspace or the dashboard:

| Criterion | Look for |
|---|---|
| Equivalence | The transformation preserves the solution set and applies the same operation to both sides. |
| Productive strategy | The step moves toward isolating the variable; an equivalent but unnecessary move is not counted as productive progress. |
| Procedural understanding | The learner's incorrect steps, if any, can be identified by the error categories above. |
| Symbolic independence | The learner completes correct symbolic steps as scaffolding fades, without frequent visual peeks or hints. |
| Verification | The learner substitutes the proposed solution into the original equation or otherwise checks it. |
| Transfer | The learner can solve an equation with a new arrangement of terms, including variables on both sides. |

These criteria support instructional interpretation. Do not infer conceptual understanding from a single correct final answer or from one dashboard metric alone.

## 5. Optional separate transfer check

### Administration

Give this check after the guided AlgebraBridge walkthrough if an additional independent work sample is useful. It can be presented on paper or in a separate form. Ask the learner to solve each equation and show their steps. To make it a transfer check rather than another guided practice item, administer it without using the app, hints, or answer feedback during the check. Do not impose a time limit unless the instructor has a separate, justified reason to do so.

This is a proposed classroom assessment instrument, not an activity currently hosted in the app. In this project it may be reviewed or piloted by adult peers as a demonstration, but no student administration or data collection is proposed.

### Learner prompts and answer key

| Item | Prompt | Expected solution | Main evidence |
|---|---|---|---|
| 1 | Solve `x + 5 = 9`. Show your steps. | `x = 4` | Uses subtraction to undo addition. |
| 2 | Solve `2x + 3 = 11`. Show your steps. | `x = 4` | Applies an inverse operation to both sides, then divides the variable term's coefficient. |
| 3 | Solve `3x - 4 = x + 6`. Show your steps. | `x = 5` | Collects variable terms and constants while preserving equality. |
| 4 | Solve `5x - 3 = 2x + 9`. Show your steps. | `x = 4` | Solves a new variables-on-both-sides equation and checks the result. |

### Scoring

Award **1 point** for each correct final solution and **0 points** for an incorrect or missing final solution, for a total of **0-4 points**. Record the raw total and item-level results; do not assign proficiency bands or make pass/fail decisions from this prototype rubric.

Review written steps separately from the point total. For each item, note whether the learner:

- applied equivalent operations to both sides;
- selected appropriate inverse operations;
- combined like terms and calculated accurately;
- isolated the variable correctly; and
- checked the answer in the original equation.

The final-answer score and the step review answer different questions. A correct answer can result from an invalid or unexplained process, while a learner with a procedural slip may still demonstrate a sound strategy. Use written work to guide feedback rather than changing the four-point score informally.

### Feedback guidance

Give feedback tied to the learner's shown work. For example, identify an operation applied to only one side, a sign change that was not justified by an inverse operation, or division applied to only part of an expression. Prompt the learner to correct and explain the step; do not simply provide the answer if the purpose is to review their reasoning.

## 6. Dashboard evidence and access

To inspect formative evidence from an app session:

1. Open **Instructor dashboard** in the app's top navigation.
2. Review **How learners are solving**, **Error classification**, **Learning trajectory**, **Problem attempts**, and **Recent interaction trace**.
3. Use **Export JSON**, **Events CSV**, or **Summary CSV** from the Problem attempts section if a local copy is needed.

The trajectory requires at least two completed problems. Available metrics include:

| Metric | Interpretation |
|---|---|
| `step_accuracy` | Valid submitted steps divided by attempted steps; an unchanged equation is excluded. |
| `latency_per_step_ms` | Mean time between steps; the first step is measured from problem render. |
| `error_classification` | Counts of procedural step errors by category. |
| `scaffolding_dependency_score` | Visual steps divided by all steps; `1` means all scale steps and `0` means all symbolic steps. |

On the public static site, app events remain in the current browser's local storage unless a separately configured collector is used. Dashboard data is not automatically sent to an instructor or central server. Use the same browser to review that browser's activity, do not enter personally identifying information, and do not clear the log unless deletion is intended.

The optional transfer check is not included in these dashboard metrics or exports. Score and store any separate responses according to the instructor's applicable privacy and record-handling requirements.

## 7. Accessibility and fair use

- Allow learners to show their algebraic work in a format that is accessible to them, while keeping the mathematical task and scoring criterion consistent.
- Provide accessible print or digital formatting, readable equation notation, and adequate workspace.
- Follow any applicable accommodation plan. An accommodation may change presentation or response method without changing the assessed mathematical outcome.
- Do not use speed or latency as a score; time is not part of the transfer-check rubric.
- Interpret errors as opportunities for feedback, not as evidence of a fixed ability or personal trait.

## 8. Relationship to the synthetic evaluation

The separate synthetic evaluation dataset contains generated step outcomes and associated fields. It does **not** contain responses to the four-item transfer check, independent pre/post test scores, or delayed-retention measures. Therefore:

- the transfer check cannot be scored from `analytics/algebrabridge_telemetry.csv`;
- synthetic accuracy and error-rate results are not transfer-check results;
- no real learner effectiveness claim can be made from the synthetic report; and
- a future study with students would require the relevant approvals and permissions before recruitment or collection.
