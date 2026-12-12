---
name: Glasshand Proposal Deck
description: A CRT-phosphor proposal terminal for one OCR grounding baseline and a CART analysis of its failures.
colors:
  void: "#050806"
  panel: "#07100a"
  phosphor: "#8aff5a"
  phosphor-dim: "#4f9b52"
  amber: "#ffb000"
  cream: "#eef3e8"
  body: "#c7d5c9"
  lead: "#d6e2d7"
  muted: "#7f9a86"
  line: "#1f3a29"
  line-strong: "#2f5a3d"
  alert: "#ff5a4d"
  cyan-fringe: "#35e7ff"
  magenta-fringe: "#ff2e88"
typography:
  display:
    fontFamily: "Saira Condensed, Arial, sans-serif"
    fontSize: "clamp(3.1rem, 5.5vw, 5.8rem)"
    fontWeight: 600
    lineHeight: 0.88
    letterSpacing: "-0.02em"
  headline:
    fontFamily: "Saira Condensed, Arial, sans-serif"
    fontSize: "clamp(2.4rem, 4.6vw, 4.6rem)"
    fontWeight: 600
    lineHeight: 0.94
    letterSpacing: "-0.02em"
  body:
    fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "clamp(16px, 1.1vw, 17px)"
    fontWeight: 400
    lineHeight: 1.65
  label:
    fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "10px"
    fontWeight: 500
    lineHeight: 1.5
    letterSpacing: "0.12em"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "40px"
components:
  button-primary:
    backgroundColor: "{colors.void}"
    textColor: "{colors.phosphor}"
    padding: "8px 13px"
  button-primary-hover:
    backgroundColor: "{colors.phosphor}"
    textColor: "{colors.void}"
    padding: "8px 13px"
  panel-terminal:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.body}"
    padding: "16px"
  progress-segment:
    backgroundColor: "{colors.line}"
    textColor: "{colors.phosphor}"
    width: "7px"
    height: "10px"
---

# Design System: Glasshand Proposal Deck

## Overview

**Creative North Star: "The Phosphor Terminal"**

The deck uses a CRT terminal world: near-black glass, phosphor and amber status colors, monospace telemetry, and a system-check panel on the cover. The visual language stays behind the argument. Saira Condensed carries the claims; JetBrains Mono carries the evidence.

Motion is part of the presentation. The cover runs a short system check, the loop carries a moving packet, and the dataset and analysis diagrams scan continuously. The print stylesheet is the static fallback. Reduced motion is not offered by design.

**Key Characteristics:**
- Near-black glass with phosphor green and amber status roles.
- A fixed CRT atmosphere: scanlines, vignette, rolling band, and a ghost `GLASSHAND` wordmark.
- Square, rule-based panels; no rounded cards and no hard offset shadows.
- Display type for the argument; monospace for data, labels, and terminal copy.
- Rows, readouts, and a six-stage pipeline instead of a uniform card grid.
- Ongoing loops: scanline sweep, pipeline signal, moving loop packet, dataset scan, record-format state cycle, evidence-chain pulses, analysis rail, and artifact-chain scan.
- Interactive state: progress segments jump to slides, pipeline nodes select a stage, boot replay reruns the check, and the record `Replay` restarts its state cycle.
- Diagram surfaces: loop, record format, evidence map, analysis order, scope strip, and artifact chain. Each carries a relationship already stated in the slide.
- No reduced-motion path: motion is part of the presentation, not optional chrome.
- Status language: `[ BUILT ]` marks a built stage, `[ DRAFTED ]` the report in progress, and `[ OUT OF SCOPE ]` a stage the study does not build.

## Colors

A two-signal palette on black glass: phosphor for active, built and verified, amber for proposal state and the study's boundary, cream for the argument, and muted green for telemetry.

### Primary
- **Phosphor Green** (#8aff5a): Active state, measured values, verified pipeline stages, links, and the primary button border. It is the deck's one signal color.
- **Phosphor Dim** (#4f9b52): Quiet rules, secondary strokes, and the scrollbar thumb. It supports phosphor without competing with it.

### Secondary
- **Amber** (#ffb000): Proposal state, out-of-scope stages, the study's stop boundary, warnings, and the CART/RQ highlight. It never marks a completed result.

### Neutral
- **Void** (#050806): The screen ground. It is the page and the space behind the glass.
- **Panel** (#07100a): Terminal panels, the system check, and the record window.
- **Cream** (#eef3e8): Headlines, primary labels, and high-emphasis body text.
- **Body** (#c7d5c9): Ordinary prose and descriptions.
- **Lead** (#d6e2d7): Lead paragraphs and the cover supporting sentence.
- **Muted** (#7f9a86): Metadata, field labels, and secondary telemetry.
- **Line** (#1f3a29): The 1px rule that structures rows, panels, and chrome.
- **Line Strong** (#2f5a3d): Button borders and the heavier structural rule.
- **Alert** (#ff5a4d): Reserved for a genuine failure state; the deck currently uses amber for proposal warnings.

### Named Rules
**The Phosphor Rarity Rule.** Phosphor is a state, not a surface. Use it for active, measured, or verified things; let cream and body carry the reading. If phosphor is scattered as decoration, the signal dies.

**The One Screen Rule.** The ghost wordmark, scanlines, rolling band, and vignette are one atmospheric layer. Never add a second competing effect, a neon glow, or a gradient text treatment.

## Typography

**Display Font:** Saira Condensed (with Arial, sans-serif)
**Body Font:** JetBrains Mono (with ui-monospace, SFMono-Regular, Menlo, monospace)
**Label/Mono Font:** JetBrains Mono

**Character:** A condensed technical display face for claims, paired with a terminal mono for evidence. The pairing should feel like a technical report, not a retro game or a generic dark SaaS deck.

### Hierarchy
- **Display** (600, `clamp(3.1rem, 5.5vw, 5.8rem)`, 0.88): The cover headline only. On desktop it is stacked in six short lines; below `900px` it becomes one naturally wrapping sentence block and drops the fixed eleven-character measure.
- **Headline** (600, `clamp(2.4rem, 4.6vw, 4.6rem)`, 0.94): Slide titles. Uppercase, tight, and balanced.
- **Body** (400, `clamp(16px, 1.1vw, 17px)`, 1.65): Prose, descriptions, and the research questions. Keep the measure around 66ch.
- **Label** (500, 11–12px, 0.12em, uppercase): Chrome, field labels, state tags, and panel headers. Never use labels as an eyebrow above a heading.
- **Floor:** Functional labels stay at 11px or larger at 1280×720; diagram SVG labels scale with their panel and are sized to land above that floor on screen.

### Named Rules
**The Data in Mono Rule.** Monospace is for data, labels, code, and terminal copy. It is not a costume for every line of prose; the display face carries the argument.

**The No Eyebrow Rule.** A heading carries its own weight. Course, status, and slide context live in the fixed top bar, not in a small kicker above the heading.

## Layout

The deck is a 16:9 stage with fixed terminal chrome. The top bar holds the project identity, course/proposal label, slide count, and an eleven-button slide navigator. The bottom bar holds previous/next controls and the current section label. The reading area is a centered `1180px` column on a full-bleed CRT ground.

The cover is an asymmetric `1.05fr / .95fr` split: a six-line desktop headline and status block on the left, a system-check panel on the right. Content slides use a small set of structural patterns: full-width rows for diagnosis and analyses, a six-column pipeline for the loop, a four-column readout for dataset counts, a schema table beside method notes, a full-width two-column reasons grid, two-column claims, and a compact reference list. The problem, dataset, questions, supporting-analysis, and scope slides add a second reading surface: the argument stays in rows on the left, while a diagram fills the right or bottom column. At `1100px` the pipeline becomes three columns; at `900px` splits and channels stack and the cover headline becomes one naturally wrapping sentence block; at `600px` the deck becomes a single scrolling column with the chrome reduced and the ghost wordmark removed. A compact-height rule at `800px` tightens the same structure for 1280×720 projection.

## Elevation & Depth

The system is flat glass. There are no drop shadows and no colored halos. Depth comes from the fixed scanline and vignette layers, the 1%–2% panel tint, 1px rules, and the ghost wordmark behind the content. A panel is a window into the same screen, not a floating card.

Motion is the active layer of that glass. The atmospheric sweep stays behind the reading column; component scans stay at low opacity and never move the text line. The vignette breathes, the ghost drifts, and the status lights pulse without adding a competing effect.

### Named Rules
**The Flat Glass Rule.** If an element needs a shadow to separate itself, the rule or spacing is wrong. Fix the structure, not the depth.

**The Presentation Motion Rule.** Motion is part of the argument and the charm. Do not add a `prefers-reduced-motion` kill switch, do not freeze the CRT loops, and do not treat this deck as a general-purpose web interface. Keep the loops slow, low-opacity, and behind or around the reading line; animate opacity, transforms, borders, and background scans rather than layout.

## Shapes

Everything is square. Borders are 1px; panels have no radius. The only clipped form is the CRT power-on transition on the cover. The chip and card silhouettes of a generic tech deck are deliberately absent.

## Components

### Buttons
- **Shape:** Square, 1px `line-strong` border, no radius.
- **Primary:** Transparent ground, phosphor text, `8px 13px` padding.
- **Hover / Focus:** Phosphor fill with void text; focus is a 2px amber outline with a 4px offset.
- **Disabled:** 28% opacity and a not-allowed cursor.

### Progress
- **Style:** Eleven 7×10px buttons. Completed segments are phosphor, the current segment is amber, and future segments are `line`.
- **Behavior:** The top bar count and the segment fill both update on slide change. Each segment is a direct jump target, and the current one carries `aria-current="step"`. A visually hidden progressbar keeps `aria-valuenow` in sync with the visible navigator.
- **Motion:** The current segment breathes; hover lifts the segment and changes it to cream.

### Terminal Panel
- **Shape:** Square, 1px `line` border, `panel` ground, optional inset neutral shadow.
- **Header:** 12px tracked uppercase label with a 1px rule below.
- **Use:** The system check and record schema. Never use it as a generic card for prose.
- **Replay:** The system check's `[ RUN ]` control replays the line sequence; the check bar and signal bars pulse continuously. The initial cover load begins 350ms after paint, as the CRT power-on settles; returning to the cover from another slide restarts it after 40ms, with no added wait.

### Boot Console
- **Placement:** At the bottom of the boot panel, after the boot bar.
- **Behavior:** Optional terminal command line. `help`, `status`, `whoami`, `target`, `run`, and `clear` are supported; Enter executes, and Up/Down recalls history. Output types in character by character.
- **Scope:** A presentation affordance, not a required navigation path. It must never intercept slide keys while the input is focused.

### Pipeline Node
- **Shape:** Square, 1px `line` border, `panel` tint, minimum height 7.6rem.
- **State:** Status lights are neutral until a stage is selected; the selected node adds the phosphor border, tint, and scan. Ground and Verify remain identifiable by their labels, not by a permanent highlight.
- **Interaction:** Each node is a button. On slide 3 the sequence starts at A.01 and advances one card per scan cycle through A.06, then wraps to A.01. Selecting a card manually highlights only that card, sets `aria-pressed`, links its parent boundary group, updates the readout, and restarts the sequence from that card. When the selection moves, a 500 ms thinking beat keeps the hand at the outgoing card with loading dots, then the hand travels for 620 ms, switches to its pressed state as it lands, and the incoming card starts its scan on arrival.
- **Motion:** A signal beam crosses the pipeline row; the status lights blink in sequence; the relay carries the selection between cards.

### Motion
- **Motion thesis:** The screen is always running. The cover system check is the opening sequence; the loop packet, pipeline beam, dataset scan, record-format state cycle, evidence pulses, and analysis rails explain state and reading order without moving layout.
- **Ongoing loops:** Slide sweep, ghost drift, vignette breathe, loop packet, pipeline beam, rail dot, channel scans, dataset scan, coverage shimmer, target pulse, evidence-chain pulses, dashed analysis links, scope marker, and artifact-chain scan.
- **Interactive loops:** Progress segments jump, pipeline nodes select, boot replay restarts the check, the record `Replay` restarts the state cycle, and the boot console types its output.
- **Cover intro timing:** A short black mask holds the first paint. CRT power-on runs first, the copy reveals with it, and the system-check lines stay hidden until the replay begins. Returning to the cover replays the sequence.
- **Budget:** Transform, opacity, border, and background-position on the active slide; the fixed atmosphere stays behind the reading column. No layout animation.
- **Policy:** `prefers-reduced-motion` is intentionally absent. This is a presentation surface; motion is part of the identity and the explanation. The print stylesheet is the static fallback.

### Evidence flow
- **Shape:** Two equal stages joined by arrows; the second stage carries the channel accent. A low-opacity scan crosses the row.
- **Use:** `Request → Target point → Outcome` and `Outcomes → Conditions → CART`. Both stages use the same request-level records.
- **Placement:** Below the two connected stages on the integrated-study slide.

### Evidence Panel
- **Shape:** Square panel beside the single integrated research question.
- **Content:** Two short steps: `01 / Outcome` with `Point-in-box accuracy`, then `02 / Analysis` with `Failure conditions with CART`. A small marker travels down the chain.
- **Rule:** The panel states how the single research question is answered; it does not add a result.

### Data Strip
- **Shape:** Full-width row of 1px cells or chips, separated by rules.
- **Use:** The evidence chain, question basis, analysis order, and the artifact chain. A low-opacity scan crosses the strip.
- **Rule:** Use a strip when the content is a sequence or a set of definitions. Do not use it for generic calls to action.

### Diagrams
- **Loop Map:** Three stages left-to-right (`PERCEIVE` pixels → `GROUND` target → `ACT + VERIFY` state check), a dashed `STOP HERE` marker between Ground and Act, a solid return path, and a moving packet. The panel header reads `Inference loop` and `Pixels only`; the legend reads `AGENT LOOP` and `THIS STUDY STOPS`.
- **Record Format:** A vertical record schema with three labeled fields — `01 / Instruction` natural language, `02 / Screenshot` application window with a scan, cursor, and target bbox, `03 / Target` ground-truth box with a crop — followed by a Windows coverage bar (`1,020 / 1,581`). The panel auto-loops the three states; `Replay` restarts the sequence.
- **Supporting Analyses:** CART in the center; four check nodes (`A / ABLATION`, `B / THRESHOLD`, `C / PAIRED CI`, `D / BOOTSTRAP`, with the roles `ATTRIBUTE`, `FLOOR`, `INFER` and `SENSITIVITY`) around it with dashed check relationships and a three-part legend (`Primary / CART`, `Supporting / A–D`, `Dashed = check`). The dashed lines mean check, never model input.
- **Scope Strip:** A five-step strip from benchmark evidence through failure conditions to live control and autonomy, split by a dashed amber boundary and headed `In scope / out of scope`.
- **Rule:** A diagram must explain a relationship already present in the slide. It may restate a known count or phrase, but it must not introduce a metric, application name, result, or claim. Use 1px strokes, mono labels, phosphor for active/primary, and amber for boundaries and out-of-scope work.

### Rows and Readouts
- **Rows:** A 1px top rule, a display number/letter, a title, a description, and an optional amber state tag. Use rows for diagnosis, method notes, and supporting analyses.
- **Readouts:** Four columns with a large phosphor number and a small uppercase label, split by 1px vertical rules between a 1px top and bottom rule. The first column sits flush on the slide's content axis, aligning with the heading and any table above it; every later column carries the same gutter on both sides of its divider, so no label touches a rule. The gutter is one custom property, `--ro-gutter` (`1.1rem`, `0.9rem` in the compact-height and narrow modes). At `900px` and below the strip folds to two columns and a rule appears between the rows; a folded column that lands on the left edge drops its divider and its gutter. Use for dataset counts, not as a generic hero metric.

### Query
- **Style:** A square panel with an 11px uppercase header and a `>` prompt in phosphor. The long research question stays in body mono.

### Favicon
- **Form:** A 32×32 square CRT screen: 2px phosphor frame, crosshair reticle, amber target pixel, and a one-line boot-status strip. No text.
- **Small-size rule:** The frame, crosshair, and amber center must survive at 16px; the status strip is secondary and may resolve to a thin line.
- **Use:** `favicon.svg`; keep the palette to void, phosphor, amber, and line.

## Do's and Don'ts

### Do:
- **Do** keep phosphor for active/measured/verified/built states and amber for proposal/out-of-scope states.
- **Do** keep the scanline, vignette, and ghost wordmark behind the content, never over it.
- **Do** use 1px rules, rows, and readouts to structure information.
- **Do** keep body copy at 16px or larger and preserve the 66ch measure.
- **Do** label every state with text (`[ BUILT ]`, `[ DRAFTED ]`, `[ OUT OF SCOPE ]`), not color alone.
- **Do** preserve keyboard, swipe, hash, focus, authored motion, and print behavior.
- **Do** keep loops slow and low-opacity; a scan may pass through a component, but it must never move the reading line or change layout.
- **Do** use a diagram when a slide has a structural relationship (loop, record format, evidence chain, analysis order, or scope) and a side column is empty; the diagram must carry the argument, not just fill the frame.
- **Do** sequence the cover intro: black mask, CRT power-on, with the initial system check starting as the power-on settles; returning to the cover restarts the check immediately. The console is optional; slide navigation must never depend on it.

### Don't:
- **Don't** add colored glow shadows, gradient text, rounded cards, or hard offset shadows.
- **Don't** put an eyebrow or kicker above a heading; the top bar owns that context.
- **Don't** use monospace as decoration for prose that is not data or terminal copy.
- **Don't** add a second atmospheric effect or a competing accent color.
- **Don't** add a `prefers-reduced-motion` path or freeze the CRT loops. This deck is a presentation, and the motion is part of its identity.
- **Don't** animate layout properties or move paragraphs; use opacity, transforms, borders, and background scans.
- **Don't** add pointer-following reticles or custom cursor effects. This deck is presented, not browsed.
- **Don't** fill white space with icon cards or decorative illustrations. If the content has no relationship to draw, leave the breathing room.
- **Don't** imply measured results or benchmark performance. The deck is a proposal: it states what was built and what is out of scope, and reports no results.

## Second surface: the EDA report deck

`eda/index.html` is the same world at a different job: a **Read** surface that reports measured findings instead of proposing work. `eda/deck.css` inherits every rule above and adds only the compositions below. It declares no colour, face, or shape of its own; `tokens.css` at the parent directory supplies the palette to both decks.

**Status language.** Phosphor marks a measured or verified value. Dim phosphor (`--phosphor-dim`) marks bulk data in a chart. Amber marks a limit: a confounded factor, a claim the corpus cannot support, or a count that invalidates a comparison. The limit is written into the sentence that would otherwise imply the finding. There is no banner, badge or callout block: the reader meets the constraint as a fact, not as a warning label.

### Reading order
- **Shape:** one column, top to bottom — heading, a one-line note, the number strip, the figure, the caption. Numbers come before the picture, because the numbers are the claim and the chart is the evidence for it.
- **No side column.** The earlier chart-and-sidebar split was retired: it made every finding read as a magazine spread, and it left the figure too small for its own labels.
- **Number strip:** four `dt/dd` cells on a 1px rule, mono values at 1.35rem. Use it for the numbers the chart argues, never as a second copy of the prose.
- **Figure:** full column width, aspect set by the figure itself so nothing is squashed. The 1px scan that travels across it is the slide's component loop.
- **Caption:** sentence case, 11px, muted. It names the sample and the transform, not the conclusion.

### Stage
- **Desktop is a fixed stage.** At 901px and wider the deck shows one slide per viewport, the page never scrolls, and no scrollbar appears. A presentation that scrolls mid-slide is a presentation that lost its place.
- **The chart takes the height the window leaves.** Its cap is `clamp(200px, 100svh - 330px, 330px)` below 680px tall, and 300px between 680 and 800, so a laptop window fits without pushing the caption under the control bar.
- **Below 900px the stage is released.** The page scrolls normally there, because a phone cannot show a full slide and hiding content would be worse than a scrollbar.

### Count rows
- **Shape:** `count · title · statement` on a 1px rule. No state tag: the sentence already says what the row is. The count carries phosphor for a repair of that size, amber when the count is the reason to distrust something.
- **Use:** corpus facts, the three cleaning repairs, and the four closing rules. Not for generic lists.

### Corpus check panel
- **Shape:** the Terminal Panel above, on the cover.
- **Content:** five counted lines over a fill bar, then the merge footer.
- **Replay:** `[ RUN ]` replays the line sequence; returning to the cover restarts it. The lines are the deck's own numbers, so a replay can never show a value the data does not hold.

### Print
Every ink is set explicitly inside `@media print`, including the phosphor and amber roles, so the white sheet never inherits a dark-ground colour. The figure SVGs invert to grayscale.

### Do's and Don'ts for this surface
- **Do** keep one finding per slide, with its chart and its four numbers.
- **Do** put the blocked claim on the slide that would otherwise imply it.
- **Don't** introduce a second accent, a card grid, or an eyebrow above a heading.
- **Don't** restyle the pitch deck to match; both inherit the same system and neither leads it.

---

# Third surface: the results deck

`results/` reports the finished work to the same room the pitch was given to. It is a
different document from the EDA report: the EDA asks whether the data can be trusted,
this wordier one reports what the ablation found. Both live in the same world, and the
chrome now follows the **pitch** deck rather than the EDA page, because this surface is
spoken from a lectern the way the pitch was.

## Design language, and where it comes from

| Layer | Source | Notes |
|---|---|---|
| Colour, faces, spacing, shapes | `../tokens.css` | Declared once. `deck.css` names no colour of its own. |
| Fixed top bar, progress segments, control bar | pitch deck | Same three bands, same 7×10px segments, same amber `//` label. |
| Atmosphere: ghost wordmark, rolling band, scanlines, vignette, edge frame | pitch deck | Ported verbatim, same durations. |
| Entrance: `crtOn` on the cover, `slideIn` elsewhere | pitch deck | The cover powers on; the rest lift into place. |
| Reading order inside a slide | this surface | One statement, then the evidence. No kicker, no numbered rows, no footnote. |

The brand line reads `RESULTS / FEATURE-GROUP ABLATION`, so the top-left corner states
which document is on the screen the way `PROPOSAL / …` does in the pitch.

## Motion inventory

Every loop below is bound to something the slide actually shows. A loop that animates a
claim rather than a surface was removed (see the next section).

| Motion | Duration | What it is bound to | When it restarts |
|---|---|---|---|
| `bootMask` | 0.5 s, once | the page loading | on reload only |
| `crtOn` | 0.55 s | the cover arriving | every time slide 1 is entered, and on `RUN` |
| `slideIn` | 0.42 s | the slide container arriving | every entry |
| `revealIn` | 0.46 s, staggered 0.04–0.34 s | the slide's children, one after another | every entry |
| `readoutIn` | 0.34 s, staggered | the cells of a number strip populating | every entry |
| `counterIn` | 0.3 s | the slide counter ticking over | every navigation |
| `ghostDrift` | 26 s, infinite | the wordmark behind the glass | continuous |
| `vignetteBreathe` | 8 s, infinite | the room's light | continuous |
| `roll` | 9 s, infinite | the CRT atmosphere | continuous |
| `slideSweep` | 7 s, infinite | one phosphor rule crossing the slide | continuous on the active slide |
| `segPulse` | 2.4 s | the current progress segment | continuous |
| `dotPulse` | 3.2 s | the live marker in the top bar | continuous |
| `numberPulse` | 3.4 s | the presented figure breathing | continuous |
| `tickGlow` | 3.6 s, offset | the two marks on the score axis | continuous |
| `statePulse` | 2.8 s | the arm currently being described | while that arm is live |
| `scanRun` | 3.6 s | a reader moving along the score axis | continuous |
| hero count-up | 26 frames, ~0.4 s | the headline number landing | every entry, from zero |
| arm cycle | 1.8 s per arm | which of the four groups is being described | while slide 4 is up, then stops |
| `slideOut` + `slideOutSweep` | 0.18 s | the slide leaving before the next arrives | every navigation |

**Four phases, not one.** An entrance alone reads as a page load: `revealIn`,
`readoutIn` and `counterIn` land the content in sequence; `ghostDrift`,
`vignetteBreathe`, `roll`, `slideSweep`, `numberPulse`, `tickGlow` and `statePulse`
keep the screen alive while the slide holds; `slideOut` plays the outgoing slide off
before the next arrives; and `crtOn` re-enters the cover on demand from the console.
The reference deck for all of it is the pitch deck — same keyframe names, same
durations where the component is the same.

The count-up, the arm cycle and the arm pin hold state. They reset when their slide is
re-entered, so a rehearsed pause lands on the same frame twice.

## Interactivity

The cover carries the same console as the pitch deck: `glasshand>` with typed replies at
16 ms a character and Up/Down history. It is a transcript, not an answer field — the command
is echoed, the reply follows it, and both stay on a screen above the prompt, bottom-aligned so
a new line lands where a terminal would print it. A single reply line detached above the
prompt reads as a label that changed rather than as a terminal, which is what it looked like
before. It answers `help`, `status`, `whoami`, `target`, `bound`, `clear` and `run`, plus two
commands that are not in `help` — `refusals` and `glasshand` — because a deck is a place to
leave something for the person who types. Every reply restates a number already on a slide, so
the console cannot make the deck claim anything the paper does not.

On the arms slide, clicking an arm pins the cycle to it and clicking again releases the
cycle, which is the pitch deck's select-a-stage behaviour carried to the component this
deck actually has.

**Verifying motion needs care, not trust.** Headless `--virtual-time-budget` capture timing is
not reproducible: two different budgets sometimes land on the same rendered frame — measured
once at 0 differing pixels — and sometimes show the motion plainly (1,979 / 2,044 / 3,959
pixels changed across three captures 300 ms apart on the same slide). So a still can
illustrate motion but cannot serve as a pass/fail check, and one identical pair is not
evidence that nothing animated. Verify with computed styles (`animation-name`,
`animation-duration` per element) and by driving state through the DOM — that is how the
counts above were measured, and how the exit beat is checked — then confirm the screen at
least once with a spread of captures.


## What is deliberately absent

- **No typing or terminal typewriter.** The pitch types because it is showing work being
  run. These slides show outcomes that already exist in the paper; a typing loop would
  imply a computation that is not happening.
- **No `[ RUN ]` replay panel.** The pitch's panel replays evidence it can re-derive. Here
  the countable strips are static, because there is nothing to re-run.
- **No animated value bars.** A bar that grows to a score is a claim about magnitude drawn
  as if it were a measurement. The one chart on slide 6 is an axis with two marks and a
  sweep that travels over it without ever moving a value.
- **No pipeline SVG.** There is no pipeline on these slides; the DAG belongs to the pitch.

## Composition: no fixed template

The first build gave every slide the same skeleton — claim top-left, evidence strip, paragraph
under a rule — and it wore out on the third viewing. Consistency belongs to the world (colour,
faces, motion, chrome), never to the arrangement of a slide's parts. Nine content slides now
run six skeletons, and no two consecutive slides share one:

| Slide | Skeleton | Composition |
|---|---|---|
| 02 | `statement` | claim left at display size, reading right on its own edge |
| 03 | `ledger` | numbers as a column of records, prose taking the other half |
| 04 | `field` | the four group names full-bleed and large, reading beneath |
| 05 | `pair` | the two failure rates facing each other across the width |
| 06 | `instrument` | the figure owns the width, the reading sits beside its right end |
| 07 | `offset` | the number hangs off the right edge, the prose keeps the left |
| 08 | `mirror` | evidence left, counts as a ledger right, reading across the bottom |
| 09 | `ledger-right` | the corpus ledger, mirrored |
| 10 | `close` | three staggered lines at display size |

Below 900px every skeleton collapses to one column, and the collapse is part of the design
rather than a failure of it. From 1600px a wide tier widens the stage to 1440 and grows the
display scale, because a 1920 screen deserves a composition rather than a laptop layout
centred with margins.

**One measure rule, stated once.** `.prose` carries a plain `max-width`. An earlier version
reserved the last 25% of the block with `padding-right: calc(100% - 72ch)` so the rule above
the paragraph could span the slide; every variant that set a smaller `max-width` then had its
text crushed to twenty characters, and slide 6 shipped unreadable and overflowing its bar.
The rule now spans the text it belongs to, and the paragraph holds 45–60 characters in every
layout.

## Responsive behaviour

All three decks present at 1280×720 and larger and adapt below it. The stage is locked
above 900px: `html`/`body` do not scroll, the slide fills `100svh`, and the chrome is
translucent. Below 900px the stage is released and phones and tablets scroll the page,
which is allowed there because hidden content is worse than a scrollbar.

Measured, not assumed — every slide of every deck, at 390×844 and 768×1024:

| Deck | Breakpoints | Behaviour below them |
|---|---|---|
| `results/` | 900px, 660px, 600px | page scrolls; number strips stack (3-up at tablet, one labelled row per cell on a phone); the four-arm strip becomes 2×2; below 660px the score axis is replaced by two labelled rows and the sentence "No score falls between these two", because a 585px axis cannot carry two 148px labels without them touching; the ghost wordmark shrinks so it is not clipped mid-word |
| `pitch/` | 900px, 600px | page scrolls; the cover and slide padding clear the fixed bar; the loop and tri SVGs sit in a horizontal scroll surface with an edge fade so their labels stay at authored size |
| `eda/` | 900px, 690px | figures keep their authored width inside a horizontal scroll surface, marked by a phosphor `DRAG →` cue over a 48px edge fade so the cut reads as "continues" rather than "broken"; the `figure` user-agent side margin is reset so the chart does not pay 80px of a 358px column |

**A figure that cannot be read as a figure is not a figure.** The score axis exists to make
"these two scores do not overlap" visible as geometry, and above 660px it does. Below that
its ticks sit 93–150px apart, so the labels detach from the marks and it becomes a bar
with two unexplained sticks; the same two values stated as rows with one sentence of
context carry the claim without the false promise of a scale. The chart in the EDA deck
cannot shrink (its labels would fall to 8px), so it keeps a scroll surface — but the cut
has to be unambiguous, which takes a cue that names the gesture and a fade that shows the
chart continuing underneath it, not a 30px gradient that a bright bar can hide.


The breakpoints are `@media screen and (…)`. An unscoped `@media (max-width:…)` also
matches the print sheet, where the page is 1280px wide, and silently reset measures that
the print block depends on.

**What has to be true at every width.** The document does not overflow horizontally; no
element crosses the viewport edge except inside a deliberate clipping or scroll surface;
and once the real scroll container is driven to its end, the lowest text clears the fixed
control bar. Three of those four are easy to measure wrongly, and this session's first
three attempts all did:

- Chrome clamps a real window to 500px wide, so `--window-size=390` silently measures 500.
  The measurement has to force the frame width itself.
- `getBoundingClientRect().bottom > barTop` is not a defect once the page scrolls: content
  is supposed to pass under a fixed bar. Measure the clearance after scrolling to the end.
- An SVG inside `overflow-x:auto` is supposed to extend past the viewport, and a cover's
  own box reaches the bottom of the screen by design. Measure the lowest *text*, and check
  whether an element sits inside a clipping ancestor before calling it an overflow.
- A deck with `html{scroll-behavior:smooth}` will report `scrollTop === 0` if read
  immediately after assigning it. Force `scroll-behavior:auto` and let a frame pass.

## Print

One slide per 1280×720 page, ten pages. Atmosphere, chrome and controls are removed, every
ink is set explicitly, and the axis drops its sweep so a still page shows only the two marks.
Section breaks are not used: a printed deck is read in order.

## Register: explain it to a friend

The prose explains rather than asserts, and the explanation is what the slide shows. Slide 2
opens on a request for a save button and a screenshot with no words, so the reader meets the
failure before the claim names it. Slide 4 says the tree never gets tested on an app it has
already seen, which is the rule stated as the thing it prevents.

Measured on the built deck: 46 sentences, 521 words, mean 11.3 words a sentence, longest 19
against the validator's 24-word ceiling, and a spread from 2 to 19 — the burstiness that
reading aloud produces. An earlier pass measured 62 sentences at a mean of 7.1, all of them
short and even, and it still read as a machine's output, because the problem was never the
words.

**The shape was the tell.** Every slide was two or three bullet items, each item exactly two
sentences, each item standing alone behind its own rule. That is an outline rendered as
English: nothing subordinates, nothing carries into the next line, and a reader can feel the
list underneath. The fix is one paragraph per slide — three or four sentences joined by
`so`, `which means`, `because` and `that is why` — under a single rule that separates the
claim from its evidence. The rule belongs to the block, so it spans the slide; the measure
belongs to the words, so it stops at 72 characters.

Two consequences worth keeping. A paragraph has to be set larger than a bullet list was,
because a projector reads at distance and the body had been sized as annotation; and
`box-sizing:border-box` means a percentage right padding eats the measure rather than
narrowing the column, which once left the prose at 44 characters on a 1280px slide.


The one thing this register does not license is invented detail. Where the deck shows an
instance it uses `Suppose`, so a reader cannot mistake an illustration for a record in the
corpus.

## What this surface refuses to print

Three things were removed after the first build because they read as the author's notes
rather than as the talk:

- **A kicker over every slide.** `01 // THE QUESTION` at the top repeated the section label
  the control bar already carries, ten times. The statement is enough.
- **Numbered rows.** `01 / 02 / 03` down the left edge turned three sentences into an
  outline a reader could see. The statements stand on their own rules instead.
- **Bullet lists of parallel claims.** Three items behind three rules, each item two even
  sentences, no connective between them. It is the clearest sign of an outline that was
  never spoken, and it survived two passes over the wording: the words were fine, the form
  was not. One paragraph carries the same facts and sounds like a person talking.
- **Footnotes about the deck itself.** `Corpus: … All numbers are printed from the paper`
  told the author where the figures came from. The corpus is named inside the sentence that
  introduces it, on the slide that discusses it, and no slide carries a note about its own
  provenance.

