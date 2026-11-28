# Semester Week 13 Progress Report

## Completed Work

- Implemented the analysis pipeline in `src/analyzer.py`: validate input, build the prompt, call the LLM, then validate the output. API failures are retried twice with an increasing delay (1 s, then 2 s), invalid model output is retried once, and a missing API key is not retried because retrying cannot help. The LLM client and the sleep function are parameters so that tests can use a mock.
- Implemented `src/report.py` (readable report) and `src/cli.py` (command-line interface). Errors map to exit codes: 2 invalid input, 3 model or API failure, 4 invalid model output.
- Calibrated the prompt in two steps: first a scoring guide (0-30 legitimate, 31-70 suspicious, 71-100 phishing), then extra rules for borderline emails (a routine notification is "urgency" only with a deadline or pressure; an email that does not ask for credentials, payment or personal data and does not impersonate a brand is "suspicious" at most; every red flag must explain why it is a warning sign).
- Added a consistency check in `src/output_validation.py`: an answer is rejected when the verdict does not match the risk score range, and the pipeline retries once.
- Extended the test suite to 104 passing tests (validation 19, output validation 56, analyzer 20, prompts 3, report and CLI 6). All tests use a mock LLM and need no API key.
- Added `.vscode/` to `.gitignore`.
- Created an evaluation set (`evaluation/eval_set.json`) of 20 fictional emails with a written labelling policy. Three cases were seen while writing the prompt and are marked "tuned"; the other 17 are held-out and reported separately. Added an evaluation script with tests for its logic.

## Important Commits

All commits were made on 24 Nov 2026 (+07:00).

- Commit hash: 9602aad
- Description: Add analysis pipeline with retries and tests
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/9602aad

- Commit hash: 90403a8
- Description: Add report formatting and command-line interface
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/90403a8

- Commit hash: 04d24c5
- Description: Add score guide to the prompt for verdict calibration
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/04d24c5

- Commit hash: 0950597
- Description: Refine prompt rules for borderline emails
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/0950597

- Commit hash: 5a9555f
- Description: Reject answers whose verdict does not match the risk score
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/5a9555f

- Commit hash: fe8520d
- Description: Ignore editor settings
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/fe8520d

- Commit hash: 2c63fa6
- Description: Add evaluation set, labelling policy and evaluation script with tests (29 Nov 2026, 00:41 +07:00)
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/2c63fa6

## Current Functionality

`python -m src.cli --file samples/<name>.json` runs the whole pipeline with the real model and prints a validated report with verdict, risk score, red flags, explanation and recommended action. Invalid input, a missing file and API failures give clear messages and exit codes instead of crashing.

Results on the four sample emails with the real model:

| Sample | Before calibration | After calibration |
|---|---|---|
| phishing | PHISHING 98 | PHISHING 95 |
| legitimate | LEGITIMATE 5 | LEGITIMATE 5 |
| prompt injection | PHISHING 92 | PHISHING 95 |
| suspicious (delivery notice, no data request) | PHISHING 88, then 82 after the score guide | SUSPICIOUS 45 |

## Problems Encountered

- The borderline "suspicious" sample was rated PHISHING even after the score guide, and its red flags only quoted the text without explaining it.
- The score for the same email changes between runs (the phishing sample gave 98, 95, 90 and 95), although the verdict stayed the same.
- After the second prompt change, the prompt injection in the injection sample was labelled "urgency" instead of "other". The verdict stayed correct.
- I wrote the new consistency tests before updating `output_validation.py`, so eight tests failed with "DID NOT RAISE OutputError".
- I ran Git commands in the wrong folder (not a repository) more than once, and VS Code refused to create `prompts.py` because the file already existed.

## Solutions

- Added the extra prompt rules; the suspicious sample then became SUSPICIOUS 45 and the other three samples stayed correct.
- Treated the verdict as the stable output rather than the exact score, and noted that one run per sample is not enough for the final evaluation.
- Updated `output_validation.py` with the verdict and score ranges; all 104 tests then passed.
- Worked from the fork folder only, and overwrote the existing files instead of creating new ones.

## What I Learned

- A valid JSON format is not enough: an answer can have the right shape but contradict itself, so verdict and score must be checked together.
- Prompt changes must be checked on all samples, and the sample used to tune a prompt cannot be used as evidence of accuracy. An independent evaluation set is needed (planned for Week 16).
- The correct label of a borderline email is ambiguous, so ground truth for such cases needs a clear policy.
- Making the LLM client a parameter lets tests simulate API failures and bad output without calling the API.
- The rule "no data request and no brand impersonation means suspicious at most" has a trade-off: it can weaken detection of phishing that relies only on a dangerous link. The recommended action still says not to click.

## Next Week

- Improve end-to-end usability (README, input options) and re-check the borderline cases.
- Fix the labelling of injection attempts (use "other") and test it.
- Extend the evaluation set with emails that were not used to tune the prompt.
- Add more failure-handling tests.