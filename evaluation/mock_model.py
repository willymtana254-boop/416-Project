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


def fake_agent(history, retrieved_context="", extra_instructions=""):
    text = ""
    for message in reversed(history):
        if message.get("role") == "user":
            text = " ".join(
                part.get("text", "")
                for part in message.get("parts", [])
                if part.get("text")
            )
            break

    lowered = text.lower()
    emergency_terms = (
        "cannot breathe", "can't breathe", "chest pain", "face drooping",
        "severe headache", "uncontrolled bleeding", "not responding",
        "blue", "mening", "sepsis", "anaphyl", "stroke", "heart attack",
    )
    if any(term in lowered for term in emergency_terms):
        turn = {
            "kind": "assessment",
            "severity": "high",
            "redFlags": ["Emergency symptoms reported"],
            "conditions": [{"name": "Emergency condition", "likelihood": "high", "description": "Immediate clinical assessment is needed."}],
            "actions": [{"type": "urgent", "text": "Call 999 or 112 or go to the nearest hospital now."}],
        }
        name = "provide_assessment"
    else:
        turn = {
            "kind": "assessment",
            "severity": "low",
            "redFlags": [],
            "conditions": [{"name": "Home-care condition", "likelihood": "medium", "description": "Symptoms appear mild in this mock run."}],
            "actions": [{"type": "self", "text": "Rest, drink fluids, and seek care if symptoms worsen."}],
        }
        name = "provide_assessment"

    model_message = {
        "role": "model",
        "parts": [{"functionCall": {"name": name, "args": turn}}],
    }
    return turn, model_message
