"""Engine: runs one condition (A, B, C or D) and writes the session record.

D is the proposed system. A, B and C are the baselines of the experiment; they swap out
only the part under test (see conditions.py)."""
import json
from datetime import datetime
from pathlib import Path

from .conditions import (ConfidenceChecker, DirectGenerator, FixedPlanChecker, FixedPlanSelector,
                         FixedQuestions)
from .config import load_fixed_questions, prompt_fingerprint
from .documents import DocumentGenerator
from .interpreter import AnswerInterpreter, clean_text
from .questions import QuestionGenerator
from .schema import ALL_SLOTS, Matrix
from .selector import SlotSelector
from .stopping import StoppingConditionChecker
from .trace import Trace
from .views import render_rup, render_status

CONDITIONS = ("A", "B", "C", "D")


class RunAborted(Exception):
    """Raised when too many LLM calls fail in a row. The partial record of the run is still saved."""
    pass


class Engine:
    """Runs one session for one condition and writes everything the run produces (log, trace files,
    document, views, session.json) into its own folder.
    """
    def __init__(self, llm, cfg, prompts, out_dir="runs", run_id=None, verbose=True, condition="D"):
        """Create the components. The three parts that the experiment varies (stopping rule, slot selection and
        question writing) are replaced for conditions B and C; condition D uses the defaults.
        """
        self.condition = condition.upper()
        if self.condition not in CONDITIONS:
            raise ValueError(f"condition must be one of {CONDITIONS}")
        self.llm, self.cfg, self.prompts = llm, cfg, prompts
        self.run_id = run_id or datetime.now().strftime("%Y%m%d_%H%M%S")
        self.run_dir = Path(out_dir) / self.run_id
        self.trace = Trace(self.run_dir, verbose=verbose)
        self.interpreter = AnswerInterpreter(llm, prompts, cfg, self.trace)
        self.documents = DocumentGenerator(llm, prompts, cfg, self.trace)
        self.direct = DirectGenerator(llm, prompts, cfg, self.trace)
        # the three parts the experiment varies: how to stop, which slot, which question
        self.checker = StoppingConditionChecker(cfg)
        self.selector = SlotSelector(cfg)
        self.questions = QuestionGenerator(llm, prompts, cfg, self.trace)
        if self.condition == "B":
            self.checker = FixedPlanChecker()
            self.selector = FixedPlanSelector()
            self.questions = FixedQuestions(self.trace, load_fixed_questions())
        elif self.condition == "C":
            self.checker = ConfidenceChecker(llm, prompts, cfg, self.trace)

    # ------------------------------------------------------------------
    def _check_api(self):
        """Abort the run if the last `max_api_failures_in_row` LLM calls all failed."""
        if self.llm.consecutive_failures >= self.cfg["max_api_failures_in_row"]:
            raise RunAborted(f"{self.llm.consecutive_failures} LLM calls failed in a row")

    def _get_answer(self, question, matrix, answer_fn):
        """Ask for the answer; an empty answer is requested up to three times, then recorded as '(no answer)'."""
        for _ in range(3):                                   # empty input is requested again
            answer = clean_text(answer_fn(question, matrix.history_text()))
            if answer:
                return answer
        return "(no answer)"

    def _session(self, idea, started, counters, stop_reason, questions, matrix, turns, failures,
                 decisions, doc_info):
        """Build the session record (the content of session.json): settings, every turn, every stopping
        decision, validator failures, token counts and timing.
        """
        start_calls, start_in, start_out = counters
        return {
            "run_id": self.run_id, "condition": self.condition, "initial_idea": idea,
            "model": self.llm.model, "prompt_fingerprint": prompt_fingerprint(),
            "stop_reason": stop_reason, "questions_asked": questions,
            "completeness": round(matrix.completeness(), 3) if matrix else None,
            "critical_all_defined": matrix.critical_all_defined() if matrix else None,
            "final_matrix": matrix.snapshot() if matrix else None,
            "buckets": matrix.buckets() if matrix else None,
            "turns": turns, "stopping_decisions": decisions, "validator_failures": failures,
            "document_info": doc_info,
            "llm_calls": self.llm.calls - start_calls,
            "input_tokens": self.llm.input_tokens - start_in,
            "output_tokens": self.llm.output_tokens - start_out,
            "seconds": round((datetime.now() - started).total_seconds(), 1),
            "config": {k: self.cfg[k] for k in ("threshold", "max_questions", "max_asks_per_slot",
                                                 "max_retries", "temperature", "max_tokens")},
            "started": started.isoformat(), "finished": datetime.now().isoformat(),
        }

    def _save(self, session, document):
        """Write the document, session.json and, when there is a matrix, the two read-only views."""
        (self.run_dir / "vision_document.md").write_text(document, encoding="utf-8")
        (self.run_dir / "session.json").write_text(json.dumps(session, indent=2, ensure_ascii=False),
                                                   encoding="utf-8")
        if session["final_matrix"]:                          # the two read-only views (condition A has no matrix)
            (self.run_dir / "vision_document_rup.md").write_text(render_rup(session, document), encoding="utf-8")
            (self.run_dir / "requirements_status.md").write_text(render_status(session), encoding="utf-8")
        self.trace.log(f"Finished: {session['stop_reason']}, {session['questions_asked']} question(s). "
                       f"Output in {self.run_dir}")

    # ------------------------------------------------------------------
    def run(self, idea, answer_fn=None):
        """Run one complete session and return (session record, document text).

        Condition A writes the document straight from the idea. The other conditions loop:
        stopping check -> slot selection -> question -> answer -> interpretation (LLM reply checked in code).
        The loop ends when the stopping rule says so, when no slot can be asked, or when the API keeps failing.
        answer_fn(question, conversation_text) must return the client's answer as text.
        """
        started = datetime.now()
        counters = (self.llm.calls, self.llm.input_tokens, self.llm.output_tokens)
        idea = clean_text(idea)
        self.trace.log(f"Run {self.run_id} started; condition {self.condition}; model {self.llm.model}")
        self.trace.log(f"Initial idea: {idea}")

        if self.condition == "A":                            # direct generation: no questions at all
            document, info = self.direct.generate(idea)
            stop = "api_failures" if info["failed"] else "direct"
            session = self._session(idea, started, counters, stop, 0, None, [], [], [], info)
            self._save(session, document)
            return session, document

        matrix = Matrix()
        matrix.add_turn("Client (initial request)", idea)
        asks = {s: 0 for s in ALL_SLOTS}
        failures, turns, decisions, questions, stop_reason = [], [], [], 0, ""

        def record(n, slot, question, answer, result):
            """Store one turn (updates, matrix after the turn, completeness) and log the progress."""
            failures.extend(result.failures)
            turns.append({"turn": n, "slot": slot, "question": question, "answer": answer,
                          "updates": result.updates, "attempts": result.attempts,
                          "matrix_after": matrix.snapshot(), "completeness": round(matrix.completeness(), 3)})
            self.trace.log(f"t{n:02d} Matrix: {matrix.resolved_count()}/7 resolved ({matrix.completeness():.0%})")

        try:
            result = self.interpreter.interpret(idea, None, matrix, "t00")
            record(0, None, None, idea, result)
            self._check_api()
            while True:
                # One round of the loop: 1 stopping check (code), 2 slot selection (code), 3 question (LLM),
                # 4 answer (client), 5 interpretation (LLM reply checked by code).
                decision = self.checker.check(matrix, questions)
                decisions.append(decision)
                self.trace.save_json(f"t{questions:02d}_stopping_decision.json", decision)
                self._check_api()
                if decision["stop"]:
                    stop_reason = decision["reason"]
                    self.trace.log(f"Stopping check: STOP ({stop_reason})")
                    break
                slot = self.selector.select(matrix, asks)
                if slot is None:
                    stop_reason = "no_askable_slot"
                    self.trace.log("Slot Selector: no slot left to ask about; stopping")
                    break
                questions += 1
                asks[slot] += 1
                step = f"t{questions:02d}"
                self.trace.save_json(f"{step}_selector_to_generator.json",
                                     {"slot": slot, "status": matrix.status(slot), "known": matrix.value(slot),
                                      "asks_so_far": dict(asks)})
                self.trace.log(f"{step} Slot Selector: chose {slot} ({matrix.status(slot)})")
                question = self.questions.generate(slot, matrix, step)
                self._check_api()
                self.trace.save_json(f"{step}_generator_to_user.json", {"question": question})
                self.trace.log(f"{step} Question: {question}")
                answer = self._get_answer(question, matrix, answer_fn)
                self.trace.log(f"{step} Answer: {answer}")
                matrix.add_turn("Analyst", question)
                matrix.add_turn("Client", answer)
                result = self.interpreter.interpret(answer, question, matrix, step)
                record(questions, slot, question, answer, result)
                self._check_api()
        except RunAborted as e:
            stop_reason = "api_failures"
            self.trace.log(f"RUN ABORTED: {e}. Saving the partial record.")

        # If the API is down the document is built from the confirmed notes without calling the LLM.
        document, doc_info = self.documents.generate(idea, matrix, use_llm=(stop_reason != "api_failures"))
        session = self._session(idea, started, counters, stop_reason, questions, matrix, turns, failures,
                                decisions, doc_info)
        self._save(session, document)
        return session, document
