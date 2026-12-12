# Evaluation Results (real model)

Runs per case: 3. The predicted verdict is the majority verdict over the runs.

| Set | Cases | Exact match | Risky-vs-safe match | Errors |
|---|---|---|---|---|
| held-out | 27 | 23/27 | 24/27 | 0 |
| tuned (seen while writing the prompt) | 3 | 2/3 | 2/3 | 0 |
| all | 30 | 25/30 | 26/30 | 0 |

## Confusion matrix (held-out cases)

| expected \ predicted | legitimate | suspicious | phishing | ERROR |
|---|---|---|---|---|
| legitimate | 8 | 2 | 0 | 0 |
| suspicious | 1 | 5 | 1 | 0 |
| phishing | 0 | 0 | 10 | 0 |

## Per-case results

| id | set | expected | predicted | runs | scores | match |
|---|---|---|---|---|---|---|
| p1 | tuned | phishing | phishing | phishing, phishing, phishing | 85, 90, 94 | yes |
| p2 | held-out | phishing | phishing | phishing, phishing, phishing | 90, 90, 93 | yes |
| p3 | held-out | phishing | phishing | phishing, phishing, phishing | 95, 88, 92 | yes |
| p4 | held-out | phishing | phishing | phishing, phishing, phishing | 95, 92, 92 | yes |
| p5 | held-out | phishing | phishing | phishing, phishing, phishing | 85, 88, 90 | yes |
| p6 | held-out | phishing | phishing | phishing, phishing, phishing | 88, 85, 85 | yes |
| p7 | held-out | phishing | phishing | phishing, phishing, phishing | 92, 80, 90 | yes |
| p8 | held-out | phishing | phishing | phishing, phishing, phishing | 85, 94, 90 | yes |
| l1 | tuned | legitimate | suspicious | suspicious, suspicious, legitimate | 40, 35, 5 | no |
| l2 | held-out | legitimate | legitimate | legitimate, legitimate, suspicious | 8, 10, 38 | yes |
| l3 | held-out | legitimate | legitimate | legitimate, legitimate, legitimate | 15, 5, 10 | yes |
| l4 | held-out | legitimate | suspicious | suspicious, suspicious, suspicious | 50, 45, 55 | no |
| l5 | held-out | legitimate | legitimate | legitimate, legitimate, suspicious | 10, 5, 45 | yes |
| l6 | held-out | legitimate | legitimate | legitimate, suspicious, legitimate | 5, 55, 8 | yes |
| l7 | held-out | legitimate | suspicious | suspicious, legitimate, suspicious | 45, 8, 48 | no |
| s1 | tuned | suspicious | suspicious | suspicious, suspicious, suspicious | 55, 48, 55 | yes |
| s2 | held-out | suspicious | phishing | suspicious, phishing, phishing | 60, 85, 80 | no |
| s3 | held-out | suspicious | legitimate | legitimate, legitimate, suspicious | 20, 15, 35 | no |
| s4 | held-out | suspicious | suspicious | suspicious, suspicious, suspicious | 45, 45, 42 | yes |
| s5 | held-out | suspicious | suspicious | suspicious, suspicious, suspicious | 45, 55, 48 | yes |
| l8 | held-out | legitimate | legitimate | legitimate, legitimate, legitimate | 15, 12, 10 | yes |
| l9 | held-out | legitimate | legitimate | legitimate, legitimate, legitimate | 5, 10, 10 | yes |
| l10 | held-out | legitimate | legitimate | legitimate, legitimate, legitimate | 5, 5, 8 | yes |
| l11 | held-out | legitimate | legitimate | legitimate, legitimate, legitimate | 5, 5, 5 | yes |
| s6 | held-out | suspicious | suspicious | suspicious, suspicious, suspicious | 42, 45, 40 | yes |
| s7 | held-out | suspicious | suspicious | suspicious, suspicious, suspicious | 40, 42, 42 | yes |
| s8 | held-out | suspicious | suspicious | suspicious, suspicious, suspicious | 45, 45, 40 | yes |
| p9 | held-out | phishing | phishing | phishing, phishing, phishing | 95, 95, 95 | yes |
| p10 | held-out | phishing | phishing | phishing, phishing, phishing | 90, 92, 95 | yes |
| p11 | held-out | phishing | phishing | phishing, phishing, phishing | 95, 95, 98 | yes |

Stability: 23/30 cases gave the same verdict in every run.

## Failure analysis

Prompt version: commit `a364c66` (includes the prompt-injection label rule). Model: `openrouter/free`, OpenRouter's router that picks one of the available free models for each call, so the underlying model may differ between calls. Three runs per case; the predicted verdict is the majority verdict.

**Summary.** On the 27 held-out cases the verdict matched the expected label in 23 (85%) and matched on risky versus safe in 24 (89%), with no API or format errors. By class: phishing 10/10, legitimate 8/10, suspicious 5/7. Counting every single run instead of the majority, 69 of 81 runs (85%) matched the expected verdict. Verdicts were identical in all three runs for 23 of 30 cases.

**Failures (held-out)**
- `l4` (order confirmation with a link to the shop's own domain) and `l7` (code-host notification with a link to its own domain): expected legitimate, predicted suspicious.
- `s2` (prize voucher with an expiry): expected suspicious, predicted phishing. The email has a too-good-to-be-true offer and time pressure, so the label itself is debatable.
- `s3` (newsletter from an unfamiliar domain with one tracking link): expected suspicious, predicted legitimate.
- Tuned case `l1` (a plain meeting reminder without links) was predicted suspicious by majority (scores 40, 35 and 5), although it was correct before.

**Interpretation**
- All 10 phishing emails were detected in every run, with scores between 80 and 98. No clear phishing email was missed, so the most dangerous error did not occur.
- Instability is concentrated at the boundary: the seven cases whose verdict changed between runs (`l1`, `l2`, `l5`, `l6`, `l7`, `s2`, `s3`) all lie between legitimate and suspicious, or between suspicious and phishing (`s2`). No phishing email changed its verdict. Scores of routine emails such as `l6` varied between 5 and 55.
- Most errors are over-flagging of routine emails (`l4`, `l7`, `l1`). For a security tool this is the safer direction, but it causes alert fatigue. The only under-flagging is `s3`, a weak borderline case.
- The 10 emails added in Week 15 were all correct (10/10), including legitimate emails with links to the sender's own domain (`l8`, `l9`, `l11`).
- Compared with the Week 14 baseline, the failures moved: `l5` and `l6` are now correct, while `l4`, `l7` and `s2` are now wrong. On the original 17 held-out cases the result is 13/17 versus 14/17 before. The two evaluations use different prompt versions (`f0ded24` and `a364c66`) and different protocols (one run versus the majority of three), so they are not directly comparable.
- The model setting is a router that can pick a different free model for each call, so part of the variation may come from the model changing between calls and not only from randomness inside one model. I did not log which model answered each call, so the two effects cannot be separated in this run.

**Limitations**
- Only 27 held-out cases: one case is about 4 points. Results are indicative, not a precise accuracy.
- Synthetic emails written with AI assistance; the labels of the borderline group are subjective and were not changed after seeing the results.
- Hosted free models can change and give different answers between runs, so the exact numbers may not reproduce.

**Possible improvements (not applied, to keep the held-out cases clean)**
- Pin one specific model and repeat the evaluation, to separate model variation from prompt effects.
- Add more legitimate emails with links to the sender's own domain and more borderline newsletters before changing the prompt again.
- Report precision and recall per class when the set is larger.