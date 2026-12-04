# Talking points — EDA in under three minutes

Ten slides, same deck. Spoken text: **339 words**. At 140 words per minute that is
**145 seconds**; with the pauses after numbers, about **155 seconds**. The four
questions are the assignment's four, in the order the EDA guide asks them.

## Time budget

| Slide | Subject | Words | Seconds at 140 wpm |
|---|---|---|---|
| 1 | The measure | 41 | 18 |
| 2 | Q1: what is in the data | 48 | 21 |
| 3 + 4 | Q2: how good is it | 72 | 31 |
| 5–9 | Q3: what patterns it shows | 106 | 46 |
| 10 | Q4: what it means | 71 | 31 |
| | **Total** | **339** | **145** |

Measured from the script text, not estimated per slide. The 4:30 version runs 525
words; this is the same argument at 64% of the words.

## What to cut from the 4:30 version

- Merge slides 3 and 4 into one breath. Keep the exact merge and the 102 repaired rows; drop the repair-by-repair detail.
- Slide 5: keep the median, skew, and the median rule. Drop the 791 px² comparison and the "two of three below the mean" line.
- Slide 7: keep the 11.8x spread and the 16.9% variance figure. Drop the Origin/MATLAB endpoints unless asked.
- Slide 9: keep the 4-word median and the −0.023 correlation. Drop the 20-character and repeated-string details.
- Slide 10: keep four answers and the method rule. Drop the licence line into the citation at the end, spoken once.

If you are still running long, cut slide 6 (icons vs text) to one sentence: "Text targets are 4.7 times the icon area." That buys 15 seconds.

---

## Slide 1 — The measure (18 s)

One row is one grounding request: a screenshot, an instruction, and the box around the target. I measure target area — the box as a percentage of the screen. The median is 0.0382 percent. These numbers describe the task, not a model.

## Slide 2 — Q1: what is in the data (21 s)

Question one. What is in the data? 1,020 requests, 17 applications, six industry groups, fourteen fields. Sixty-one percent of targets are text; thirty-nine percent are icons. The release has no outcome label and no capture timestamp. Creative carries 297 requests; Dev has 45, all from one application.

## Slides 3 and 4 — Q2: how good is it (31 s)

Question two. How good is it? I compared all 1,020 merged rows against the 17 raw annotation files. Every field matches. No missing values, no duplicate rows or ids. Three repairs touch 102 rows and drop none: 93 MATLAB captures are labelled macOS but show a Windows taskbar, eight instructions have stray spaces, one box starts one pixel off-screen. Fourteen pairs of screenshots are byte-identical — real requests, but not independent observations.

## Slides 5 to 9 — Q3: what patterns it shows (46 s)

Question three. What patterns does it show? Target area is heavily skewed — 20.3 — so I use the median. Icons have a median of 0.0144 percent; text, 0.0684. Text targets are 4.7 times the icon area, and that gap holds inside almost every application with both types. Application medians span 11.8 times, and 16.9 percent of the variance in log area sits between applications. Resolution is a dead end: fifteen of seventeen applications were captured at one resolution, so this corpus cannot separate resolution from application. Instruction word count carries no signal — median four words, rank correlation minus 0.023, and only 2.5 percent of instructions name a position.

## Slide 10 — Q4: what it means (31 s)

Question four. What does it mean for the next step? The data can answer size, target type, and application. It cannot answer resolution, and it cannot answer accuracy, because there are no outcomes. So the next stage uses medians and rank tests, groups validation by application, and reports resolution as a limitation. The same 1,020 requests then take a model. The source is ScreenSpot-Pro, Li and others, 2025, MIT licence.

---

## If someone asks

One or two sentences, then stop.

- **Why the median?** Skew is 20.3. Two of three requests fall below the mean.
- **Can you claim a resolution effect?** No. Fifteen of 17 applications have one resolution only.
- **Are the p-values corrected?** No, nominal. Requests cluster by application, and 14 screens repeat.
- **Why keep the duplicate pairs?** They are separate requests on one image. We treat them as dependent.
- **What does this prove about a model?** Nothing yet. It measures the corpus, not a model.
- **How many distinct screens?** 1,006 distinct file contents from 1,020 requests.
