# Final Report

## Fork URL and Final Commit Hash

- Fork: https://github.com/rickyrichard26/css4007-ai-agents-final
- Instructor repository: https://github.com/ardakshalkar/css4007-ai-agents-final
- Final commit hash: `3e6fa12d72ffc10c59903ba029d475777a51dce4 `

## Demonstrated Level and Functionality

**Level D: PhishGuard, an LLM-powered phishing email analyzer.**

The user gives an email (sender, subject, body) on the command line. The application sends it to an LLM and prints a validated, structured assessment: a verdict (`legitimate`, `suspicious` or `phishing`), a risk score from 0 to 100, red flags with explanations, a plain-language summary and a recommended action.

The project topic and level changed during Week 10: the first proposal (ForensiAgent, level A, 2 Nov 2026) was replaced by PhishGuard at level D on 10 Nov 2026. The reasons are documented in `reports/week-10.md`.

Model and provider: openrouter/free, through an OpenAI-compatible API (OpenRouter). The provider was changed from OpenAI after the first API key ran out of credits; only configuration values changed, not code.This is OpenRouter's free-model router, so the underlying model can differ between calls.

How the D-level requirements are met:

| D-level requirement | Where |
|---|---|
| Integrate a real LLM through an API | `src/llm_client.py` |
| Accept user input | `src/cli.py` (`--file`, `--sender`, `--subject`, `--body`, stdin) |
| Construct appropriate prompts | `src/prompts.py` |
| Generate meaningful outputs | `src/report.py` (readable report), `--json` (raw result) |
| Structured output | JSON schema in the system prompt |
| Validate generated output | `src/output_validation.py` |
| Handle invalid user input | `src/validation.py` |
| Handle API or model failures | `src/analyzer.py` (retries), `src/cli.py` (exit codes) |
| At least five tests | 166 tests in `tests/` |
| Document and demonstrate | `PHISHGUARD.md`, weekly reports, live demo |

## Setup and Execution

Requires Python 3.10 or later.

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1         
pip install -r requirements.txt
copy .env.example .env             
```

Put the API key in `.env` (`OPENAI_API_KEY`), and set `OPENAI_BASE_URL` and `MODEL_NAME` for the provider. `.env` is ignored by Git and no key is committed.

Run:

```bash
python -m src.cli --file samples/phishing.json
python -m src.cli --file samples/legitimate.json
python -m src.cli --file samples/suspicious.json
python -m src.cli --file samples/prompt_injection.json
python -m src.cli --sender a@b.com --subject "Hi" --body "Meeting at 3 PM" --json
```

Exit codes: 0 success, 2 invalid input, 3 model or API failure, 4 invalid model output.

Test (no API key needed, a mock LLM is used):

```bash
python -m pytest -v
```

Evaluate with the real model:

```bash
python -m evaluation.run_eval --repeats 3 --output reports/evaluation-repeats.md
```

## Architecture and Decisions

```text
Input -> validate_input -> build_prompt -> LLM API (retry on failure)
      -> parse_and_validate (retry once) -> format_report -> Output
```

| Module | Role |
|---|---|
| `src/validation.py` | Rejects empty, oversized or non-text input before any model call |
| `src/prompts.py` | System prompt with schema, scoring guide and rules; the email goes in the user message |
| `src/llm_client.py` | OpenAI-compatible client with timeout; API errors become `LLMError` |
| `src/output_validation.py` | Parses JSON and checks every field and the match between verdict and score |
| `src/analyzer.py` | Runs the pipeline and the retries |
| `src/report.py`, `src/cli.py` | Readable report, command-line interface and exit codes |

Main decisions:

- **Validate input before the LLM call.** It saves cost and avoids sending unusable data. An over-long body is rejected, not truncated, so no part of the email is silently ignored.
- **Do not trust the model's output.** The answer is checked field by field. A verdict that does not match the score range (for example "legitimate" with score 95) is rejected, because valid JSON can still contradict itself.
- **Two separate retry budgets.** An API failure is retried twice (delays of 1 and 2 seconds); an invalid answer is retried once. A missing API key is not retried because retrying cannot help.
- **Treat the email as untrusted data.** The system prompt says so and the email text is only placed in the user message, so hidden instructions in an email (prompt injection) are not followed.
- **Dependency injection.** The LLM function and the sleep function are parameters, so tests simulate failures without a real API and run fast.
- **Calibrated prompt.** A scoring guide (0-30, 31-70, 71-100) and extra rules for borderline emails were added after a borderline sample was rated too high; prompt injection attempts are labelled "other".
- **Honest evaluation.** Cases seen while tuning the prompt are marked "tuned" and reported separately from held-out cases.
- **Errors go to stderr** and use distinct exit codes, so `--json` output can be piped without mixing in messages.

## Evaluation Results and Limitations

**Tests.** 166 automated tests, all with a mock LLM: input validation 19, output validation 56, analyzer 20, prompts 4, report and CLI 6, LLM client 13, CLI edge cases 18, end-to-end pipeline 20, evaluation script 10.

**Baseline evaluation with the real model** (20 emails, one run per case, prompt of commit `f0ded24`): on the 17 held-out cases the verdict matched the expected label in 14 (82%): phishing 7/7, legitimate 4/6, suspicious 3/4, with no API or format errors. Failures: `l5` and `l6` (routine emails flagged as suspicious) and `s3` (a borderline newsletter judged legitimate). Full table and analysis: `reports/evaluation-results.md`.

**Extended evaluation** (30 emails, 27 held-out, 3 runs per case): held-out exact 23/27, risky-vs-safe 24/27, errors 0, identical verdicts in all three runs for 23/30 cases.

**Limitations**

- Small, synthetic evaluation set: a single case moves the result by several percentage points, so the numbers are indicative, not precise accuracy.
- Labels for borderline emails are subjective; the *suspicious* group is the least certain.
- The model judges the text only. It does not open links or check whether a domain exists, so the verdict is an assessment, not proof.
- Scores for the same email vary between runs; the verdict is more stable than the exact number.
- A free hosted model can change over time and has usage limits.
- JSON wrapped in extra prose is rejected and retried; only markdown code fences are removed.
- Prompt injection is mitigated, not eliminated.
- The model is chosen by a free router and is not logged per call, so results may not be reproducible and part of the run-to-run variation may come from different models answering.

## Tool Selection Evidence (C/A)

Not applicable — D level.

## State, Multi-step Trace, and Guardrails (A)

Not applicable — D level.

## Research Paper and Presentation (A)

Not applicable — D level.

## AI Assistance Disclosure

I used an AI assistant (Claude, by Anthropic) throughout the project for brainstorming the topic, drafting the proposal and reports, and generating first drafts of the code, the tests and the evaluation emails and labelling policy. I ran, tested and debugged everything, made the decisions on level, scope and provider, switched the provider when the API credits ran out, ran the experiments with the real model, and committed the work myself. The full statement is in `AI_USAGE.md`.
