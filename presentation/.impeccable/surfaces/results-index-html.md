---
version: 1
slug: "results-index-html"
primary_target: "results/index.html"
related_targets: []
---

# Results deck — surface brief

Mode: Persuade, with a report's honesty. The room decides whether the finished work is
credible; the deck argues, but it argues only what the intervals support.

Audience and job: the CSC 172 instructor and classmates, at the end of the project rather
than the start. They have the paper available and eight minutes of attention. They need
three answers in order: what was asked, what was found, and what the data do not permit
saying. The deck answers in that order, and slide 9 exists so the third answer cannot be
skipped.

Proof and content: the feature-group ablation reported in `tex/paper/content/`, built on
the ScreenSpot-Pro Windows subset (Li et al., 2025): 1,020 requests, 17 applications,
756 answered, 264 refusals. Three results carry the deck — refusals are a threshold
lookup with no overlap between 0.292 and 0.300; the target type adds +0.101 AUC and
clears zero; the request features add +0.001 with both bounds under 0.03. Ten slides:
cover, question, corpus, method, measurement, three findings, limit, takeaways. Every
number on a slide is printed from the paper; `results/check.py` fails the build if one is
missing, if a visible sentence runs past twenty words, or if a local reference does not
resolve.

Constraints: static HTML/CSS/JS, no build step, published at `/results/`. Shares
`../tokens.css` and `../favicon.svg` with the other two decks and declares no colour of
its own. Wording follows ASD-STE100 in the spoken script and in the slide prose, with the
limits of what is measurable stated plainly: the talk script measures 233 sentences with
0 violations at the 20-word limit; the slide prose measures 64 sentences, longest 16 words,
0 semicolons, 0 contractions. The ASD-STE100 Issue 9 dictionary is a paid standard and is
not checked, so the vocabulary follows the common approved set and is not a certified
dictionary pass. Slide titles are assertions, not instructions, so the procedural rules
(one instruction per sentence, imperative mood) do not apply to them.

## Direction contract

THESIS: this deck is the same instrument the pitch ran on, now printing results. It
refuses the EDA page's calm single column as chrome and keeps only the part of it that
matters here — one statement, then the evidence — while the frame around it is the
lectern's: fixed bands, phosphor segments, and a CRT that is visibly powered on. It
carries no kicker, no numbered rows and no note about its own provenance.

OWN-WORLD: the CRT-phosphor terminal recorded in `presentation/DESIGN.md`. This surface
adds no colour, no face and no shape. It inherits the pitch deck's chrome and atmosphere
verbatim — boot mask, ghost `RESULTS` wordmark, rolling band, scanlines, vignette, edge
frame, 7×10px progress segments, amber `//` label, `crtOn` cover, `slideIn` entrance —
and contributes two components of its own: a score axis that marks two real values and
names the gap between them, and a four-cell arm strip that highlights the group being
described.

STORY: the room sees 1,020 requests, learns that 264 refusals are decided by a threshold
and not by a model, watches the one honest gain get attributed to an annotation rather
than to the request, sees the request features bounded below three hundredths, and leaves
knowing that the last slide is a bound rather than an improvement.

FIRST VIEWPORT: the CRT powers on behind a ghost `RESULTS` wordmark. `CSC 172 // FINAL
PROJECT` sits above a three-line display headline — *What predicts the failure of a
text-anchored GUI grounding baseline?* — over one sentence naming the corpus and the
question, a `RESULTS REPORTED` chip, and the presenter line. The control bar reads
`// COVER`.

FORM: seed: none (pinned). The user pinned the world by naming the sibling deck —
"it doesnt look consistent as the first ppt (not the EDA)" — so this surface inherits the
pitch deck's motion and chrome rather than deriving a new identity. Where the two decks
diverge, the reason is the job: the pitch shows work being run, so it types and replays;
the results show outcomes, so they count up once and hold.

FINISH: unreviewed and undocumented is unfinished. This build ends with a rendered
verdict at 1280×720, the print sheet checked page by page, `results/check.py` passing, and
DESIGN.md carrying the motion inventory and the list of what this surface deliberately
does not animate.
