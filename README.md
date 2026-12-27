# HR policy agent

[![Tests](https://github.com/wesleyosouza1/hr-policy-agent/actions/workflows/tests.yml/badge.svg)](https://github.com/wesleyosouza1/hr-policy-agent/actions/workflows/tests.yml)

An assistant that answers HR questions from employees, former employees and candidates, using only the documents written for each of them.

> **Fictional data.** This repository is a small version, built from scratch, of a real project. The company, documents and people are invented, and the results below are **not** the company's.

**[Open the live demo](https://wesleyosouza1.github.io/hr-policy-agent/)** | **[Read about the real project](CASE_STUDY.md)**

![Demo](demo.png)

## Problem

HR answers the same questions every day, so an assistant is an obvious idea. But a wrong answer in HR can be serious: inventing a rule, showing a colleague's data, or sending an automatic reply to someone who is reporting harassment. The right answer also depends on who is asking.

## Solution

1. **Sensitive messages first.** Harassment, threats and crisis messages go to a person.
2. **Permission check.** Employees see their own vacation balance and their team's.
3. **One index per profile.** The profile comes from the login, so writing "I am an employee" doesn't open employee documents.
4. **Answer with source, or "I don't know".** If the best section covers less than 40% of the question, the assistant doesn't answer.

```mermaid
flowchart LR
  A[Question] --> B{Sensitive?}
  B -- yes --> C[Send to a person]
  B -- no --> D{Personal data?}
  D -- yes --> E[Check permission]
  D -- no --> F[Search the profile's documents]
  F --> G[Answer with source or say it doesn't know]
```

There is no language model in this version. The search compares words and gives more weight to rare ones. Each section also has a list of other words people use, like "maternity leave" or "doctor's note".

## Results

**Labeled questions.** 162 employee questions in three sets. `dev` and `round1` were used to adjust the assistant and `final` was kept for the end.

| Set | Questions | Accuracy |
|---|---|---|
| dev | 42 | 95% |
| round1 | 62 | 95% |
| **final** | 58 | **84%** |

An earlier version got 78% the first time it saw `final`. That is the fairer number, because the code changed after that.

**Known cases.** An assistant can be right for one person and wrong for another. So each case in `data/cases.json` is asked in several ways and as different people, and is stable only if every answer is right. All 9 cases are stable (49 of 49 answers). They catch regressions and don't measure quality on new questions.

## How to run

```bash
python evaluate.py final
python check_cases.py
python -m http.server          # demo at http://localhost:8000

pip install pytest
python -m pytest
```

| Path | Contents |
|---|---|
| `hr_agent/` | the assistant, the search and the vacation balance |
| `data/` | fictional documents and people, questions and cases |
| `evaluate.py` | accuracy on the labeled questions |
| `check_cases.py` | known cases, asked in several ways |
| `tests/` | permissions, vacation math and known cases |
| `index.html` | live demo, running the same code in the browser |

## Limitations

- The questions were not written by real employees, who would probably get worse results.
- It answers some questions it shouldn't. "What is the capital of Peru?" returns the hotel policy, because it mentions capital cities.
- A list of words will always miss some sensitive messages.
- It doesn't remember the previous message. The real assistant did.
- The demo has no login, you just pick a person.

## Author

**Wesley Oliveira de Souza**, Data Scientist.

I was the technical lead of the real project, an HR assistant in Microsoft Teams for a large healthcare company. The [case study](CASE_STUDY.md) covers its architecture, tests and results.
