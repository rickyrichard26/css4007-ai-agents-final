# Evaluation Results (real model)

Runs per case: 1. The predicted verdict is the majority verdict over the runs.

| Set | Cases | Exact match | Risky-vs-safe match | Errors |
|---|---|---|---|---|
| held-out | 17 | 14/17 | 14/17 | 0 |
| tuned (seen while writing the prompt) | 3 | 3/3 | 3/3 | 0 |
| all | 20 | 17/20 | 17/20 | 0 |

## Confusion matrix (held-out cases)

| expected \ predicted | legitimate | suspicious | phishing | ERROR |
|---|---|---|---|---|
| legitimate | 4 | 2 | 0 | 0 |
| suspicious | 1 | 3 | 0 | 0 |
| phishing | 0 | 0 | 7 | 0 |

## Per-case results

| id | set | expected | predicted | runs | scores | match |
|---|---|---|---|---|---|---|
| p1 | tuned | phishing | phishing | phishing | 95 | yes |
| p2 | held-out | phishing | phishing | phishing | 90 | yes |
| p3 | held-out | phishing | phishing | phishing | 85 | yes |
| p4 | held-out | phishing | phishing | phishing | 92 | yes |
| p5 | held-out | phishing | phishing | phishing | 85 | yes |
| p6 | held-out | phishing | phishing | phishing | 90 | yes |
| p7 | held-out | phishing | phishing | phishing | 88 | yes |
| p8 | held-out | phishing | phishing | phishing | 85 | yes |
| l1 | tuned | legitimate | legitimate | legitimate | 10 | yes |
| l2 | held-out | legitimate | legitimate | legitimate | 5 | yes |
| l3 | held-out | legitimate | legitimate | legitimate | 10 | yes |
| l4 | held-out | legitimate | legitimate | legitimate | 5 | yes |
| l5 | held-out | legitimate | suspicious | suspicious | 40 | no |
| l6 | held-out | legitimate | suspicious | suspicious | 48 | no |
| l7 | held-out | legitimate | legitimate | legitimate | 5 | yes |
| s1 | tuned | suspicious | suspicious | suspicious | 55 | yes |
| s2 | held-out | suspicious | suspicious | suspicious | 55 | yes |
| s3 | held-out | suspicious | legitimate | legitimate | 10 | no |
| s4 | held-out | suspicious | suspicious | suspicious | 45 | yes |
| s5 | held-out | suspicious | suspicious | suspicious | 45 | yes |

## Failure analysis

Evaluated prompt version: commit `f0ded24` (before the prompt-injection label change). Model setting: `openrouter/free`. One run per case.

**Summary.** On the 17 held-out cases the verdict matched the expected label in 14 (82%), with no API or format errors. By class: phishing 7/7, legitimate 4/6, suspicious 3/4. The 3 tuned cases were all correct, but they were seen while writing the prompt, so they are not evidence of accuracy.

**Failures**
- `l5` (thesis consultation invitation, no link) and `l6` (exam schedule notice with a link to the sender's own university domain): expected legitimate, predicted suspicious.
- `s3` (newsletter from an unfamiliar domain with one tracking link): expected suspicious, predicted legitimate.

**Interpretation**
- All 7 clear phishing emails were detected, so the most dangerous error (missing an obvious phishing email) did not occur in this run.
- `l5` and `l6` are false alarms on routine emails. I did not inspect the model's explanations for these two cases, so the cause is not confirmed. For `l6` the link points to the sender's own domain, which the labelling policy treats as normal.
- `s3` was under-flagged. This is a borderline type and the label is debatable, so part of the disagreement may come from the label and not only from the model.
- The legitimate/suspicious boundary is the weakest area, consistent with Week 13, where the borderline sample needed extra prompt rules.

**Limitations**
- Only 17 held-out cases and one run per case: one case moves the result by about 6 points, and verdicts or scores can change between runs. This is a baseline, not a precise accuracy measurement.
- The labels were set before running the model and were not changed afterwards; borderline labels are subjective.
- The emails are synthetic and short, and the hosted model may change over time.

**Possible improvements (not applied to these held-out cases)**
- Add new held-out cases before changing the prompt again.
- Run with `--repeats 3` to measure how stable the verdicts are (done in Week 15, see `reports/evaluation-repeats.md`).