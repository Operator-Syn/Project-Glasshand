# EDA report — spoken script

**Status:** Current. Full core report for the exploratory data analysis. ASD-STE100 style:
short sentences, active voice, present tense, one idea per sentence, no contractions.

**Length:** 2 minutes 55 seconds at a slow pace. The spoken text is 379 words, measured
with the file's own text rather than estimated.

**Structure:** the four questions of the EDA guide, in order.

---

## 1. The measure (15 seconds)

> One row is one grounding request: a screenshot, an instruction, and the correct target
> area. I measure the target area as a percentage of the screen. These numbers describe the
> task, not a model.

## 2. Question 1 — What is in the data? (25 seconds)

> The data contains 1,020 requests from 17 Windows applications in 6 industry groups. The
> table has 14 columns. 622 targets contain text. 398 targets are icons. The data has no
> result label, no capture time, and no annotation quality record.

## 3. Question 2 — How good is the data? (35 seconds)

> I compared all 1,020 rows with the 17 source files. The values agree in all 14 columns.
> There is no empty cell, no duplicate row, and no duplicate identifier.
>
> I made three repairs. They change 102 rows and remove no row. Repair 1: 93 MATLAB
> screenshots have the label "macos" but show Windows. I changed the label. Repair 2: 8
> instructions contain unwanted spaces. I removed them. Repair 3: 1 box starts outside the
> screen. I moved the edge to zero.
>
> 14 pairs of screenshots are the same file. The corpus has 1,006 different images.

## 4. Question 3 — What patterns does the data show? (60 seconds)

> Target size is right-skewed. This means that most targets are small, and a few are large.
> The median area is 0.0382 percent of the screen. The mean is 0.0653 percent. Approximately
> 66 percent of the requests are below the mean.
>
> The cause is geometry. A target cannot be smaller than a clickable element, so the left
> side stops at zero. A target can be as large as the screen, so the right side runs to 4.7
> percent.
>
> Icons have a median of 0.0144 percent. Text has a median of 0.0684 percent. A text target
> is 4.7 times larger, and this occurs in almost all applications.
>
> Resolution is not usable. 15 of 17 applications have one resolution only, so I cannot
> separate resolution from application.
>
> Instruction length does not relate to target size. The median is 4 words, and the rank
> correlation is minus 0.023.

## 5. Question 4 — What does this mean for the next step? (35 seconds)

> The data can answer three questions: size, type, and application. It cannot answer
> resolution. It cannot answer accuracy, because it has no result label.
>
> Therefore I use the median, not the mean. I use rank tests. I keep each application in one
> validation group. I report resolution as a limitation. The next step adds the model result
> to the same 1,020 requests.

---

## Answers to likely questions

Read the question. Then give one answer. Do not add more.

**"Why not use the mean?"**

> The mean is larger than 66 percent of the values. Therefore, the mean does not describe a
> typical request. The median describes a typical request.

**"Is the data bad?"**

> No. The skew is a property of target size, not an error in the data. It changes the
> statistic that we must report.

**"Can you claim a resolution effect?"**

> No. 15 of 17 applications have one resolution only. Resolution and application change
> together in this corpus.

**"Why keep the 14 duplicate images?"**

> The requests are different. The images are the same. The analysis keeps the requests and
> groups the validation by application.

**"Are the results significant?"**

> The correlations are nominal. The requests are not independent, because many share one
> screen. Therefore, the analysis reports effect size and does not rely on the p-value.

**"Is the group balance even?"**

> No. Creative has 297 requests and Dev has 45. All 45 Dev requests come from one
> application. Therefore, the analysis does not report a group average.

**"Does target size differ between applications?"**

> Yes. The largest median is 11.8 times the smallest median. 16.9 percent of the log-area
> variation is between applications.

**"Did you make the annotations?"**

> No. The benchmark supplies one target box for each request. The outcome labels come from
> code, not from a person.

---

## Source of each number

| Number | Value | Where it comes from |
|---|---|---|
| Requests | 1,020 | `data/screenspot_pro_windows/grounding_requests.csv` |
| Columns | 14 | same |
| Applications, groups | 17, 6 | same |
| Target type split | 622 text, 398 icon | same |
| Median target area | 0.0382% | same |
| Mean target area | 0.0653% | same |
| Requests below the mean | 66.5% | same |
| Skewness | 20.35 (0.07 after log) | same |
| Largest target | 4.73% | same |
| Icon / text median | 0.0144% / 0.0684% | same |
| Application spread | 11.77× | same |
| Between-application variance | 16.9% | same |
| Repaired rows | 102 (93 + 8 + 1) | `notebooks/eda_modules/eda_features.py` cleaning log |
| Duplicate images | 14 pairs, 1,006 distinct | SHA-256 over `images/` |
| Single-resolution applications | 15 of 17 | same |
| Instruction median | 4 words, 20 characters | same |
| Position instructions | 25 (2.5%) | `eda_analysis.position_usage` |
| Rank correlation | −0.023 (word count) | same |

Reproduce the size numbers:

```bash
uv run --frozen python -c "import pandas as pd; d=pd.read_csv('data/screenspot_pro_windows/grounding_requests.csv'); a=((d.bbox_x2-d.bbox_x1)*(d.bbox_y2-d.bbox_y1))/(d.img_size_w*d.img_size_h)*100; print(round(a.median(),4), round(a.mean(),4), round((a<a.mean()).mean()*100,1), round(a.skew(),2), round(a.max(),2))"
```

The command prints `0.0382 0.0653 66.5 20.35 4.73`.

## Delivery notes

- Say the number. Then stop. Do not explain the table.
- Pause after each question. The room needs time to write.
- If time is short, remove the resolution paragraph. Keep the skew and the icon/text
  difference.
- Do not apologize for the missing resolution analysis. It is a boundary, not a gap.

## Related

- [EDA in under three minutes](TALKING_POINTS_3MIN.md) — conversational version
- [EDA talking points](TALKING_POINTS.md) — long version
- [EDA notebook](../../notebooks/EDA_Beira_John-Ronan.ipynb) — the evidence
