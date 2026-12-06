# Semester Week 14 Progress Report

## Completed Work
- Ran the baseline evaluation with the real model on the 20-email evaluation set. On the 17 held-out cases the verdict matched the expected label in 14 (82%): phishing 7/7, legitimate 4/6, suspicious 3/4, with 0 API or format errors. The 3 cases that were seen while tuning the prompt were all correct, but they are reported separately and are not evidence of accuracy. The results and the failure analysis are in `reports/evaluation-results.md` (evaluated prompt version: commit `f0ded24`, one run per case).
- Analyzed the three failures: two routine emails (`l5`, a thesis consultation invitation, and `l6`, an exam schedule notice with a link to the sender's own domain) were flagged as suspicious, and one borderline newsletter (`s3`) was judged legitimate. All seven clear phishing emails were detected.
- Changed the prompt so that prompt-injection attempts are labelled "other" instead of "urgency", and added a test for it (114 tests now pass). On the injection sample the verdict stayed PHISHING (score 95) and the first red flag is now "other" and describes the manipulation attempt (one run).

## Important Commits

All commits were made on 6 Dec 2026.

- Commit hash: 99f1d01
- Description: Record baseline evaluation results and failure analysis
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/99f1d01

- Commit hash: a364c66
- Description: Label prompt-injection attempts as other
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/a364c66

## Current Functionality

The application runs end to end from the command line: input validation, prompt construction, an LLM call with retries, output validation (including the match between verdict and risk score) and a readable report, with clear error messages and exit codes. On the held-out evaluation set the baseline is 14/17 exact and 14/17 for risky versus safe. The test suite has 114 passing tests, all with a mock LLM.

## Problems Encountered

- The boundary between legitimate and suspicious is the weakest area: two routine emails were over-flagged and one borderline email was under-flagged.
- With only 17 held-out cases and one run per case, one case changes the result by about 6 points, and the score for the same email varies between runs. The result is a baseline, not a precise accuracy figure.
- The new prompt rule for injection also shifted another label: the sender domain of the injection sample is now labelled "other" instead of "sender_mismatch". One prompt rule can change other labels.
- The evaluation script rewrites `reports/evaluation-results.md`, so it must not be run again after the analysis has been written, or the analysis is lost.
- My new test failed at first because I had not yet added the new rule to `src/prompts.py`. The test caught the missing change.

## Solutions

- Treated the result as a baseline: recorded the failures, noted that some borderline labels are ambiguous, and did not tune the prompt on the held-out cases. New held-out cases will be added before the prompt is changed again.
- Kept the analysis safe by not re-running the evaluation script after writing it.
- Added the rule to `src/prompts.py`; all 114 tests then passed, and the injection sample was re-checked with the real model.

## What I Learned

- Cases used to tune a prompt and held-out cases must be reported separately, otherwise the accuracy looks better than it is.
- For a security tool the most dangerous error is a missed phishing email. The errors found here were on borderline cases, and two of the three were on the safer side (over-flagging).
- Labels for borderline emails are subjective, so results at that boundary must be read with care.
- Every prompt change has to be re-checked on all samples because it can affect labels that were not the target.

## Next Week

- Add direct tests for `llm_client.py` with a mock client (API error, empty reply, missing key), since it has no direct tests yet.
- Add edge-case tests for the command-line interface and end-to-end failure handling (invalid input, API failure, invalid model output).
- Add new held-out emails (legitimate emails with links to the sender's own domain, and newsletters) and measure the stability of verdicts with `--repeats 3`.
- Update the documentation.
