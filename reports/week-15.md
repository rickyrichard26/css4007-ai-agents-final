# Semester Week 15 Progress Report

## Completed Work

- Added direct unit tests for the LLM client (tests/test_llm_client.py, 13 tests) with a fake client: missing API key, timeout and base URL from the environment, model name and temperature handling, API errors becoming LLMError, and empty replies. This code had no direct tests before.
- Added edge-case tests for the command-line interface (tests/test_cli_edge_cases.py, 18 tests): input from stdin, option precedence, broken or wrongly shaped JSON files, non-ASCII text, the --json option, and the exit codes 2, 3 and 4 with errors on stderr.
- Added end-to-end pipeline tests (tests/test_pipeline_end_to_end.py, 20 tests) for situations a reviewer may try: HTML, non-English and emoji emails, a body exactly at the length limit, truncated or prose-wrapped JSON, increasing retry delays, separate retry budgets for API and output failures, and the same cases through the CLI. The test suite grew from 114 to 166 tests; all use a mock LLM.
- Added an --output option to the evaluation script so that a new run never overwrites a report that already contains analysis, with a test.
- Extended the evaluation set from 20 to 30 fictional emails (10 new held-out cases: legitimate emails with links to the sender's own domain, newsletters, and more phishing variants). I read the labels before running the model and did not change them afterwards.
- Ran the evaluation with 3 runs per case (majority verdict) and wrote the analysis in reports/evaluation-repeats.md. On the 27 held-out cases: 23/27 exact match (85%) and 24/27 risky-versus-safe (89%), with 0 errors. All 10 phishing emails were detected in every run, and 23 of 30 cases gave the same verdict in all three runs. Also finished the analysis of the Week 14 baseline in reports/evaluation-results.md.
- Updated the documentation (PHISHGUARD.md: setup, tests per file, evaluation and results, limits), linked it from the README, and documented the provider change (OpenRouter) in the proposal.
- Added the AI assistance disclosure (AI_USAGE.md) and fixed leftover placeholders in the Week 11 report.

## Important Commits

- Commit hash: 48882c2
- Description: Add unit tests for the LLM client (7 Dec 2026, 16:09 +07:00). They use a fake client and cover a missing API key, timeout and base URL from the environment, model name and temperature handling, API errors, and empty replies (13 tests).
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/48882c2
- Commit hash: 26aa269
- Description: Add edge-case tests for the command-line interface (7 Dec 2026, 16:13 +07:00). They cover input from stdin, option precedence, broken or wrongly shaped JSON files, non-ASCII text, the JSON output option, and the exit codes 2, 3 and 4 (18 tests).
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/26aa269
- Commit hash: 6f5dd03
- Description: Add end-to-end pipeline tests for unusual input and failures (7 Dec 2026, 16:16 +07:00). They cover HTML, non-English and emoji bodies, a body exactly at the limit, truncated or prose-wrapped JSON, increasing retry delays, separate retry budgets for API and output failures, and the same situations through the CLI (20 tests).
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/6f5dd03
- Commit hash: 5fb0cd7
- Description: Add --output option to the evaluation script (10 Dec 2026)
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/5fb0cd7
- Commit hash: cc443d0
- Description: Add 10 new held-out emails to the evaluation set (10 Dec 2026)
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/cc443d0
- Commit hash: def033e
- Description: Record week 15 evaluation with repeated runs (10 Dec 2026; the analysis text was added in a later commit)
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/def033e
- Commit hash: 52f5c23
- Description: Add failure analysis to the baseline and repeated-run evaluations (12 Dec 2026, 16:28 +07:00)
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/52f5c23
- Commit hash: c8da474
- Description: Update project documentation and link it from the README (10 Dec 2026)
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/c8da474
- Commit hash: ec60d8a
- Description: Add AI assistance disclosure (12 Dec 2026, 16:29 +07:00)
- Link: https://github.com/rickyrichard26/css4007-ai-agents-final/commit/ec60d8a

## Current Functionality

The application runs end to end from the command line: input validation, prompt construction, an LLM call with retries, output validation (including the match between verdict and score) and a readable report, with clear error messages and exit codes. Failure handling is now covered by tests at three levels (LLM client, CLI and the whole pipeline).

With the real model, the held-out result is 23/27 exact and 24/27 risky-versus-safe. All phishing emails were detected; the errors are on the legitimate/suspicious boundary.

## Problems Encountered

- The results at the legitimate/suspicious boundary are unstable: seven cases changed their verdict between runs, while no phishing email did The model setting (openrouter/free) is a router that can pick a different free model for each call, and I do not log which model answered, so I cannot separate model changes from randomness.
- The failures moved compared with the Week 14 baseline, and the two evaluations used different prompt versions and protocols, so they cannot be compared directly.
- Several of my edits did not take effect at first: after copying new test and script files, the tests showed unrecognized arguments: --output and 165 instead of 166 tests, because one script file had not been updated.
- I accidentally pasted the analysis over the whole baseline report, which removed its tables. I noticed it in git diff --stat before committing and restored the file.
- My first evaluation commit was made before the analysis text was filled in, and a search for placeholders found leftover placeholders in earlier reports and in the AI usage file.

## Solutions

- Reported the instability honestly, kept the prompt unchanged so that the held-out cases stay clean, and listed pinning one model and logging it per call as a possible improvement.
- Compared the two evaluations only with a note about the different protocols.
- Used the failing tests and the file sizes to find the outdated script, updated it and re-ran the tests (166 passed).
- Restored the baseline report with git restore and replaced only the marked line, then checked the diff again.
- Searched all reports for leftover marker text before submission and fixed it, and committed the analysis and the AI usage statement.

## What I Learned

- Failure handling needs tests at several levels: a fake client for the LLM client, fake LLM functions for the pipeline, and the CLI for exit codes and messages (errors on stderr so that JSON output on stdout stays clean).
- Separate retry budgets for API failures and invalid answers, and no retry for a missing API key, give predictable behaviour that can be tested.
- Evaluation results depend on the protocol: majority over several runs, per-run accuracy and stability say different things, and results from different prompt versions or protocols must not be compared as if they were the same.
- Checking git diff --stat before each commit catches accidental overwrites, and a search for leftover placeholders should be done before submission.

## Next Week

- Final submission preparation: complete the final report, check that no secrets are committed, and run the full test suite one last time.
- Rehearse the demo and the explanation of the architecture and the retry logic for the defense on 15 December.
- No new features before the defense.
