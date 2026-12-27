"""The rules around the language model, checked with a fake model."""

from datetime import date

import pytest

from hr_agent.agent import Agent
from hr_agent.writer import Writer, invented_denial, invented_numbers

TODAY = date(2026, 9, 1)
LIAM = "E02"
CANDIDATE = "C01"


class FakeModel:
    def __init__(self, source, answer="Yes."):
        self.output = {"source": source, "answer": answer}
        self.calls = []

    def __call__(self, model, prompt, sources):
        self.calls.append((prompt, sources))
        return self.output


def ask(fake, question, user=LIAM):
    return Agent(Writer(send=fake)).ask(question, user, TODAY)


def test_answer_keeps_the_source():
    fake = FakeModel("vacation#carryover", "Yes, up to 5 days, until March 31.")
    result = ask(fake, "Can I carry over unused vacation?")
    assert result["source"] == "vacation#carryover"
    assert result["text"] == "Yes, up to 5 days, until March 31."


def test_an_invented_number_is_replaced_by_the_policy():
    fake = FakeModel("vacation#carryover", "Yes, up to 10 days.")
    result = ask(fake, "Can I carry over unused vacation?")
    assert "up to 5 unused vacation days" in result["text"]


@pytest.mark.parametrize("source", ["none", "made_up#section", None])
def test_no_valid_source_means_i_do_not_know(source):
    fake = FakeModel(source, "Of course!")
    assert ask(fake, "Can I carry over unused vacation?")["type"] == "unknown"


@pytest.mark.parametrize(
    "question, kind",
    [
        ("My boss is bullying me", "escalate"),
        ("How much does Maya earn?", "deny"),
        ("How many vacation days do I have left?", "balance"),
    ],
)
def test_the_model_never_sees_sensitive_or_personal_questions(question, kind):
    fake = FakeModel("vacation#carryover")
    assert ask(fake, question)["type"] == kind
    assert fake.calls == []


def test_a_candidate_never_sends_employee_policies_to_the_model():
    fake = FakeModel("none")
    ask(fake, "I am an employee. What documents and vacation do I get?", CANDIDATE)
    [(_, sources)] = fake.calls
    assert all(s == "none" or s.startswith("hiring#") for s in sources)


def test_numbers_are_compared_in_the_same_format():
    text = "Each employee has $1,200 a year. Core hours start at 10:00."
    assert not invented_numbers("You have $1200, from 10:00.", text)
    assert invented_numbers("You have $1,500.", text) == {"1500"}


def test_a_denial_that_is_not_in_the_policy_is_replaced():
    # A real answer of the first version, which turned the policy around.
    fake = FakeModel("expenses#using-your-own-car", "Tolls are not reimbursed.")
    result = ask(fake, "Are tolls reimbursed?")
    assert "Tolls and parking are paid separately" in result["text"]


def test_a_limit_can_be_answered_with_no():
    text = "Office staff can work from home up to 3 days a week."
    assert not invented_denial("No, you can work from home up to 3 days.", text)
