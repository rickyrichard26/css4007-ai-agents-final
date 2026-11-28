# Evaluation set

`eval_set.json` holds fictional emails with an expected verdict. No real personal emails are used.

## Labelling policy (written before running the model)

- **phishing**: asks for credentials, payment, one-time codes or personal data, or delivers a malicious attachment or deceptive link (often with a lookalike domain, a fake brand or pressure to act).
- **suspicious**: unexpected or unverified email with some warning signs (unknown sender or domain, a tracking or sharing link) but no request for credentials, payment or personal data.
- **legitimate**: routine email with no real warning signs; a link to the sender's own matching domain is normal.

Borderline cases are ambiguous by nature, so the labels of the *suspicious* group are the least certain.

## Rules for honest evaluation

1. Set the labels before running the model and do not change a label after seeing a result.
2. Cases with `"tuned": true` were seen while the prompt was being written. They are reported separately and are not evidence of accuracy.
3. Do not tune the prompt on the held-out cases. If the prompt is changed after an evaluation, add new held-out cases for the next one.