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

REPLACE_WITH_YOUR_ANALYSIS (which held-out cases failed, why, and what you would change).
