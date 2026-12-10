"""Stopping Condition Checker: decides, from the matrix alone, whether to keep asking."""


class StoppingConditionChecker:
    """Decides, from the matrix and the question count only, whether the session ends."""
    def __init__(self, cfg):
        """Keep the settings (threshold, max_questions)."""
        self.cfg = cfg

    def check(self, matrix, questions_asked):
        """Stop when all Critical slots are DEFINED and the share of the seven Critical and
        Important slots that are resolved (DEFINED or EXCLUDED) reaches the threshold, or when
        the question cap is reached. The LLM's own confidence is never used."""
        critical_ok = matrix.critical_all_defined()
        completeness = matrix.completeness()
        decision = {"stop": False, "reason": "", "questions_asked": questions_asked,
                    "critical_all_defined": critical_ok,
                    "completeness": round(completeness, 3), "threshold": self.cfg["threshold"]}
        # The 1e-9 protects against floating-point error (for example 5.6 / 7 stored as 0.7999999).
        if critical_ok and completeness >= self.cfg["threshold"] - 1e-9:
            decision.update(stop=True, reason="complete")
        elif questions_asked >= self.cfg["max_questions"]:
            decision.update(stop=True, reason="max_questions")
        return decision
