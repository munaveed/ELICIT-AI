"""Question Generator: the LLM writes one clarifying question for the selected slot."""
from .interpreter import clean_text
from .schema import SLOT_INFO


def first_question(text):
    """Keep only the first question if the reply contains several; "" if the reply is empty."""
    text = clean_text(text)
    if not text:
        return ""
    if "?" in text:
        return text.split("?", 1)[0].strip() + "?"
    return text.rstrip(".") + "?"


class QuestionGenerator:
    """Asks the LLM for one clarifying question about the slot the Slot Selector chose."""
    def __init__(self, llm, prompts, cfg, trace):
        """Keep the LLM client, the prompts, the settings and the trace writer."""
        self.llm, self.prompts, self.cfg, self.trace = llm, prompts, cfg, trace

    def generate(self, slot, matrix, step):
        """Return one question for `slot`, using what is already known and the conversation so far.
        If the LLM returns nothing, a default question about the slot is used and the event is logged.
        """
        system = self.prompts["question_generator_system"]
        user = self.prompts["question_generator_user"].format(
            slot=slot, info=SLOT_INFO[slot], status=matrix.status(slot),
            known=matrix.value(slot) or "nothing yet", conversation=matrix.history_text())
        self.trace.save_text(f"{step}_question_prompt.txt", "=== SYSTEM ===\n" + system + "\n\n=== USER ===\n" + user)
        self.trace.log(f"{step} Question Generator: sending request to LLM (slot {slot})")
        res = self.llm.complete("question_generator", system, user,
                                temperature=self.cfg["temperature"]["question_generator"],
                                max_tokens=self.cfg["max_tokens"]["question_generator"])
        self.trace.save_text(f"{step}_question_response.txt", res.text if res.text else f"[no reply] {res.error}")
        question = first_question(res.text)
        if not question:
            question = f"Can you tell me more about this: {SLOT_INFO[slot]}?"
            self.trace.log(f"{step} Question Generator: empty reply, using the default question")
        return question
