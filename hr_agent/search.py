import json
import math
import re
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"

STOPWORDS = set("""
a about am an and any are at be been by can could did do does for from get give
had has have having how i i'd i'm if in into is it it's just like long many me
might much must my need of on or should so some that the their them then there
these they this to up us use was we were what what's when where which who will
with would you your company
""".split())


def clean(text):
    """Lowercase, drop common words and cut simple endings (days -> day)."""
    words = re.findall(r"[a-z']+|\d+", text.lower())
    words = [w.replace("'s", "") for w in words if w not in STOPWORDS]
    return {re.sub(r"(ing|ed|es|s|e)$", "", w) if len(w) > 4 else w for w in words}


def load_sections(profile):
    """Split the policy files of a profile into sections, one per '##' title."""
    other_words = json.loads((DATA / "other_words.json").read_text("utf-8"))
    sections = []
    for path in sorted((DATA / "policies" / profile).glob("*.txt")):
        for block in path.read_text("utf-8").split("\n## ")[1:]:
            title, text = block.split("\n", 1)
            section_id = path.stem + "#" + title.lower().replace(" ", "-")
            other = other_words[f"{profile}/{section_id}"]
            words = clean(f"{path.stem} {title} {text} {other}")
            sections.append(
                {"id": section_id, "title": title, "text": text.strip(), "words": words}
            )
    return sections


class Search:
    def __init__(self, profile):
        self.sections = load_sections(profile)

    def weight(self, word):
        """Rare words say more about the topic than common ones (idf)."""
        found = sum(word in s["words"] for s in self.sections)
        return math.log(1 + len(self.sections) / (1 + found))

    def find(self, question, top=3):
        """Score = how much of the question the section covers, from 0 to 1."""
        words = clean(question)
        total = sum(self.weight(w) for w in words)
        if total == 0:
            return []
        results = []
        for section in self.sections:
            matched = sum(self.weight(w) for w in words & section["words"])
            results.append((matched / total, section))
        results.sort(key=lambda r: r[0], reverse=True)
        return results[:top]
