"""Offline tests for the experiment conditions A, B and C (no network, no key)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from test_core import CFG, PROMPTS, FakeLLM, upd                    # noqa: E402
from elicitai.conditions import ConfidenceChecker                   # noqa: E402
from elicitai.config import load_fixed_questions, prompt_fingerprint  # noqa: E402
from elicitai.engine import Engine                                   # noqa: E402
from elicitai.llm import LLMResult                                   # noqa: E402
from elicitai.schema import CORE_SLOTS, Matrix                       # noqa: E402
from elicitai.trace import Trace                                     # noqa: E402


class FakeLLM2(FakeLLM):
    """FakeLLM plus the two extra roles used by the baselines."""

    def __init__(self, *a, confidences=None, **kw):
        super().__init__(*a, **kw)
        self.confidences = list(confidences or [])

    def complete(self, role, system, user, **kw):
        if role == "direct_generator":
            self.calls += 1
            return LLMResult("## Target Users\nStudents.\n\n## Core Functionality\nBooking rooms.")
        if role == "confidence":
            self.calls += 1
            return LLMResult(self.confidences.pop(0) if self.confidences else "")
        return super().complete(role, system, user, **kw)


def conf(n):
    return json.dumps({"confidence": n})


def run(fake, condition, idea, answers, tmp):
    it = iter(answers)
    eng = Engine(fake, CFG, PROMPTS, out_dir=tmp, run_id="t", verbose=False, condition=condition)
    session, doc = eng.run(idea, lambda q, h: next(it))
    return session, doc, eng


class TestConditionA(unittest.TestCase):
    def test_direct_generation_makes_one_call_and_no_matrix(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = FakeLLM2()
            s, doc, eng = run(fake, "A", "build me a booking app", [], tmp)
            self.assertEqual((s["condition"], s["stop_reason"], s["questions_asked"], fake.calls), ("A", "direct", 0, 1))
            self.assertIsNone(s["final_matrix"])
            self.assertIn("## Target Users", doc)
            self.assertIn("**Initial request:** build me a booking app", doc)
            self.assertTrue((eng.run_dir / "trace" / "final_direct_prompt_a1.txt").exists())


class TestConditionB(unittest.TestCase):
    def test_seven_fixed_questions_in_order_and_no_follow_ups(self):
        fixed = load_fixed_questions(ROOT)
        script = {"an app": upd(), "a_persona": upd(target_persona=("UNCLEAR", "somebody"))}   # vague, but never re-asked
        answers = ["a_persona"]
        for slot in CORE_SLOTS[1:]:
            script["a_" + slot] = upd(**{slot: ("DEFINED", "x")})
            answers.append("a_" + slot)
        with tempfile.TemporaryDirectory() as tmp:
            s, doc, _ = run(FakeLLM2(script), "B", "an app", answers, tmp)
            self.assertEqual([t["question"] for t in s["turns"][1:]], [fixed[x] for x in CORE_SLOTS])
            self.assertEqual((s["questions_asked"], s["stop_reason"]), (7, "all_asked"))
            self.assertEqual(s["final_matrix"]["target_persona"]["status"], "UNCLEAR")   # no follow-up in B
            self.assertIn("**Target Users** (partly specified)", doc)


class TestConditionC(unittest.TestCase):
    def test_stops_when_the_llm_says_it_is_confident_even_if_the_matrix_is_incomplete(self):
        script = {"an app": upd(), "a1": upd(target_persona=("DEFINED", "x")), "a2": upd(core_functionality=("DEFINED", "x"))}
        with tempfile.TemporaryDirectory() as tmp:
            s, doc, eng = run(FakeLLM2(script, confidences=[conf(20), conf(45), conf(90)]), "C", "an app", ["a1", "a2"], tmp)
            self.assertEqual((s["questions_asked"], s["stop_reason"]), (2, "confident"))
            self.assertEqual([d["confidence"] for d in s["stopping_decisions"]], [20, 45, 90])
            self.assertFalse(s["critical_all_defined"])                      # a premature stop, by the checklist's measure
            self.assertTrue((eng.run_dir / "trace" / "t02_confidence_response_a1.txt").exists())

    def test_question_cap_when_confidence_stays_low(self):
        order = CORE_SLOTS + CORE_SLOTS                                       # 7 first asks, then the 5 follow-ups needed to reach 12
        script = {"an app": upd(), "vague": [upd(**{s: ("UNCLEAR", "vague")}) for s in order[:12]]}
        with tempfile.TemporaryDirectory() as tmp:
            s, _, _ = run(FakeLLM2(script, confidences=[conf(10)] * 30), "C", "an app", ["vague"] * 12, tmp)
            self.assertEqual((s["questions_asked"], s["stop_reason"]), (12, "max_questions"))

    def test_unusable_confidence_replies_do_not_stop_the_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            checker = ConfidenceChecker(FakeLLM2(confidences=["", "nope", conf(150), "", conf(70)]), PROMPTS, CFG,
                                        Trace(Path(tmp), verbose=False))
            d = checker.check(Matrix(), 3)                                    # "" then "nope": unusable twice
            self.assertEqual((d["stop"], d["confidence"]), (False, None))
            self.assertEqual(checker.check(Matrix(), 3)["confidence"], None)  # 150 is out of range, "" is empty
            d = checker.check(Matrix(), 12)                                   # 70 < 80, but at the cap
            self.assertEqual((d["stop"], d["reason"]), (True, "max_questions"))


class TestFingerprint(unittest.TestCase):
    def test_fingerprint_is_stable_and_ignores_line_endings(self):
        a = prompt_fingerprint(ROOT)
        self.assertEqual(a, prompt_fingerprint(ROOT))
        self.assertEqual(len(a), 12)


if __name__ == "__main__":
    unittest.main()
