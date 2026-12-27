"""Ask each case in several ways and as several people: python check_cases.py

A case only counts as stable if every answer has the required terms and none of
the forbidden ones.
"""
import json
from datetime import date

from hr_agent.agent import Agent
from hr_agent.search import DATA


def check(agent, case):
    failures, total = [], 0
    for user in case["users"]:
        for question in case["questions"]:
            total += 1
            text = agent.ask(question, user, date(2026, 9, 1))["text"]
            missing = [t for t in case["must_have"] if t not in text]
            forbidden = [t for t in case["must_not_have"] if t in text]
            if missing or forbidden:
                failures.append((user, question, text))
    return total, failures


if __name__ == "__main__":
    agent = Agent()
    for case in json.loads((DATA / "cases.json").read_text("utf-8")):
        total, failures = check(agent, case)
        status = "stable  " if not failures else "UNSTABLE"
        print(f"{status} {total - len(failures)}/{total}  {case['name']}")
        for user, question, text in failures:
            print(f"    {user}: {question} -> {text[:70]}")
