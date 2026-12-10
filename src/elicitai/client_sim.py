"""Simulated client: an LLM answers the analyst's questions from a fact sheet (used by the
experiment, so that every condition meets the same client)."""
from .interpreter import clean_text


class SimulatedClient:
    """An LLM that plays the stakeholder. It may only answer from the fact sheet, so every condition meets
    the same client. Used by the experiment, never by a real session.
    """
    def __init__(self, llm, prompts, cfg, fact_sheet):
        """Put the fact sheet into the client's system prompt (the {facts} placeholder)."""
        self.llm, self.prompts, self.cfg = llm, prompts, cfg
        self.system = prompts["client_simulator_system"].replace("{facts}", fact_sheet.strip())

    def answer(self, question, history_text=""):
        """Return the client's answer to one question, given the conversation so far (as text).
        Temperature 0, so the client is as repeatable as the API allows.
        """
        user = self.prompts["client_simulator_user"].format(
            conversation=history_text or "(nothing yet)", question=question)
        res = self.llm.complete("client_simulator", self.system, user,
                                temperature=self.cfg["temperature"]["client_simulator"],
                                max_tokens=self.cfg["max_tokens"]["client_simulator"])
        return clean_text(res.text)
