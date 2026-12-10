"""Evaluate PhishGuard with the real model on evaluation/eval_set.json.

Usage (from the project root, with .env configured):
  python -m evaluation.run_eval
  python -m evaluation.run_eval --repeats 3     # also measures stability across runs

Cases marked "tuned": true were seen while the prompt was being written, so they are
reported separately. Only the held-out cases are fair evidence of accuracy.
"""
import argparse
import json
import time
from collections import Counter
from pathlib import Path

from src.analyzer import analyze_email
from src.errors import InputError, LLMError, OutputError

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT.parent / "reports" / "evaluation-results.md"
VERDICTS = ("legitimate", "suspicious", "phishing")
RISKY = {"phishing", "suspicious"}


def load_cases(path: Path = ROOT / "eval_set.json") -> list[dict]:
    """Load and sanity-check the evaluation set."""
    cases = json.loads(path.read_text(encoding="utf-8"))
    seen = set()
    for case in cases:
        if case.get("expected") not in VERDICTS:
            raise ValueError(f"Case {case.get('id')!r} has an invalid expected label.")
        if not case.get("id") or case["id"] in seen:
            raise ValueError(f"Case id {case.get('id')!r} is missing or duplicated.")
        if not isinstance(case.get("email"), dict):
            raise ValueError(f"Case {case['id']!r} has no email.")
        seen.add(case["id"])
    return cases


def run_case(case: dict, analyze, repeats: int = 1, delay: float = 0.0, sleep=time.sleep) -> list[dict]:
    """Run one case several times; an API or format failure becomes an ERROR run."""
    runs = []
    for attempt in range(repeats):
        try:
            result = analyze(case["email"])
            runs.append({"verdict": result["verdict"], "score": result["risk_score"], "error": ""})
        except (InputError, LLMError, OutputError) as exc:
            runs.append({"verdict": "ERROR", "score": None, "error": str(exc)[:100]})
        if delay and attempt < repeats - 1:
            sleep(delay)
    return runs


def majority_verdict(runs: list[dict]) -> str:
    """Most common verdict among successful runs, or ERROR if every run failed."""
    verdicts = [run["verdict"] for run in runs if run["verdict"] != "ERROR"]
    return Counter(verdicts).most_common(1)[0][0] if verdicts else "ERROR"


def score_rows(rows: list[dict]) -> dict:
    """Count exact matches, risky-vs-safe matches, errors and the confusion matrix."""
    confusion = {expected: Counter() for expected in VERDICTS}
    for row in rows:
        confusion[row["expected"]][row["predicted"]] += 1
    return {
        "n": len(rows),
        "exact": sum(r["predicted"] == r["expected"] for r in rows),
        "risky_safe": sum(
            r["predicted"] != "ERROR" and (r["predicted"] in RISKY) == (r["expected"] in RISKY)
            for r in rows
        ),
        "errors": sum(r["predicted"] == "ERROR" for r in rows),
        "confusion": confusion,
    }


def render_report(rows: list[dict], repeats: int) -> str:
    held_out = [r for r in rows if not r["tuned"]]
    tuned = [r for r in rows if r["tuned"]]
    lines = [
        "# Evaluation Results (real model)",
        "",
        f"Runs per case: {repeats}. The predicted verdict is the majority verdict over the runs.",
        "",
        "| Set | Cases | Exact match | Risky-vs-safe match | Errors |",
        "|---|---|---|---|---|",
    ]
    for name, group in (("held-out", held_out), ("tuned (seen while writing the prompt)", tuned), ("all", rows)):
        s = score_rows(group)
        lines.append(f"| {name} | {s['n']} | {s['exact']}/{s['n']} | {s['risky_safe']}/{s['n']} | {s['errors']} |")

    s = score_rows(held_out)
    lines += ["", "## Confusion matrix (held-out cases)", "",
              "| expected \\ predicted | legitimate | suspicious | phishing | ERROR |", "|---|---|---|---|---|"]
    for expected in VERDICTS:
        counts = s["confusion"][expected]
        lines.append(f"| {expected} | " + " | ".join(str(counts[p]) for p in (*VERDICTS, "ERROR")) + " |")

    lines += ["", "## Per-case results", "",
              "| id | set | expected | predicted | runs | scores | match |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        runs = ", ".join(run["verdict"] for run in r["runs"])
        scores = ", ".join(str(run["score"]) for run in r["runs"] if run["score"] is not None) or "-"
        lines.append(f"| {r['id']} | {'tuned' if r['tuned'] else 'held-out'} | {r['expected']} | "
                     f"{r['predicted']} | {runs} | {scores} | {'yes' if r['predicted'] == r['expected'] else 'no'} |")

    if repeats > 1:
        stable = sum(len({run["verdict"] for run in r["runs"]}) == 1 for r in rows)
        lines += ["", f"Stability: {stable}/{len(rows)} cases gave the same verdict in every run."]

    lines += ["", "## Failure analysis", "",
              "REPLACE_WITH_YOUR_ANALYSIS (which held-out cases failed, why, and what you would change)."]
    return "\n".join(lines) + "\n"


def main(argv=None, analyze=analyze_email, sleep=time.sleep, output: Path = OUTPUT) -> None:
    parser = argparse.ArgumentParser(description="Evaluate PhishGuard on the evaluation set")
    parser.add_argument("--repeats", type=int, default=1, help="runs per case (default 1)")
    parser.add_argument("--delay", type=float, default=1.0, help="seconds between repeated runs")
    parser.add_argument("--output", help="report path (default: reports/evaluation-results.md)")
    args = parser.parse_args(argv)
    target = Path(args.output) if args.output else output

    rows = []
    for case in load_cases():
        runs = run_case(case, analyze, repeats=args.repeats, delay=args.delay, sleep=sleep)
        rows.append({"id": case["id"], "tuned": bool(case.get("tuned")), "expected": case["expected"],
                     "predicted": majority_verdict(runs), "runs": runs})
        print(f"{case['id']}: expected {case['expected']}, predicted {rows[-1]['predicted']}")

    target.write_text(render_report(rows, args.repeats), encoding="utf-8")
    held = score_rows([r for r in rows if not r["tuned"]])
    print(f"Held-out: exact {held['exact']}/{held['n']}, risky-vs-safe {held['risky_safe']}/{held['n']}, "
          f"errors {held['errors']}")
    print(f"Wrote {target}")


if __name__ == "__main__":
    main()