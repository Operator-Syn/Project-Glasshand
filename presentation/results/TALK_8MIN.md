# Talk script — 8 minutes, 10 slides

Read this as a script, not a transcript. Each slide gives the point, the lines to say, and one guard.

Structure is checked by `check.py` on the deck and by `ste_check.py` on this file. Vocabulary is not
certified against the ASD-STE100 approved dictionary, which is a paid standard.

---

## Slide 1 — Cover · 40 s

**Point:** name the question and the scope.

**Say:**
> "My study asks one question. Does a request show that the baseline will fail, before the baseline runs?
> I tested this on one thousand and twenty Windows requests. The corpus is the Windows subset of
> ScreenSpot-Pro. It covers seventeen applications. Every request carries a screenshot and an instruction."

**Do not say:** the full paper title aloud. The slide carries it.

---

## Slide 2 — The question · 55 s

**Point:** the score already explains failure, so the request must add something new.

**Say:**
> "The baseline answers a request, or it refuses. Its own score separates those two outcomes. So a new
> feature earns its place only if it beats that score. That is the bar I set. I did not ask whether a
> request looks hard. I asked whether the request carries signal that the score does not already hold.
> The learner stays the same across all arms. Any gain therefore comes from the features, and not from the model."

**Guard:** if asked "why not use a deep model", the answer is on this slide. The learner is fixed.

---

## Slide 3 — Corpus · 55 s

**Point:** one baseline and one corpus. Nothing here is a framework.

**Say:**
> "The baseline reads text with OCR. Then a bilingual matcher aligns the instruction with a candidate box.
> Each candidate gets a score. A fixed threshold turns a low score into a refusal. That threshold is the
> matcher's own default. I did not tune it. The corpus is static screenshots, so nothing depends on a live interface."

**Do not say:** "state of the art". This is one baseline.

---

## Slide 4 — Method · 55 s

**Point:** four feature groups, one learner, one depth.

**Say:**
> "I compared four feature groups. The score alone. The target type alone. The request features. And all
> four together. Every arm uses the same tree, at depth four. That is a cap, and the fitted tree reaches
> it. Folds group by application. One application never sits in training and test at the same time. I also
> ran a bootstrap over applications, with two thousand draws."

**Guard:** depth four is a cap, not a tuned value.

---

## Slide 5 — Measurement · 55 s

**Point:** two targets, so refusals cannot hide in one average.

**Say:**
> "I used two targets. The full target counts all requests. Eighty-one point one percent of them fail.
> The scored target drops the refusals. It keeps seven hundred and fifty-six requests, and seventy-four
> point five percent of them fail. I report a corrected five-fold interval and a bootstrap interval. The
> wider one bounds the claim. That rule is fixed before I look at any result."

**Do not say:** a single accuracy figure. One number hides the refusals.

---

## Slide 6 — Finding 1 · 60 s

**Point:** refusals come from the threshold, not from a model.

**Say:**
> "Two hundred and sixty-four requests are refusals. That is twenty-five point nine percent of all
> requests. It is thirty-one point nine percent of all failures. The highest refused score is zero point
> two nine two. The lowest answered score is zero point three zero zero. The two do not overlap. So a
> lookup finds every refusal, and no model is involved. This is why any failure predictor should drop
> refusals first."

**Guard:** this is also the largest confound in the study. I name it on slide 9.

---

## Slide 7 — Finding 2 · 60 s

**Point:** the target type is the only gain that clears zero.

**Say:**
> "Adding the target type to the score tree raises AUC by zero point one zero one. The corrected interval
> excludes zero. So the gain is real. But the target type is an annotation. It comes from the benchmark,
> and not from the request. The request does not contain it. The type alone gives zero point seven two
> five balanced accuracy, with no continuous feature at all. So the annotation does the work.
> Take one request from the benchmark. The instruction asks for a save button. The screenshot shows an
> icon, and no text. The score is low, because the matcher found little to read. The annotation says the
> target is an icon. The model now knows the low score means something different here. It stops treating
> this request like a failed text match. That is the gain. It comes from the label, and not from the request."

**Do not say:** that the model predicts the target type. It never does.

---

## Slide 8 — Finding 3 · 60 s

**Point:** the request features add nothing measurable.

**Say:**
> "Once the score and the type are in the model, the request features add zero point zero zero one AUC.
> That is essentially nothing. The corrected interval bounds any undetected gain below zero point zero
> two eight. The bootstrap bounds it at zero point zero two two. Both designs keep the same ranking of the
> arms. They differ only at the operating point."

**Guard:** the bound is the claim. Do not say the request features do not matter.

---

## Slide 9 — Limit · 55 s

**Point:** the data support a bound, not an improvement.

**Say:**
> "Before I read any interval, I fixed the equivalence margin at plus or minus zero point zero two. The
> margin is the size of gain I would call meaningful. No request-step metric falls inside that margin. The
> wider interval exceeds it by zero point zero zero eight two. So I report a bound. I do not report an
> improvement. One seed and five folds also leave the correction only partly checked."

**Guard:** if asked about seeds or folds, the answer is on the slide.

---

## Slide 10 — Takeaways · 45 s

**Point:** three results the audience can use.

**Say:**
> "Three results. First, drop refusals first, because the threshold makes them and no prediction is
> involved. Second, the annotation does the work, and the request adds nothing measurable. Third, a second
> baseline is the next test, because it shows whether this structure repeats. Thank you. I can take questions."

---

## Timing

Spoken words counted from the `Say:` blocks. Two paces are shown, because delivery decides whether
the talk fits: 120 words a minute is unhurried, 130 is brisk.

| Slide | Words | At 120 wpm | At 130 wpm | Running (130) |
|---|---|---|---|---|
| 1 Cover | 48 | 24 s | 22 s | 0:22 |
| 2 Question | 77 | 38 s | 36 s | 0:58 |
| 3 Corpus | 56 | 28 s | 26 s | 1:24 |
| 4 Method | 65 | 32 s | 30 s | 1:54 |
| 5 Measurement | 64 | 32 s | 30 s | 2:24 |
| 6 Finding 1 | 71 | 36 s | 33 s | 2:57 |
| 7 Finding 2 | 147 | 74 s | 68 s | 4:05 |
| 8 Finding 3 | 63 | 32 s | 29 s | 4:34 |
| 9 Limit | 71 | 36 s | 33 s | 5:07 |
| 10 Takeaways | 49 | 24 s | 23 s | 5:30 |

**Total: 711 words. 5:56 at an unhurried pace, 5:30 at a brisk one.**
The 8-minute slot leaves 124 seconds at 120 words a minute, which is 2.1 minutes.

Do not fill that gap with padding. Pause after slide 6 and again after slide 9, because those two
carry the finding a listener must not miss. If the room is ahead of you, take the first question
early rather than speaking faster. The talk is designed to finish with margin, not to run to the buzzer.

## If time runs short

Cut in this order. Each cut costs no finding.

1. Slide 4: say the numbers, drop the fold sentence.
2. Slide 3: drop the threshold sentence.
3. Slide 2: drop the last two lines.

Never cut slide 6 or slide 9. Slide 6 carries the first finding. Slide 9 carries the honesty of the study.

## Questions to expect

| Question | Answer |
|---|---|
| Is one baseline enough? | No. It is one baseline, and a second one is the next test. |
| Why not predict the target type? | It comes from the annotation. A deployed system would infer it, and I did not measure that. |
| Is 0.101 AUC a useful gain? | It is real, and it comes from a label, not the request. Treat it as an upper bound. |
| Why only five folds? | Five, grouped by application, on one seed. The correction is unchecked across fold counts. |
| What is the practical result? | Drop refusals before training. They need no model. |
