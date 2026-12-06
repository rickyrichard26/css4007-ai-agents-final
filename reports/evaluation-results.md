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

REPLACE_WITH_YOUR_ANALYSIS (which held-out cases failed, why, and what you would change).
