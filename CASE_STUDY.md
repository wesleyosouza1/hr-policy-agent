# The real project

This page describes the HR assistant that inspired this repository. Names of people, systems, contacts and documents were left out on purpose.

## Context

A large healthcare company wanted an assistant in Microsoft Teams to answer HR questions from three groups: employees, former employees and candidates. It could only use official HR material. I was the technical lead, and the HR team owned the content and the final approval.

In December 2026 the assistant was released to the HR team for testing.

## Architecture

```mermaid
flowchart TD
  U[User in Microsoft Teams] --> F[Azure Function: finds the profile, keeps the context]
  F --> S[Supervisor: applies the rules, calls one assistant]
  S --> A[Employee assistant] --> A1[(Employee index)]
  S --> B[Former employee assistant] --> B1[(Former employee index)]
  S --> C[Candidate assistant] --> C1[(Candidate index)]
  D[HR documents in SharePoint] --> P[Databricks: sync, split, index]
  P --> A1
  P --> B1
  P --> C1
```

The three indexes had 733 passages from 94 documents, plus curated questions and official links.

Decisions that mattered:

- **One index per profile.** The profile comes from the Teams login, so nobody sees content written for another group.
- **No official guidance, no answer.** The assistant has a fixed sentence for that and doesn't fill the gap.
- **Ask before guessing.** When a question is vague, it asks what the person means.
- **HR decides when documents disagree.** The most recent position of the HR team wins.

## Where each person is sent

A wrong contact is worse than no contact, so the channel depends on the profile and the situation. The names below are invented, but the logic is the same:

| Profile | Situation | Channel |
|---|---|---|
| Employee | HR request or asking for a human | Ticket in the HR portal |
| Employee | Medical certificate | Health desk, by noon of the next day |
| Employee | On leave, with no portal access | Direct manager, or the leave team by chat |
| Employee | Password or system error | IT support |
| Former employee | Pay slips, certificates, final documents | Alumni page |
| Candidate | Problem sending hiring documents | Hiring team by email |

In December the company changed some of these channels. The old ones were still in several documents and fixed replies, so the documents, the instructions and the tests all had to change together.

## The hard part

HR reported that the assistant was right for one person and wrong for another asking the same thing. Asking each question once would not show that.

I changed the test suite to ask every question three times, with three fictional employee records and with none, and in different wordings. A case only counts as stable when every answer is right.

| Case | Before | After |
|---|---|---|
| Transport allowance balance | 17 of 36 | 36 of 36 |
| Employee on leave | 9 of 12 | 12 of 12 |
| Asking for a human | 9 of 12 | 12 of 12 |
| Stepchild in the health plan | 32 of 36 | 36 of 36 |
| Health plan extension | 33 of 36 | 36 of 36 |

## Result

In the last round before the release, 227 of 228 answers were right in the 13 sensitive cases, and the search found the expected document in 21 of 21 queries.

These were known cases, and the assistant had been adjusted to pass them. So the numbers show that it is stable where it used to fail, not how often it is right on any question.

## Still open at that point

- Some answers added advice that was not in the documents.
- A question about another country received the rule for Brazil.
- One of six tests with former employees declined without saying where to go.
