"""Compare the search alone with the language model on the same questions.

python compare.py --set dev      while adjusting the instructions
python compare.py --set fresh    once, at the end
"""

import argparse
import csv
import json
import time
from datetime import date
from pathlib import Path

from hr_agent.agent import Agent
from hr_agent.writer import MODEL, Writer

TODAY = date(2026, 9, 1)


def run(agent, rows):
    output = []
    for number, row in enumerate(rows, start=1):
        start = time.perf_counter()
        result = agent.ask(row["question"], "E02", TODAY)
        seconds = time.perf_counter() - start
        got = (result["type"], result["source"] or "")
        output.append(
            {
                "question": row["question"],
                "expected": row["section"] or row["type"],
                "got": result["source"] or result["type"],
                "right": got == (row["type"], row["section"]),
                "answer": result["text"],
                "seconds": round(seconds, 2),
            }
        )
        print(f"\r{number}/{len(rows)}", end="", flush=True)
    print()
    return output


def summary(rows, answers):
    """Accuracy by type of question, plus the two mistakes that matter most."""
    result = {"accuracy": share(a["right"] for a in answers)}
    for kind in ("answer", "unknown"):
        picked = [a for r, a in zip(rows, answers) if r["type"] == kind]
        result[f"right_{kind}"] = share(a["right"] for a in picked)
    result["answered_without_policy"] = sum(
        r["type"] == "unknown" and "#" in a["got"] for r, a in zip(rows, answers)
    )
    result["wrong_section"] = sum(
        r["type"] == "answer" and "#" in a["got"] and not a["right"]
        for r, a in zip(rows, answers)
    )
    times = sorted(a["seconds"] for a in answers)
    result["median_seconds"] = times[len(times) // 2]
    return result


def share(values):
    values = list(values)
    return f"{sum(values)}/{len(values)}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--set", default="dev")
    parser.add_argument("--model", default=MODEL)
    options = parser.parse_args()
    with open("data/questions.csv", encoding="utf-8") as file:
        rows = [row for row in csv.DictReader(file) if row["set"] == options.set]
    if not rows:
        raise SystemExit(f"There are no questions in the set '{options.set}'.")

    writer = Writer(options.model)
    # The first call loads the model into memory, so it is not timed.
    writer.send(options.model, "Question: hello", ["none"])
    versions = {"search": Agent(), "model": Agent(writer)}
    report = {"model_name": options.model, "set": options.set}
    for name, agent in versions.items():
        print(name)
        answers = run(agent, rows)
        report[name] = {"summary": summary(rows, answers), "answers": answers}
        print(json.dumps(report[name]["summary"], indent=2))
    report["replaced_by_the_check"] = writer.replaced

    name = f"{options.set}_{options.model.replace(':', '_').replace('/', '_')}.json"
    path = Path("results") / name
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Answers replaced by the check: {writer.replaced}\nSaved in {path}")


if __name__ == "__main__":
    main()
