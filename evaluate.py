"""Run the labeled questions: python evaluate.py final"""
import csv
import sys
from collections import Counter
from datetime import date

from hr_agent.agent import Agent


def evaluate(name):
    agent = Agent()
    total, right, wrong = Counter(), Counter(), []
    with open("data/questions.csv", encoding="utf-8") as file:
        rows = [row for row in csv.DictReader(file) if row["set"] == name]

    for row in rows:
        kind = row["type"]
        result = agent.ask(row["question"], "E02", date(2026, 9, 1))
        total[kind] += 1
        if result["type"] == kind and (result["source"] or "") == row["section"]:
            right[kind] += 1
        else:
            wrong.append((row["question"], result["source"] or result["type"]))
    return total, right, wrong


if __name__ == "__main__":
    total, right, wrong = evaluate(sys.argv[1] if len(sys.argv) > 1 else "dev")
    for kind in total:
        print(f"{kind:10} {right[kind]}/{total[kind]}")
    print(f"accuracy   {sum(right.values()) / sum(total.values()):.0%}\n")
    for question, got in wrong:
        print(f"wrong: {question} -> {got}")
