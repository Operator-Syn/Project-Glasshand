# Vlog script — results

Spoken to camera. Say the gray-free lines out loud; the *italic* lines are for you, not the mic.
Numbers are exact and must not be rounded in speech.

---

## 1 · Cold open — 65s

**ON CAMERA.** Straight to lens. This is one take: the hook, then the context, no cut between them.

**SAY:**
> "I gave a vision model one thousand and twenty real Windows tasks, and it failed most of them.
> That's not the interesting part. The interesting part is that I could tell which ones it would
> fail before it ever ran.
> Quick context, because this is one piece of a bigger project. I'm building a small pipeline for
> GUI agents. The kind of thing that clicks a button for you when you ask it to. And I kept hitting
> the same wall: the agent fails, and nobody can tell me why in advance.
> So this video is the results. One baseline, one dataset, three findings. The numbers go on screen
> as I say them, the limits get their own section, and the code is in the description."

**CUT TO:** the count on screen — 1,020, seventeen applications.

*If the take feels flat, restart after "before it ever ran". That sentence is the hook; the context after it is only there to keep people watching.*

---

## 2 · The question — 45s

**SAY:**
> "Here's what I actually set out to test. The model scores every request. If that score is too
> low, it refuses to answer instead of guessing. So the score already tells me what's going to
> happen. Which means a new signal only matters if it beats the score. And that's a much harder
> bar than 'does this request look hard'.
> I kept the model identical the whole way through, so any improvement has to come from the
> information I feed it. Not from a bigger network."

**CUT TO:** the four feature groups.

---

## 3 · How the baseline works — 40s

**SAY:**
> "The baseline is honest, simple, and a little dumb. It reads the text off the screenshot with
> OCR, then tries to line your instruction up with a box on screen. Each candidate gets a score,
> and a fixed threshold turns a weak score into a refusal. That threshold came with the matcher.
> I didn't tune it, and I'm not going to pretend I did.
> The screenshots don't move, so nothing here depends on timing or a live app."

*Don't say "state of the art". It's one baseline.*

---

## 4 · What I compared — 50s

**SAY:**
> "I trained the same small decision tree on four different inputs. Just the score. Just the
> target type. Just the request on its own. Then all of it together. Same tree, same depth, every
> time. Depth four, which is a cap the tree actually hits, not a number I tuned until it looked
> good.
> I split by application, so no app ever sits in training and testing at once. And because five
> folds on one seed is a thin foundation, I also resampled over applications two thousand times."

**CUT TO:** the split table, if you have it.

---

## 5 · The two targets — 40s

**SAY:**
> "I measured two things, and this matters more than it sounds. One target scores every request,
> and eighty-one point one percent of those fail. The other drops the refusals and keeps seven
> hundred and fifty-six, where seventy-four point five percent fail.
> I'm reporting both because a single accuracy number lets the refusals quietly disappear into the
> average. And I fixed the margin I'd call meaningful before I looked at a single result."

*Never give one accuracy figure. One number hides the refusals.*

---

## 6 · Refusals aren't failures — 55s

**ON CAMERA.** This is the beat people will clip, so take it slow.

**SAY:**
> "Two hundred and sixty-four of those requests were refused outright. Twenty-five point nine
> percent of everything I ran, and thirty-one point nine percent of all the failures.
> Now look at the scores. The highest score that got refused is zero point two nine two. The lowest
> score that got answered is zero point three zero zero. There's a gap between them the width of a
> rounding error.
> So a lookup table finds every refusal. No model, no training, no cleverness. Which is why I
> think anyone measuring this baseline should pull the refusals out before they train anything."

---

## 7 · The one gain that's real — 75s

**SAY:**
> "When I add the target type to the score, the AUC goes up by zero point one zero one. The
> interval doesn't include zero, so that gain is real.
> But look at where it comes from. The target type is a label from the benchmark. It's not in the
> request. The model never sees it at prediction time, and it doesn't figure it out.
> Concrete version. You ask for the save button. The screenshot shows an icon and no text. The
> matcher reads nothing, so the score comes back low, and on any other request a low score means
> 'this is hard'. The label says the target is an icon, and suddenly that low score means something
> different. The model stops treating it like a failed text match.
> The type on its own gets zero point seven two five balanced accuracy. So the annotation is doing
> the work here, not the request."

*Don't say the model predicts the type. It never does.*

---

## 8 · The request adds nothing — 45s

**SAY:**
> "So what does the request itself buy you, once the score and the type are already in? Zero point
> zero zero one AUC. Basically nothing.
> I didn't want to leave it at 'nothing', so I bounded it. The corrected interval puts any hidden
> effect under zero point zero two eight, and the bootstrap puts it under zero point zero two two.
> Both come out in the same order, which is a small mercy."

*The bound is the claim. Don't say request features don't matter.*

---

## 9 · What I'm not claiming — 50s

**SAY:**
> "Before I ran anything, I fixed the margin that would make a gain worth talking about: plus or
> minus zero point zero two. Nothing I measured from the request landed inside it, and the wider
> interval overshoots it by zero point zero zero eight two.
> So I'm reporting a bound. Not an improvement. That's the honest shape of what I have, and it's
> also the least interesting sentence in this video.
> The other soft spot: five folds on one seed means my correction is only partly checked. I'd want
> more seeds before I defended those intervals in a review."

---

## 10 · Close — 40s

**SAY:**
> "So, three things I'm taking away. Refusals come from a threshold, not from the model. Pull them
> out before you train, and half of the confusion goes with them. The only real signal I found was
> a label the request doesn't contain, which is a warning for anyone building request-side features:
> check what's actually in the request first. And the next test is a second baseline, because one
> baseline can't tell me whether this is a property of the task or a quirk of this model.
> That's it. If you want the numbers, they're on screen, and the code and the papers are in the
> description."

---

## Recording notes

- **Pace:** these are written for around 135–145 words a minute, camera pace, which is slower than reading.
- **Numbers:** say them exactly. "Zero point one zero one", not "point one".
- **Pauses:** after take 6, and again before take 9 starts. Those two carry the finding and the honesty.
- **Cut order if it runs long:** take 4 can lose the resampling sentence; take 3 can lose the threshold
  sentence; take 2 can lose the last two sentences. Never cut 6 or 9.
- **On-screen text:** keep it to the numbers already named in each take. No new claims on screen.
