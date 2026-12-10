"""Answer Interpreter: cleans the user's text, asks the LLM for slot updates (JSON), and checks
the reply in code before anything is written to the matrix."""
import json
from dataclasses import dataclass, field

from .schema import ALL_STATUSES, CRITICAL, EXCLUDED, TIER_OF


def clean_text(text):
    """Remove extra whitespace. Returns "" for empty input."""
    return " ".join((text or "").split())


def validate_update(raw):
    """Check a raw LLM reply. Returns (True, updates) or (False, reason)."""
    if not raw or not raw.strip():
        return False, "empty reply"
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        return False, f"not valid JSON ({e.msg})"
    if not isinstance(data, dict) or not isinstance(data.get("updates"), dict):
        return False, 'missing "updates" object'
    for slot, item in data["updates"].items():
        if slot not in TIER_OF:
            return False, f"unknown slot '{slot}'"
        if not isinstance(item, dict):
            return False, f"slot '{slot}' is not an object"
        if item.get("status") not in ALL_STATUSES:
            return False, f"illegal status for '{slot}'"
        if not isinstance(item.get("value", ""), str):
            return False, f"note for '{slot}' is not text"
        # A Critical topic can never be EXCLUDED: a user who is unsure makes it UNCLEAR, so it stays an open question.
        if item["status"] == EXCLUDED and slot in CRITICAL:
            return False, f"critical slot '{slot}' cannot be EXCLUDED; use UNCLEAR if the user is unsure"
    return True, data["updates"]


@dataclass
class InterpretResult:
    """What one call of the Answer Interpreter produced: the updates (None if every attempt was rejected),
    the number of attempts and the list of rejected replies.
    """
    updates: dict = None                 # None when every attempt was rejected
    attempts: int = 0
    failures: list = field(default_factory=list)


class AnswerInterpreter:
    """Turns a free-text answer into updates of the matrix: the LLM proposes them as JSON and
    code checks them before anything is written.
    """
    def __init__(self, llm, prompts, cfg, trace):
        """Keep the LLM client, the prompts, the settings and the trace writer."""
        self.llm, self.prompts, self.cfg, self.trace = llm, prompts, cfg, trace

    def interpret(self, text, question, matrix, step):
        """Ask the LLM what `text` changes in the checklist, check the reply, and apply it to the matrix.

        An invalid reply is rejected and the call is repeated with a hint, up to `max_retries` more times. If no reply
        is valid the matrix is left unchanged. `step` (t00, t01, ...) names the trace files of this turn.
        """
        system = self.prompts["answer_interpreter_system"]
        user = self.prompts["answer_interpreter_user"].format(
            checklist=matrix.checklist_text(),
            question=question or "(none - this is the initial app idea)",
            user_text=text)
        extra, failures = "", []
        for attempt in range(1, self.cfg["max_retries"] + 2):
            full_user = user + extra
            self.trace.save_text(f"{step}_interpreter_prompt_a{attempt}.txt",
                                 "=== SYSTEM ===\n" + system + "\n\n=== USER ===\n" + full_user)
            self.trace.log(f"{step} Answer Interpreter: sending request to LLM (attempt {attempt})")
            res = self.llm.complete("answer_interpreter", system, full_user, json_mode=True,
                                    temperature=self.cfg["temperature"]["answer_interpreter"],
                                    max_tokens=self.cfg["max_tokens"]["answer_interpreter"])
            self.trace.save_text(f"{step}_interpreter_response_a{attempt}.txt",
                                 res.text if res.text else f"[no reply] {res.error}")
            ok, result = validate_update(res.text)
            if ok:
                self.trace.log(f"{step} Answer Interpreter: reply valid, {len(result)} slot update(s)")
                matrix.apply_update(result)
                self.trace.save_json(f"{step}_interpreter_to_matrix.json",
                                     {"attempts": attempt, "updates": result,
                                      "matrix_after": matrix.snapshot()})
                return InterpretResult(result, attempt, failures)
            reason = result if not res.error else f"{result} ({res.error})"
            failures.append({"step": step, "attempt": attempt, "reason": reason, "raw": (res.text or "")[:300]})
            self.trace.log(f"{step} Answer Interpreter: reply rejected - {reason}")
            extra = f"\n\nYour previous reply was rejected ({result}). Return valid json in the required format."
        self.trace.log(f"{step} Answer Interpreter: no valid reply after {self.cfg['max_retries'] + 1} attempts; matrix unchanged")
        self.trace.save_json(f"{step}_interpreter_to_matrix.json",
                             {"attempts": self.cfg["max_retries"] + 1, "updates": None,
                              "matrix_after": matrix.snapshot()})
        return InterpretResult(None, self.cfg["max_retries"] + 1, failures)
