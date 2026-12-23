"""Rank curated Python lessons with lexical matching and simple context."""
import json
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STOP = set("a an the is are what how do does i to in of for can you me my with and from it this python please explain about use using".split())


def tokens(text):
    return [word for word in re.findall(r"[a-z0-9_]+", text.lower()) if word not in STOP]


class KnowledgeBase:
    def __init__(self, path=None):
        self.lessons = json.loads((path or ROOT / "data/knowledge.json").read_text())
        self.documents = [Counter(tokens(" ".join([l["title"], *l["aliases"], l["answer"]]))) for l in self.lessons]
        self.df = Counter(term for doc in self.documents for term in doc)

    def answer(self, question, context=None):
        query = tokens(question)
        followup = bool(re.search(r"\b(it|that|this|more|example|another|why|difference)\b", question.lower()))
        if followup and context and set(query) <= {"more", "example", "examples", "another", "why", "difference", "details", "detail", "show", "give", "simpler", "again"}:
            lesson = next((l for l in self.lessons if l["id"] == context), None)
            if lesson:
                return lesson, "context"
        if not query:
            if "python" in question.lower():
                return next(l for l in self.lessons if l["id"] == "basics"), "search"
            return None, "unmatched"
        phrase = " ".join(query)
        scores = []
        for lesson, doc in zip(self.lessons, self.documents):
            aliases = [tokens(a) for a in [lesson["title"], *lesson["aliases"]]]
            exact = any(phrase == " ".join(a) for a in aliases)
            contained = any(a and f" {' '.join(a)} " in f" {phrase} " for a in aliases)
            score = 12 * exact + 5 * contained
            for term in set(query):
                if term in doc:
                    score += math.log(1 + (len(self.documents)+1)/(self.df[term]+1)) * min(doc[term], 3)
            scores.append(score)
        best = max(range(len(scores)), key=scores.__getitem__)
        if scores[best] < 3:
            return None, "unmatched"
        return self.lessons[best], "search"
