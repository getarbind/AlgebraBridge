# AlgebraBridge: Viewer and Evaluation Instructions

AlgebraBridge is an interactive algebra learning prototype for Grade 7-8 learners (approximately ages 11-14). It teaches linear equations by keeping a visual balance scale and symbolic equation in sync, then fading visual support as symbolic work becomes more independent.

The four sections below describe the **learning technology**, the **learning experience**, the **learning assessments**, and the **learning evaluation** separately.

> **Quick reviewer map**
> - **Technology:** Section 1, including the live app link and the architecture overview.
> - **Experience:** Section 2, including the guided learner walkthrough.
> - **Assessments:** Section 3, including in-app feedback, dashboard evidence, and the optional transfer check.

## 1. Learning Technology

### What the technology is

The learning technology is the AlgebraBridge web app: a browser-based interactive workspace that pairs an iconic balance-scale model with a symbolic equation solver. A learner can manipulate blocks, choose algebraic operations, or type the next equation line. Both representations update together.

The intended audience is students learning one- and two-step linear equations, especially equations with whole-number coefficients and variables on both sides. The prototype is sufficiently interactive for a viewer to try the problem sequence, make valid and invalid moves, observe feedback, and inspect the resulting progress data.

### How the technology is put together

The app is a browser-based React/TypeScript application. Its algebra engine holds an equation as integer coefficients in the form `a·x + b = c·x + d`; the scale and symbolic workspace are two synchronized views of that same state. The app keeps an anchor at the last committed balanced equation. Symbolic entries are checked against that anchor, while visual exploration may temporarily tip the scale; once the learner restores balance in a new configuration, the series of manipulations is committed as one visual step. Integer terms are used so each term corresponds exactly to a physical block.

The app includes a local event logger and an instructor dashboard. The README describes an optional Express collector that can receive finished attempts and write JSON Lines to a server data file. GitHub Pages serves only static files, and the collector implementation is not present in this repository snapshot; a project owner would need to provide and host it separately.

### Architecture

The table summarizes the logical components described in the README. It is an architecture overview, not a list of source files included in this repository snapshot. The runnable app is the prebuilt `dist/index.html`; the source modules and optional collector are not included here.

| Layer | Module | Responsibility |
|---|---|---|
| Layer | Logical component | Responsibility |
|---|---|---|
| Algebra engine | Equation model and operations | Integer equation state, algebra operations, parsing, and LaTeX/text formatting. |
| Algebra engine | Error classifier | Step validation and procedural error classification. |
| Algebra engine | Scaffolding controller | Fading rules, hints, and level-aware feedback. |
| Algebra engine | Problem catalog | Preset problems and custom-problem validation. |
| Shared state | Equation context | Single source of truth and actions that keep both views synchronized. |
| Telemetry | Event logger | Browser event log, optional server POST, and CSV/JSON exports. |
| Telemetry | Metrics | Per-attempt and aggregate metrics. |
| Visual interface | Balance scale | Scale, blocks, steppers, and Framer Motion drag/tilt behavior. |
| Symbolic interface | Algebra workspace | KaTeX equation, move builder, typed entry, step ledger, and feedback. |
| Scaffolding interface | Level controller | Level track, progress streak, and teacher override. |
| Instructor interface | Analytics dashboard | Summary metrics, charts, attempts, interaction trace, and exports. |
| Shared components | Problem picker and math renderer | Problem selection and math-rendering support. |
| Optional telemetry server | Express collector | Separately hosted collector; the README describes JSON Lines output under `server/data/` (not included here). |
| Analytics | `analytics/analyze.py` | Analyzes exported app telemetry and produces text, JSON, or CSV reports. |

In the documented state model, each side has an `xCount` and a `constants` value. The equation also tracks whether it is balanced and the history of committed steps:

```ts
interface EquationState {
  leftSide: { xCount: number; constants: number };
  rightSide: { xCount: number; constants: number };
  isBalanced: boolean;      // both sides equal at the solution (and a !== c)
  stepHistory: string[];    // committed equations, formatted as LaTeX
}
```

The shared store is the source of truth: the scale and symbolic workspace do not maintain separate equations. It keeps an anchor at the last committed balanced state so a typed transformation can be checked against the prior equation. Integer coefficients ensure each term corresponds exactly to physical blocks. A division that would split a block, such as dividing `2x + 3 = 11` by 2 before isolating `x`, is treated as premature division.

When separately deployed, the optional collector stores received events as JSON Lines under `server/data/`. In the standard viewer flow, events stay in browser `localStorage`; [analytics/analyze.py](./analytics/analyze.py) can process JSON, Events CSV, or server JSONL exports. This architecture is described in the README; the prebuilt app is sufficient to open and use the published course.

### How to access it

1. Open the published app: [https://getarbind.github.io/AlgebraBridge/](https://getarbind.github.io/AlgebraBridge/).
2. The app opens on **Workspace**. No account or password is required.
3. A generated value appears in the **Learner ID** field. Keep it for the walkthrough, or replace it with a non-identifying classroom ID supplied by your instructor. Do not enter a name, email, or other personal information.
4. If the site fails to load, refresh or open the link in another browser. The prototype is published as a static site using GitHub Pages.

If you are working from a local repository copy, install Node.js 18.18 or later, open a terminal in the repository folder, and run:

```bash
npm install
npm run preview
```

Then open `http://localhost:4173/`. This previews the provided static build; using the online link is the simplest way for classmates to access it.

For maintainers working in a complete source checkout, the README also documents `npm run dev` for local development, `npm test` for parser/error-classification/fading tests, and `npm run build` for type-checking and building the production files in `dist/`. The GitHub Pages workflow publishes the already-built `dist/` directory on pushes to `main` or when manually triggered; it does not rebuild the app. Therefore, maintainers must regenerate and commit `dist/` when application code changes. In repository settings, choose **Settings → Pages → Build and deployment → Source → GitHub Actions**. The published URL appears in Pages settings and the deployment workflow. GitHub Pages is the deployment platform documented for this project.

In a complete development setup with the collector implementation available, the README's optional workflow starts it with `npm run server` on port 4000; setting `VITE_TELEMETRY_ENDPOINT=/api/telemetry` makes the app POST finished attempts, and **Sync to server** sends attempts that have not yet synced. These server commands are not runnable from this repository snapshot because the collector source is absent. A hosted collector needs persistent disk because it writes JSON Lines; static sites and serverless hosts do not retain that file.

### What to look at and how to operate it

- **Problems**: The preset list appears near the top of Workspace. Select a problem to load it. The **Custom equation** box and **Load** button are available for supported custom problems.
- **Balance scale**: The left panel shows each side as blocks on pans. Violet boxes represent `x`, brass weights represent positive constants, red balloons represent negative constants, and outlined boxes represent `-x`. A level scale means the two sides are balanced.
- **Equation**: The right panel shows the same state symbolically and records submitted steps in a ledger. The shared `=`/`≠` balance indicator links the symbolic and visual views.
- **Scale controls**: Use `+x`, `-x`, `+1`, and `-1` below either pan, or drag blocks from the shelf. Apply matching changes to both sides to preserve balance. The scale may tip during the first half of a visual move; the app records a complete visual step when the pans balance again. Use **Undo** to reverse the latest committed step.
- **Synchronized response**: Removing a weight from only one pan immediately changes the equation and tips the scale. Removing the matching weight from the other pan restores balance and records the paired visual change as one step. A symbolic **Left only** or **Right only** move is rejected; the app briefly shows the imbalance, then restores the committed state.
- **Division on the scale**: Choose a number in **Share both pans into** and select **groups** to divide both sides.
- **Choose a move**: In the equation workspace, choose **Add**, **Subtract**, or **Divide**; set **Amount**; choose **number** or **x-term**; select **Both sides**; then choose **Apply**.
- **Write the next line**: Select this input mode, enter the next equation (for example, `2x = 8`), and select **Check**.
- **Hint** and **Restart**: **Hint** gives a principle-based prompt. **Restart** resets the current problem.
- **Scaffolding level**: The level track shows full visual support, a fading/wireframe scale, or symbolic independence. A peek is available at the most independent level.

The three scaffolding levels determine the scale appearance, feedback style, and default input mode:

| Level | Scale and equation | Hints and feedback | Default input |
|---|---|---|---|
| 1: Full scaffolding | Fully visible scale, solid blocks, color-coded equation | Concrete prompt, such as “take 3 weights off both pans” | Choose a move |
| 2: Partial fading | Translucent wireframe scale | Symbolic prompt, such as “what is the inverse of adding 3?” | Choose a move |
| 3: Symbolic independence | Scale hidden; a logged **peek** is available; equation colors removed | Short self-check, such as “check your signs” | Write the next line |

### Learning design principles in the technology

- **Bruner's modes:** Dragging blocks is enactive, the balance scale is iconic, and the equation is symbolic. Fading is intended to support movement between these forms.
- **Dual Coding (Paivio):** The color key, blocks, and equation represent the same terms in two formats. The shared `=`/`≠` balance indicator reinforces the relationship.
- **Cognitive Load Theory:** The move builder makes choosing an operation easier while learners focus on the inverse operation. The scale can fade when it becomes less necessary, reflecting the expertise-reversal effect; presets progress from simpler equations to variables on both sides.
- **Relational equals sign:** The scale presents `=` as a balance relationship, not merely a signal to write an answer.

The supported problem domain is linear equations with whole-number coefficients and a whole-number solution. Fractions and distribution such as `2(x + 1)` are outside scope. Custom equations are validated when loaded, and the scale draws individual blocks, so custom equations are limited to about 60 blocks. Dragging uses pointer interaction; the steppers and buttons provide keyboard/touch alternatives, and the scale state is announced to screen readers with an `aria-live` region. See the architecture and design discussion in [README.md](./README.md).

## 2. Learning Experience

### Intended experience

AlgebraBridge is designed as a short, self-paced independent learning experience that can also be demonstrated in a classroom or peer review. A learner moves from an enactive/iconic representation (manipulating blocks and reading the balance scale) to symbolic equation solving. The preset sequence increases in complexity. The scale fades as learners demonstrate correct symbolic steps and can return after repeated errors.

The app itself embeds the experience; no separate course platform is required. A suggested walkthrough takes about 15-20 minutes, depending on how much time the viewer spends exploring.

### Guided walkthrough script

1. **Orient (1-2 minutes).** Open Workspace and load or keep the first problem, `x + 5 = 9`. Compare both pans to the displayed equation. Identify the `x` box and the five positive weights on the left, and the nine weights on the right. Notice that the scale is level.
2. **Work visually (3-4 minutes).** Remove one `1` weight from the left pan and one from the right pan. Repeat until the equation is `x = 4`. With controls, select `-1` once under each pan for each pair. Observe that the equation changes with the scale and that applying the same operation preserves balance. Use **Undo** once if you want to inspect how a committed step is reversed.
3. **Use the move builder (3-4 minutes).** Select **Two steps: constant, then divide** (`2x + 3 = 11`). Choose **Subtract**, set the amount to 3, keep **Both sides**, and select **Apply**. The equation should become `2x = 8`. Next choose **Divide**, set the amount to 2, apply to both sides, and reach `x = 4`.
4. **Try symbolic work and fading (4-5 minutes).** Select **Variables on both sides, three steps** (`5x - 3 = 2x + 9`). Use **Write the next line** and check these steps:
   - Add 3 to both sides: `5x = 2x + 12`
   - Subtract 2x from both sides: `3x = 12`
   - Divide both sides by 3: `x = 4`.

   Watch the scaffolding progress indicator. Three consecutive correct symbolic steps trigger a fade by one level. Consider how the experience changes as the scale becomes less prominent.
5. **Preview feedback (optional, 2-3 minutes).** On `2x + 3 = 11`, choose **Write the next line** and submit one example at a time:

   | Next line entered | Feedback category illustrated |
   |---|---|
   | `2x + 3 = 14` | Asymmetric Operation: only the right side changed |
   | `2x = 14` | Sign Error: the constant was moved without reversing its sign |
   | `2x = 7` | Arithmetic Error: the operation is appropriate, but the result is wrong |
   | `3x + 5 = 12` | Invalid Transformation: the new equation is not equivalent |

   These are intentional errors; they are not required to complete the lesson. Select **Restart** before continuing practice.
6. **Reflect (1-2 minutes).** Ask: What does the balance scale help you notice? Why must an operation be applied to both sides? When would you be ready to solve without the visual model?

### Facilitator or peer-review script

Ask the viewer to explain a move before applying it, not just to obtain the answer. Invite them to compare the scale and equation after each operation, describe what feedback means, and notice how much support is visible. Do not treat speed or a single correct answer as proof of mastery. For an asynchronous version, the learner can follow the steps above independently and use the dashboard/export directions in the next section for reflection.

### Fading and re-inflation rules

- The app fades one level after **three consecutive correct symbolic steps**. Steps made on the scale do not count toward this streak.
- It re-inflates support after **two consecutive procedural errors**. Most errors move the learner back one level; an Asymmetric Operation error returns the learner directly to Level 1.
- A mathematically valid but unproductive move, such as adding 5 to both sides when it does not help isolate the variable, counts as neither a success nor an error.
- A teacher can manually set the scaffolding level. Manual overrides are logged but excluded from the automatic fade/re-inflation counts.

These are intentional instructional rules, not user settings viewers need to configure. The detailed implementation notes and constants are described in [README.md](./README.md).

## 3. Learning Assessments

Assessment is deliberately embedded in the Workspace interaction. The current app has no separate quiz screen or built-in pre/post test. The app's checks provide formative evidence during practice; an instructor can add a short transfer check outside the app if a summative score is needed.

### Embedded formative assessment

Each submitted move or typed equation is checked for equivalence to the prior equation. The app records whether the step was valid and productive, and classifies procedural errors. Feedback names the principle that needs attention rather than revealing the solution. Hints are available when learners need a prompt.

The app's five procedural error categories are:

| Category | Typical evidence |
|---|---|
| Asymmetric Operation | A change was applied to one side only. |
| Sign Error | A term was moved across the equals sign without changing its sign; for example, `2x + 3 = 11` to `2x = 14`. |
| Incorrect Division | Only some terms were divided (`2x + 4 = 10` to `x + 4 = 5`), multiplication was used instead of division, division was attempted before isolating the `x` term, or the divisor was zero. |
| Arithmetic Error | The intended operation is appropriate on both sides but the arithmetic is wrong; for example, `2x + 3 = 11` to `2x = 7`. |
| Invalid Transformation | The new equation is not equivalent to the prior one and does not match a more specific error category. |

Feedback identifies the principle that was broken and is not intended to disclose the answer; the README notes that a test guards against hints revealing a direct answer such as `x = n`. An unchanged equation is excluded from attempted-step accuracy. Valid but unproductive steps are also distinct from errors.

Use the following criteria when reviewing an attempt:

| Criterion | Evidence to look for |
|---|---|
| Equivalence | The transformation preserves the solution set; the step applies the same operation to both sides. |
| Productive strategy | The step moves toward isolating the variable; an equivalent but unnecessary move is not counted as a productive success. |
| Procedural understanding | If an error occurs, note its category: Asymmetric Operation, Sign Error, Incorrect Division, Arithmetic Error, or Invalid Transformation. |
| Symbolic independence | The learner completes correct symbolic steps without relying on visual scale moves or frequent hints. |
| Transfer | The learner can solve an equation with a new arrangement of terms, including variables on both sides. |

An optional four-item transfer check can be given on paper or in a separate form after the walkthrough. It is an instructor-provided extension, not a feature currently built into the app:

| Prompt | Expected solution | Scoring |
|---|---|---|
| `x + 5 = 9` | `x = 4` | 1 point |
| `2x + 3 = 11` | `x = 4` | 1 point |
| `3x - 4 = x + 6` | `x = 5` | 1 point |
| `5x - 3 = 2x + 9` | `x = 4` | 1 point |

Score one point for a correct final solution and zero otherwise (0-4 total). For instructional feedback, separately inspect the learner's written steps using the criteria above; do not infer conceptual understanding from the final answer alone.

### Where to see assessment evidence

1. Select **Instructor dashboard** in the top navigation.
2. Review **How learners are solving**, **Error classification**, **Learning trajectory**, **Problem attempts**, and **Recent interaction trace**.
3. The trajectory needs at least two completed problems. The attempts table includes solved status, steps, accuracy, latency, scale dependency, errors, scaffold level, and hints.
4. Select **Export JSON**, **Events CSV**, or **Summary CSV** in the Problem attempts section to save the browser's logged data.

Events are stored in the browser's local storage, so the app can work offline after it has loaded. On the public static site, activity does not automatically upload to an instructor's computer or central server. The dashboard and exports show activity recorded in the current browser. Use the same browser and learner ID to review that browser's activity. Do not select **Clear log** unless you intend to delete that browser's data. Do not enter personally identifying learner information.

The dashboard derives its evidence from event records. The event types are `problem_start`, `step`, `visual_action`, `imbalance`, `hint`, `peek`, `undo`, `reset`, `scaffold_change`, `syntax_error`, and `problem_complete`. A record can include learner/session/attempt/problem IDs, timestamp, active level, input source, operation, `valid`/`productive` status, error and reason, equation before/after, `latencySincePrevMs`, and `latencyFromRenderMs`.

| Metric | Meaning |
|---|---|
| `step_accuracy` | Valid submitted steps divided by attempted steps; an unchanged equation is excluded. |
| `latency_per_step_ms` | Mean time between steps. The first step is measured from problem render; `latencyFromRenderMs` is also stored on each step. |
| `error_classification` | Count of procedural step errors by category. |
| `scaffolding_dependency_score` | Visual steps divided by all steps: `1` means all scale steps, `0` means all symbolic steps. Raw block manipulations are reported separately as `visualManipulations`. |

The dashboard includes KPI tiles, error breakdown, an accuracy-versus-dependency trajectory, an attempts table, and a live interaction trace. Its exports are **JSON**, **Events CSV**, and **Summary CSV**. If a collector is configured, finished attempts can be uploaded and unsynced attempts can be sent with **Sync to server**; this is not enabled for the public static viewer walkthrough.

A hosted Express collector needs persistent disk, such as a VM or a suitable Render/Fly.io service; static and serverless hosts do not retain its telemetry file.

[analytics/analyze.py](./analytics/analyze.py) analyzes app-format JSON/CSV exports or server `.jsonl` logs and can break metrics down by learner, input channel, and the scaffold level active at each step. Use `--out summary.csv` for a flat per-attempt table or `--json` for machine-readable output. To try it on the included example, run `python3 analytics/analyze.py analytics/sample_events.json`; the sample is demo data, not classroom evidence. This analytics script uses Python's standard library. The generated synthetic evaluation dataset described below is separate and must not be mixed with authentic classroom records.

## 4. Learning Evaluation

### Ethics and scope

This evaluation uses **synthetic data only**. Strict school policy and the lack of IRB approval make recruiting or collecting data from Grade 7-8 students inappropriate. No real learners are recruited, observed, or represented in the generated dataset. The synthetic profiles are computational test cases, not participants or stand-ins for actual children.

The purpose is to demonstrate the analysis workflow, exercise the planned measures, and check that statistical code runs. It is **not** an empirical evaluation of learning effectiveness. No conclusions about real students, causal effects, or learning gains can be drawn from the generated p-values.

### Synthetic activity and data

Run the deterministic generator and analysis from the repository root:

```bash
python3 analytics/synthetic_evaluation.py
```

The synthetic analysis script requires SciPy. This is separate from `analytics/analyze.py`, which uses only the Python 3.9+ standard library.

The script uses seed `20261127` and generates 90 artificial learner profiles (30 per condition), each with three simulated problem attempts and six step records per attempt: 1,620 synthetic step records total. The CSV has a `synthetic=true` marker on every row.

The simulated conditions are **Pure Symbolic**, **Static Dual**, and **Adaptive**. All three exist only as generated comparison scenarios in [analytics/synthetic_evaluation.py](./analytics/synthetic_evaluation.py) and its report; the live app does not let reviewers switch among them. Its **Teacher override** changes the scaffolding level, and the problem presets change the equation, not the experimental condition. The deployed experience is the adaptive visual-to-symbolic flow. The generator assigns different error probabilities by scenario, step, and problem, and programs an adaptive fade after the first three step positions. It also generates error categories, scale-dependency scores, scaffold levels, and step latency. These assumptions are constructed inputs, not observed learner behavior.

Files produced by the command:

- [analytics/algebrabridge_telemetry.csv](./analytics/algebrabridge_telemetry.csv) - synthetic step-level data. It includes the columns consumed by the draft [statmodel.py](./statmodel.py).
- [analytics/synthetic_evaluation_report.md](./analytics/synthetic_evaluation_report.md) - generated descriptive statistics and test results.

### Analyses and synthetic results

The reproducible analysis reports condition-level step accuracy, learner-mean error rates with bootstrap confidence intervals, mean scale dependency and latency; a Kruskal-Wallis comparison of learner-level error rates; pairwise Mann-Whitney tests with Holm-adjusted p-values and rank-biserial effects; a paired Wilcoxon comparison of adaptive pre/post simulated fade windows; and a chi-square test of error-category distributions.

The current generated run produced:

| Synthetic condition | Step accuracy | Mean error rate (95% bootstrap CI) | Mean scale dependency |
|---|---:|---:|---:|
| Pure Symbolic | 63.3% | 36.7% (33.0%-40.4%) | 0.00 |
| Static Dual | 69.4% | 30.6% (27.0%-34.3%) | 0.55 |
| Adaptive | 75.9% | 24.1% (20.0%-28.7%) | 0.47 |

The synthetic Kruskal-Wallis test was `H = 14.530, p = 0.00070`. The adaptive simulated pre/post error rates were 27.0% and 21.1% (`p = 0.085` in the paired Wilcoxon test). Pairwise and error-taxonomy results are in the generated report.

These values reflect the generator's intentionally different probabilities; the significant omnibus result is **not evidence** that one real learning condition is better. The simulated adaptive pre/post difference is also programmed, not observed.

### What conclusions can and cannot be drawn

- **Can conclude:** the generator creates the intended dataset shape, the analysis script executes, the data contains expected fields, and the reporting pipeline can produce descriptive and inferential outputs.
- **Cannot conclude:** that AlgebraBridge improves achievement, that adaptive fading is effective for students, that a condition causes fewer errors, that the app is usable for all learners, or that learning persists.
- **For a future human-subject study:** obtain required school permissions and IRB approval before recruiting or collecting any student data. Then replace synthetic records with approved, consented data, use a suitable comparison design and independent pre/post transfer measures, and re-run analysis. That future study is outside the present synthetic-only deliverable.
