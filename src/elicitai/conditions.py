"""The baseline conditions of the experiment.

  A  direct generation   one LLM call writes the document from the one-line idea (no questions)
  B  fixed questions     seven pre-written questions, always the same order, no follow-ups
  C  confidence stopping same as D, but the LLM's own 0-100 confidence decides when to stop
  D  checklist stopping  the proposed system (see stopping.py)

B and C reuse the Answer Interpreter, matrix and Document Generator of D; only the part that
the experiment varies is replaced."""
import json

from .schema import CORE_SLOTS


class ConfidenceChecker:
    """Condition C. Stops when the LLM says it is at least `threshold`% confident that the
    analyst has enough information (or at the question cap). Same interface as D's checker."""

    def __init__(self, llm, prompts, cfg, trace):
        """Keep the LLM client, the prompts, the settings and the trace writer."""
        self.llm, self.prompts, self.cfg, self.trace = llm, prompts, cfg, trace

    def _ask(self, matrix, step):
        """Ask the LLM how confident it is (0-100) that it has enough information.

        The reply must be JSON with a number between 0 and 100. One retry if it is unusable; returns None if both
        replies are unusable (then the run simply continues).
        """
        system = self.prompts["confidence_system"]
        user = matrix.history_text()
        for attempt in (1, 2):
            self.trace.save_text(f"{step}_confidence_prompt_a{attempt}.txt",
                                 "=== SYSTEM ===\n" + system + "\n\n=== USER ===\n" + user)
            res = self.llm.complete("confidence", system, user, json_mode=True,
                                    temperature=self.cfg["temperature"]["confidence"],
                                    max_tokens=self.cfg["max_tokens"]["confidence"])
            self.trace.save_text(f"{step}_confidence_response_a{attempt}.txt",
                                 res.text if res.text else f"[no reply] {res.error}")
            try:
                value = json.loads(res.text)["confidence"]
                if isinstance(value, (int, float)) and not isinstance(value, bool) and 0 <= value <= 100:
                    return round(value)
            except (ValueError, KeyError, TypeError):
                pass
            self.trace.log(f"{step} Confidence check: unusable reply (attempt {attempt})")
        return None

    def check(self, matrix, questions_asked):
        """Return a stopping decision: stop when the reported confidence reaches the threshold,
        or when the question cap is reached.
        """
        step = f"t{questions_asked:02d}"
        threshold = round(self.cfg["threshold"] * 100)
        confidence = self._ask(matrix, step)
        self.trace.log(f"{step} Confidence check: the LLM reports {confidence}% (stop at {threshold}%)")
        decision = {"stop": False, "reason": "", "questions_asked": questions_asked,
                    "confidence": confidence, "threshold_percent": threshold}
        if confidence is not None and confidence >= threshold:
            decision.update(stop=True, reason="confident")
        elif questions_asked >= self.cfg["max_questions"]:
            decision.update(stop=True, reason="max_questions")
        return decision


class FixedPlanChecker:
    """Condition B: stop after all seven fixed questions have been asked."""

    def check(self, matrix, questions_asked):
        """Stop once the number of questions asked equals the number of scored topics (seven)."""
        done = questions_asked >= len(CORE_SLOTS)
        return {"stop": done, "reason": "all_asked" if done else "", "questions_asked": questions_asked}


class FixedPlanSelector:
    """Condition B: the seven topics in a fixed order; nothing is ever asked twice."""

    def select(self, matrix, asks):
        """Return the first scored topic not asked yet, in the fixed order; None when all were asked."""
        for slot in CORE_SLOTS:
            if asks[slot] == 0:
                return slot
        return None


class FixedQuestions:
    """Condition B: the pre-written question for a topic (config/fixed_questions.json)."""

    def __init__(self, trace, questions):
        """Keep the trace writer and the dictionary of pre-written questions (one per topic)."""
        self.trace, self.questions = trace, questions

    def generate(self, slot, matrix, step):
        """Return the pre-written question for the topic (no LLM call); saved to the trace like any question."""
        question = self.questions[slot]
        self.trace.save_text(f"{step}_fixed_question.txt", question)
        return question


class DirectGenerator:
    """Condition A: one LLM call writes the whole document from the one-line idea."""

    def __init__(self, llm, prompts, cfg, trace):
        """Keep the LLM client, the prompts, the settings and the trace writer."""
        self.llm, self.prompts, self.cfg, self.trace = llm, prompts, cfg, trace

    def generate(self, idea):
        """Write the whole document in one LLM call from the one-line idea (one retry if the reply is empty).

        Returns (document text, info) where info says how many attempts were used and whether they all failed.
        """
        system = self.prompts["direct_generation_system"]
        info = {"attempts": 0, "failed": False}
        body = ""
        for attempt in (1, 2):
            info["attempts"] = attempt
            self.trace.save_text(f"final_direct_prompt_a{attempt}.txt",
                                 "=== SYSTEM ===\n" + system + "\n\n=== USER ===\n" + idea)
            self.trace.log(f"Direct generation: sending request to LLM (attempt {attempt})")
            res = self.llm.complete("direct_generator", system, idea,
                                    temperature=self.cfg["temperature"]["direct_generator"],
                                    max_tokens=self.cfg["max_tokens"]["direct_generator"])
            self.trace.save_text(f"final_direct_response_a{attempt}.txt",
                                 res.text if res.text else f"[no reply] {res.error}")
            if res.text.strip():
                body = res.text.strip()
                break
        if not body:
            info["failed"] = True
            body = "_The LLM returned no document._"
        return f"# System Vision Document\n\n**Initial request:** {idea}\n\n{body}\n", info
