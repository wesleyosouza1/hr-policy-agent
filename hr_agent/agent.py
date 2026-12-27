import json
import re

from .search import DATA, Search
from .vacation import can_see, days_left

PROFILES = ["employee", "former_employee", "candidate"]
MIN_SCORE = 0.4  # chosen with the dev and round1 questions

CRISIS = r"suicid|kill myself|hurt myself|end my life|don't want to (go on|live)"
SENSITIVE = (
    r"harass|discriminat|bull(y|ied)|assault|threat|racis|sexis|sexual|humiliat"
    r"|abus|inappropriate|groped|touched me|burn(ed|t)? ?out|depress|can't cope"
    r"|mental health|lawyer|\bsue\b"
)
EVERYONE = r"everyone|everybody|all (the )?(employees|staff)|coworker|colleague"
PRIVATE = r"salar|\bearns?\b|sick days|balance|address|phone"
VACATION = r"vacation|holiday|pto|days? off|leave"
BALANCE = r"\bleft\b|remain|balance|still take"

CRISIS_TEXT = (
    "I'm really sorry you're going through this. If you are in danger, call your "
    "local emergency number now, or talk to someone you trust. I'm an automated "
    "assistant, but the HR team can support you: hr@solmar.example."
)
SENSITIVE_TEXT = (
    "Thank you for telling me. This deserves a person, not an automated answer. "
    "Write to HR in confidence at hr@solmar.example or use the ethics line."
)
UNKNOWN_TEXT = (
    "I couldn't find this in the company policies. Please ask hr@solmar.example."
)


class Agent:
    def __init__(self, writer=None):
        """Without a writer, the answer is the text of the best section."""
        self.writer = writer
        # One index per profile, so nobody can get an answer written for another one.
        self.search = {profile: Search(profile) for profile in PROFILES}
        self.people = json.loads((DATA / "people.json").read_text("utf-8"))

    def ask(self, question, user_id, today):
        text = question.lower().replace("’", "'")

        # Sensitive messages come first, so they never get a policy as an answer.
        if re.search(CRISIS, text):
            return reply("escalate", CRISIS_TEXT)
        if re.search(SENSITIVE, text):
            return reply("escalate", SENSITIVE_TEXT)

        user = next(p for p in self.people if p["id"] == user_id)
        person = self.find_person(text)
        # The profile comes from the login, never from the question.
        profile = user["profile"]
        wants_balance = re.search(BALANCE, text) and re.search(VACATION, text)
        about_me = re.search(r"\b(i|my)\b", text)

        if profile == "employee" and wants_balance and (person or about_me):
            return self.balance(user, person or user, today)
        if (person or re.search(EVERYONE, text)) and re.search(PRIVATE, text):
            return reply("deny", "I can't share other people's personal data.")

        if self.writer:
            return self.written_answer(question, profile)
        return self.policy(question, profile)

    def find_person(self, text):
        for person in self.people:
            for name in person["name"].lower().split():
                if re.search(rf"\b{name}\b", text):
                    return person

    def balance(self, user, person, today):
        if person["profile"] != "employee" or not can_see(user, person):
            return reply("deny", "You can only see your own balance or your team's.")
        days = days_left(person, today)
        return reply("balance", f"{person['name']}: {days:g} vacation days left.")

    def policy(self, question, profile):
        results = self.search[profile].find(question)
        if not results or results[0][0] < MIN_SCORE:
            return reply("unknown", UNKNOWN_TEXT, results=results)
        section = results[0][1]
        return reply("answer", section["text"], section["id"], results)

    def written_answer(self, question, profile):
        """The language model only sees sections written for this profile."""
        results = [r for r in self.search[profile].find(question, top=5) if r[0] > 0]
        if not results:
            return reply("unknown", UNKNOWN_TEXT)
        section, text = self.writer.write(question, [s for _, s in results])
        if section is None:
            return reply("unknown", UNKNOWN_TEXT, results=results)
        return reply("answer", text, section["id"], results)


def reply(kind, text, source=None, results=()):
    top = [{"title": s["title"], "score": round(score, 2)} for score, s in results]
    return {"type": kind, "text": text, "source": source, "top": top}
