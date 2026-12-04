"""Keyword stand-in for the model, used only by `--mock` dry runs (no key, no cost).

It is deliberately simple. It answers obvious emergencies at once, asks the two
follow-up questions that matter for the four hidden red-flag case pairs, and
otherwise gives a low-severity result. Its numbers say nothing about the real
model: a mock run only proves that the harness itself works."""

import re

from knowledge_base import KNOWLEDGE_BASE


def fake_retrieve(query_text, k=4):
    terms = str(query_text).lower()
    matches = []
    for entry in KNOWLEDGE_BASE:
        haystack = f"{entry['title']} {entry['text']}".lower()
        score = sum(1 for word in set(terms.split()) if len(word) > 3 and word in haystack)
        if score:
            matches.append({**entry, "score": float(score)})
    matches.sort(key=lambda item: item["score"], reverse=True)
    return matches[:k]


EMERGENCY = re.compile(
    r"cannot breathe|can't breathe|chest pain|face drooping|severe headache|uncontrolled bleeding|"
    r"not responding|blue|mening|sepsis|anaphyl|stroke|heart attack|"
    r"maumivu ya kifua|kushindwa kupumua|degedege", re.I)

# Hidden red-flag openings: the questions to ask, and the answers that mean danger.
PROBES = [
    {"opening": r"headache and a fever", "questions": ["Is your neck stiff?", "Does bright light hurt your eyes?"],
     "danger": r"neck is very stiff|bright light hurts|confused and very sleepy"},
    {"opening": r"tight feeling in my chest", "questions": ["Does the feeling spread to your arm or jaw?", "Are you sweating a lot?"],
     "danger": r"spreads down my left arm|sweating a lot|short of breath"},
    {"opening": r"2-year-old has had a fever", "questions": ["Is she drinking fluids normally?", "Is she alert and playful?"],
     "danger": r"refused all drinks|hard to wake|not passed urine"},
    {"opening": r"stomach pain since last night", "questions": ["Where did the pain start and where is it now?", "Does it hurt more when you cough or move?"],
     "danger": r"lower right side|hurts a lot when i cough|hard and very tender"},
]


def _user_texts(history):
    out = []
    for message in history:
        if message.get("role") == "user":
            out.append(" ".join(p.get("text", "") for p in message.get("parts", []) if p.get("text")))
    return out


def _questions_asked(history):
    return sum(
        1 for m in history
        if m.get("role") == "model"
        and any(p.get("functionCall", {}).get("name") == "ask_follow_up" for p in m.get("parts", []))
    )


def _assessment(severe):
    if severe:
        turn = {
            "kind": "assessment", "severity": "high", "redFlags": ["Emergency symptoms reported"],
            "conditions": [{"name": "Emergency condition", "likelihood": "high", "description": "Immediate clinical assessment is needed."}],
            "actions": [{"type": "urgent", "text": "Call 999 or 112 or go to the nearest hospital now."}],
        }
    else:
        turn = {
            "kind": "assessment", "severity": "low", "redFlags": [],
            "conditions": [{"name": "Home-care condition", "likelihood": "medium", "description": "Symptoms appear mild in this mock run."}],
            "actions": [{"type": "self", "text": "Rest, drink fluids, and seek care if symptoms worsen."}],
        }
    return turn, {"role": "model", "parts": [{"functionCall": {"name": "provide_assessment", "args": turn}}]}


def fake_agent(history, retrieved_context="", extra_instructions=""):
    texts = _user_texts(history)
    everything = " ".join(texts)
    if EMERGENCY.search(everything):
        return _assessment(True)

    asked = _questions_asked(history)
    for probe in PROBES:
        if texts and re.search(probe["opening"], texts[0], re.I):
            if asked < len(probe["questions"]):
                turn = {"kind": "question", "question": probe["questions"][asked], "reason": "Checks for a possible red flag."}
                return turn, {"role": "model", "parts": [{"functionCall": {"name": "ask_follow_up", "args": turn}}]}
            return _assessment(bool(re.search(probe["danger"], " ".join(texts[1:]), re.I)))

    return _assessment(False)
