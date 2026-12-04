import re


class Patient:
    """Deterministic scripted patient used by the evaluation runner."""

    def __init__(self, case):
        self.case = case
        self.revealed = False
        self.fired = []

    def reply(self, question):
        text = str(question or "")
        for index, rule in enumerate(self.case.get("replies", [])):
            if re.search(rule["when"], text, re.I):
                self.fired.append(index)
                if rule.get("reveal"):
                    self.revealed = True
                return rule["say"]

        lowered = text.lower()
        if re.search(r"(how long|when|started|start|lini|muda gani|ilianza|ulianza|siku ngapi)", lowered):
            duration = self.case.get("duration")
            if duration:
                return duration
            return "Takriban siku mbili." if self.case.get("language") == "sw" else "About two days."

        return (
            self.case.get("default_reply")
            or ("Hapana, sidhani." if self.case.get("language") == "sw" else "No, I don't think so.")
        )
