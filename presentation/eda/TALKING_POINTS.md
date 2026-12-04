# Talking points — EDA deck

Ten slides. Four minutes and thirty seconds. Plan: 269 seconds. Spoken text: about 525 words.

## The four questions

These are the four questions of the assignment. The deck follows them in order.

| Question | Slides | Answer |
|---|---|---|
| Q1. What is in the data? | 2 | 1,020 requests, 14 fields, 17 applications, 6 industry groups, 7 resolutions. |
| Q2. How good is it? | 3 and 4 | The merge is exact. No missing values. Three repairs touch 102 rows. 14 screens repeat. |
| Q3. What patterns does it show? | 5 to 9 | Median area 0.0382%. Text is 4.7 times the area of icons. Applications span 11.8 times. No resolution answer. No text signal. |
| Q4. What does it mean for the next step? | 10 | What the data can answer, what it cannot, what must be cleaned, and which methods fit. |

Slides 3 and 4 both serve Q2: slide 3 checks the merge, slide 4 records the repairs. Slides 5 to 9 are the five patterns inside Q3.

The notebook uses a different set of four. It defines Q1 to Q4 as target size, corpus balance, resolution, and instruction text. Section 8 of the notebook answers those four. They are the pattern questions inside Q3. If the adviser puts the two files side by side, say one sentence, then move on. "The notebook numbers the four pattern questions Q1 to Q4. They sit inside question three."

## The measure

Define this once, on slide 1. Then use the same words on every slide.

**Target area** = the area of the target box, as a percentage of the screen area.

Do not say "the target is small". Say "the target area is small". The target is a box. The area is the measurement.

## How to speak

- Speak in the present tense.
- Say the number first.
- Then say what the number means.
- Then stop.
- Do not read the slide.
- Keep each sentence below 20 words.
- Put one idea in each sentence.
- Pause after each number.

## Time budget

| Slide | Subject | Seconds |
|---|---|---|
| 1 | The measure and the four questions | 32 |
| 2 | Q1: what is in the data | 27 |
| 3 | Q2: the merge | 22 |
| 4 | Q2: the repairs | 26 |
| 5 | Q3: target size | 32 |
| 6 | Q3: icons and text | 22 |
| 7 | Q3: applications | 22 |
| 8 | Q3: resolution | 23 |
| 9 | Q3: instructions | 24 |
| 10 | Q4: the next step | 39 |
| | **Total** | **269** |

---

## Slide 1 — The measure (32 s)

**Point:** The target areas are small. The deck answers four questions.

- Define the measure. Say: "The target area is the target box, as a percentage of the screen."
- Give the number. Say: "The median target area is 0.0382 percent of the screen."
- Give the scope. Say: "The table has 1,020 requests from 17 applications."
- Name the questions. Say: "The report answers four questions."
- List them. Say: "What is in the data? How good is it? What patterns does it show? What does that mean for the next step?"
- Give the boundary. Say: "These numbers describe the task. They do not describe a model."

**Do not say** that the corpus represents all desktop work. It is one benchmark.

---

## Slide 2 — Q1: what is in the data (27 s)

**Point:** One row is one request.

- Name the question. Say: "Question one. What is in the data?"
- Define the row. Say: "One row has a screenshot, an instruction, and the box around the target."
- Give the variables. Say: "The table has 14 fields, 17 applications, and 6 industry groups."
- Give the groups. Say: "Creative has 297 requests. Dev has 45, all from one application."
- List the missing fields. Say: "The release has no outcome label, no confidence score, and no timestamp."

**Do not say** that the groups are comparable. They are not.

---

## Slide 3 — Q2: the merge (22 s)

**Point:** The merged table agrees with the source files.

- Name the question again. Say: "Question two. How good is it?"
- Give the method. Say: "The merge compares 14 fields against 17 raw files."
- Give the result. Say: "All 1,020 rows agree. No field is empty."
- Give the duplicates. Say: "Fourteen pairs of screenshots are byte-identical. They are not independent."

**Do not say** that the data is clean. Say that the merge is exact.

---

## Slide 4 — Q2: the repairs (26 s)

**Point:** Three repairs touch 102 rows. No row is lost.

- Give the count first. Say: "Three repairs touch 102 rows. No row is dropped."
- Repair one. Say: "The release marks 93 MATLAB captures as macOS. The screenshots show a Windows taskbar."
- Repair two. Say: "Eight instructions have extra spaces. We remove them before we count characters."
- Repair three. Say: "One box starts one pixel above the screen edge. We set the value to zero."
- State the rule. Say: "The source file does not change."

**Do not say** that we corrected the dataset. Say that we recorded three repairs.

---

## Slide 5 — Q3: target size (32 s)

**Point:** The target area is heavily skewed. Use the median.

- Name the question. Say: "Question three. What patterns does it show?"
- Give the median. Say: "The median target area is 0.0382 percent of the screen."
- Give the plain size. Say: "On a 1920 by 1080 screen, that is 791 square pixels. A 29 by 29 button is 841."
- Give the range. Say: "The range is 0.0021 to 4.73 percent. That is three orders of magnitude."
- Give the skew. Say: "The mean is 0.0653 percent. Two of three requests are below the mean."
- Give the rule. Say: "Use the median and a rank test."

**Do not say** that the mean is typical. Two of three requests are below it.

---

## Slide 6 — Q3: icons and text (22 s)

**Point:** Text areas are much larger than icon areas.

- Give both medians. Say: "The median icon area is 0.0144 percent. The median text area is 0.0684 percent."
- Give the ratio. Say: "The text area is 4.7 times the icon area."
- Give the check. Say: "The gap holds inside almost every application with both types."
- Give the rule. Say: "Report the two types apart."

**Do not say** that icons fail because they are small. This slide shows target area. It does not test success.

---

## Slide 7 — Q3: applications (22 s)

**Point:** Target area varies across applications.

- Give the spread. Say: "The median area varies 11.8 times across applications."
- Give the ends. Say: "Origin is smallest at 0.0067 percent. MATLAB is largest at 0.0783 percent."
- Give the variance split. Say: "16.9 percent of the variance in log area is between applications. 83.1 percent is within them."
- Give the rule. Say: "Keep application in every model."

**Do not say** that the application causes the size. The type mix inside the application also matters.

---

## Slide 8 — Q3: resolution (23 s)

**Point:** This corpus cannot separate resolution from application.

- Give the structure. Say: "The table has seven resolutions. 15 of 17 applications have one only."
- Give the thin cell. Say: "1920 by 1080 has 19 requests."
- State the limit. Say: "Resolution and application change together. We cannot measure a resolution effect."
- Give the rule. Say: "Report it as a limit, not a feature."

**Do not say** that resolution has no effect. Say that this corpus cannot measure the effect.

---

## Slide 9 — Q3: instructions (24 s)

**Point:** Instruction length does not predict target area.

- Give the median. Say: "The median instruction has 4 words and 20 characters."
- Give the position words. Say: "25 instructions name a position. That is 2.5 percent."
- Give the association. Say: "The rank correlation with target area is minus 0.023. That is close to zero."
- Give the rule. Say: "Do not use length as a proxy for target size."

**Do not say** that the text is useless. Length has no signal. The words can still help a matcher.

---

## Slide 10 — Q4: the next step (39 s)

**Point:** The data sets four limits for the next step.

- Name the question. Say: "Question four. What does it mean for the next step?"
- Answer one. Say: "The data answers size, type, and application."
- Answer two. Say: "It cannot answer resolution. 15 of 17 applications have one resolution."
- Answer three. Say: "It cannot answer accuracy. The release has no outcome label."
- Answer four. Say: "Three repairs touch 102 rows. No row is dropped."
- Give the method. Say: "Use the median and a rank test. Group the validation."
- State the boundary. Say: "These numbers describe the corpus, not a model."
- Name the next step. Say: "The next stage puts a model on the same 1,020 requests."
- Cite the source. Say: "The data is ScreenSpot-Pro, Li and others, 2025, MIT licence."

---

## If someone asks

Not timed. Answer in one or two sentences, then stop.

- **Which slide answers which question?** Slide 2 answers Q1. Slides 3 and 4 answer Q2. Slides 5 to 9 answer Q3. Slide 10 answers Q4.
- **The notebook numbers four questions differently. Is that a conflict?** No. Q1 to Q4 in the notebook are the pattern questions inside Q3. Its section 8 answers them, and its sections 2 to 4 and 9 cover the other three.
- **Why do slides 3 and 4 both answer Q2?** One checks the merge. The other records the repairs. Both measure how good the data is.
- **Why keep the duplicate pairs?** They are real requests. They share one image. We treat them as dependent and group the validation.
- **How many distinct screens are there?** 1,006 distinct screenshots. Fourteen pairs are identical.
- **Why change the 93 macOS labels?** The screenshots show Windows. The paper lists MATLAB as Windows. We record the repair and keep the rows.
- **Why the median?** The skew is 20.3. Two of three requests are below the mean.
- **Can you claim a resolution effect?** No. 15 of 17 applications have one resolution only.
- **Are the p-values corrected?** No. They are nominal. Requests group by application, and 14 screens repeat. Treat the tests as descriptive.
- **Is 2.5 percent of position words a problem?** No. The instructions rarely give the location. The corpus does not test easy targets.
- **What does this prove about a model?** No result yet. It measures the task, not a model.

## Delivery notes

- Do not defend a number that is not on the slide.
- If you run late, merge slides 3 and 4. Say: "The merge is exact, and three repairs touch 102 rows."
- Do not say "distinct contents". "Contents" has no single meaning. Say "screenshots".
- Do not say "4.7 times smaller". Say "4.7 times the area" or "4.7 times larger".
- Say the question number at the start of each question block. The audience needs to know which question you are on.
