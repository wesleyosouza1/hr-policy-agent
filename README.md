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

The search compares words and gives more weight to rare ones. Each section also has a list of other words people use, like "maternity leave" or "doctor's note".

**Optional language model.** The answer can also be written by Qwen3.5 4B, a free model that runs on your own computer with [Ollama](https://ollama.com), so no question leaves it. The model gets the five closest sections, picks one or none, and writes a short answer. Steps 1 to 3 stay the same: it never sees documents of another profile.

The code then checks the answer. If it has a number that is not in the policy or in the question, or says "not" when the policy doesn't, the person gets the policy text instead.

## Results

### Search or language model?

I compared both on 60 new questions (`fresh`), written before the test in everyday words that are often not in the policies. The model ran once on them, with nothing changed afterwards.

| | Search alone | With the model |
|---|---|---|
| Right section, or right "I don't know" | 25 of 60 | **50 of 60** |
| Answered when no policy applies | 9 of 22 | **0 of 22** |
| Said "I don't know" when a policy exists | 23 of 38 | 7 of 38 |
| Typical time per question | instant | 6 seconds |

**The right section is not always the right answer.** So the 31 policy answers of the model were also compared with the policy text:

| Correct | Incomplete | Wrong |
|---|---|---|
| 24 | 3 | 4 |

One of the wrong ones: someone two weeks into the job asks about notice and hears 30 days, but during probation it is 7. Counting only correct texts, the model gets 46 of 60.

The number check would not catch that, because 30 is in the section it chose. In an earlier test the model said tolls are "not reimbursed" when the policy says they are paid separately. The score was 42 of 42 and only reading the answers showed it. That is why the check for "not" exists.

In 6 of the model's 10 misses, the right section was not among the five it received. So the next step would be a better search, not a bigger model.

**My conclusion:** the model is much better at knowing when not to answer, but in HR I would always show the policy text next to its answer. Every answer is in [`results/`](results), and the demo shows them side by side.

### Search alone

**Labeled questions.** 162 older employee questions in three sets. `dev` and `round1` were used to adjust the assistant and `final` was kept for the end.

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

# with the language model: install Ollama first
ollama pull qwen3.5:4b
python compare.py --set dev

pip install pytest
python -m pytest
```

| Path | Contents |
|---|---|
| `hr_agent/` | the assistant, the search and the vacation balance |
| `data/` | fictional documents and people, questions and cases |
| `hr_agent/writer.py` | the language model and the checks on its answers |
| `compare.py` | search and language model on the same questions |
| `results/` | every recorded answer, and the review of the final ones |
| `evaluate.py` | accuracy of the search on the labeled questions |
| `check_cases.py` | known cases, asked in several ways |
| `tests/` | permissions, vacation math, known cases and the answer checks |
| `index.html` | live demo, running the search in the browser |

## Limitations

- The questions were not written by real employees, who would probably get worse results.
- The model sometimes leaves out a deadline or a rule, and the checks only catch numbers and denials.
- The comparison is one run of one small model on 60 questions.
- The search alone answers some questions it shouldn't. "What is the capital of Peru?" returns the hotel policy, because it mentions capital cities.
- A list of words will always miss some sensitive messages.
- It doesn't remember the previous message. The real assistant did.
- The demo has no login, you just pick a person. The model's answers there are recorded.

## Author

**Wesley Oliveira de Souza**, Data Scientist.

I was the technical lead of the real project, an HR assistant in Microsoft Teams for a large healthcare company. The [case study](CASE_STUDY.md) covers its architecture, tests and results.
