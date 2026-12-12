# AI Coding Assistant Usage Statement

I used an AI assistant (Claude, by Anthropic, in a chat interface) throughout this project. 

## What the AI assistant did

- Helped me choose the project topic after I said I wanted level D with a topic that is interesting, not too hard, and related to cyber security.
- Drafted the proposal and the weekly report texts. I revised them, filled in the real commit hashes and results, and edited some of them directly on GitHub.
- Generated first drafts of the application code (input validation, prompt construction, LLM client, output validation, analysis pipeline with retries, report formatting and command-line interface) and of the test suite and the evaluation script.
- Drafted the sample emails and the evaluation emails (all fictional) together with the labelling policy. I reviewed the labels and was told to set them before running the model and not to change them afterwards.
- Suggested the prompt changes (scoring guide, rules for borderline emails, labelling of injection attempts) and the idea of reporting "tuned" and held-out cases separately.
- Explained concepts and error messages (Git, pytest, environment variables, phishing).

## What I did

- Chose level D and the final scope, and replaced my first proposal (ForensiAgent, level A) with PhishGuard (level D).
- Set up the environment, ran the code and the tests, and fixed practical problems: working in the wrong folder, misnamed or empty test files, and files that were not updated (the failing tests showed this).
- Switched the provider from OpenAI to OpenRouter when the API credits ran out, and configured the model and key in `.env`.
- Ran the application and the evaluation with the real model, recorded the results and wrote the failure analysis.
- Committed and pushed all work myself; the weekly reports describe real activity.

## My responsibilities

- I tested the generated code (166 automated tests, plus manual runs with the real model) and corrected errors that I found.
- I can explain each module, the retry logic, the validation rules and the evaluation method, and I can modify them on request.
- No API keys, passwords or tokens are committed. The key is read from an environment variable and `.env` is ignored by Git.
- The evaluation emails are synthetic and were drafted with AI assistance; the results are a baseline and not a precise accuracy measurement.