"""Offline tests: no network and no API key needed.
Run from the project folder:   python -m unittest discover -s tests -v   (PYTHONPATH=src)
A scripted FakeLLM stands in for the real model, so these tests check the decisions made by
the conventional code: validation, slot selection, stopping, document buckets, error handling."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from elicitai.config import load_config, load_prompts            # noqa: E402
from elicitai.documents import build_document, check_sections, fallback_body   # noqa: E402
from elicitai.engine import Engine                                # noqa: E402
from elicitai.interpreter import AnswerInterpreter, validate_update   # noqa: E402
from elicitai.llm import LLMResult                                # noqa: E402
from elicitai.questions import first_question                     # noqa: E402
from elicitai.schema import ALL_SLOTS, Matrix                     # noqa: E402
from elicitai.selector import SlotSelector                        # noqa: E402
from elicitai.stopping import StoppingConditionChecker            # noqa: E402
from elicitai.trace import Trace                                  # noqa: E402

CFG = load_config(ROOT)
PROMPTS = load_prompts(ROOT)


def upd(**slots):
    """Build a JSON reply the way the LLM should: upd(platform=("DEFINED", "mobile"))"""
    return json.dumps({"updates": {s: {"status": st, "value": v} for s, (st, v) in slots.items()}})


class FakeLLM:
    """Replays a script. `script` maps the user's text to the Answer Interpreter's reply
    (a string, or a list of strings used in order)."""
    model = "fake-model"

    def __init__(self, script=None, fail_all=False, bad_document=False):
        self.script, self.fail_all, self.bad_document = script or {}, fail_all, bad_document
        self.calls = self.input_tokens = self.output_tokens = self.consecutive_failures = 0

    def complete(self, role, system, user, json_mode=False, temperature=0.0, max_tokens=0):
        self.calls += 1
        if self.fail_all:
            self.consecutive_failures += 1
            return LLMResult("", error="simulated network failure")
        self.consecutive_failures = 0
        if role == "answer_interpreter":
            text = user.split("USER'S TEXT: ", 1)[1].split("\nReturn the checklist", 1)[0]
            reply = self.script[text]
            return LLMResult(reply.pop(0) if isinstance(reply, list) else reply)
        if role == "question_generator":
            slot = user.split("TARGET SLOT: ", 1)[1].split(" ", 1)[0]
            return LLMResult(f"Question about {slot}?")
        if role == "document_generator":
            if self.bad_document:
                return LLMResult("## Wrong Heading\nsomething")
            facts = user.split("(heading: facts)\n", 1)[1].split("\n\n")[0].strip().splitlines()
            return LLMResult("\n\n".join("## " + f.split(": ", 1)[0] + "\n" + f.split(": ", 1)[1] for f in facts))
        raise AssertionError("unexpected role " + role)


def run_engine(fake, idea, answers, tmp):
    it = iter(answers)
    engine = Engine(fake, CFG, PROMPTS, out_dir=tmp, run_id="test", verbose=False)
    session, doc = engine.run(idea, lambda q, history: next(it))
    return session, doc, engine


class TestValidator(unittest.TestCase):
    def test_accepts_good_updates(self):
        self.assertTrue(validate_update(upd(platform=("DEFINED", "mobile")))[0])
        self.assertTrue(validate_update(upd(integration_needs=("EXCLUDED", "no payments in v1")))[0])
        self.assertTrue(validate_update('{"updates": {}}')[0])

    def test_rejects_bad_updates(self):
        for raw in ["", "not json", '{"nope": 1}',
                    upd(budget=("DEFINED", "x")),                          # unknown slot
                    upd(platform=("DONE", "x")),                           # illegal status
                    '{"updates": {"platform": {"status": "DEFINED", "value": 5}}}',
                    upd(target_persona=("EXCLUDED", "nobody"))]:           # critical cannot be excluded
            self.assertFalse(validate_update(raw)[0], raw)


class TestMatrix(unittest.TestCase):
    def test_missing_update_never_erases(self):
        m = Matrix()
        m.apply_update({"platform": {"status": "DEFINED", "value": "web"}})
        m.apply_update({"platform": {"status": "MISSING", "value": ""}})
        self.assertEqual(m.status("platform"), "DEFINED")

    def test_excluded_counts_as_resolved_but_unclear_does_not(self):
        m = Matrix()
        m.apply_update({"integration_needs": {"status": "EXCLUDED", "value": "no payments"},
                        "security_rules": {"status": "UNCLEAR", "value": "login"}})
        self.assertEqual(m.resolved_count(), 1)

    def test_unresolved_is_never_in_the_excluded_bucket(self):
        m = Matrix()
        m.apply_update({"security_rules": {"status": "UNCLEAR", "value": "login"},
                        "integration_needs": {"status": "EXCLUDED", "value": "no payments"}})
        b = m.buckets()
        self.assertEqual([i["slot"] for i in b["excluded"]], ["integration_needs"])
        self.assertIn("security_rules", [i["slot"] for i in b["unresolved"]])
        self.assertIn("theming_preferences", [i["slot"] for i in b["unresolved"]])


class TestSelectorAndStopping(unittest.TestCase):
    def test_selector_order_and_skip(self):
        sel, m, asks = SlotSelector(CFG), Matrix(), {s: 0 for s in ALL_SLOTS}
        self.assertEqual(sel.select(m, asks), "target_persona")
        m.apply_update({"core_functionality": {"status": "UNCLEAR", "value": "x"}})
        self.assertEqual(sel.select(m, asks), "core_functionality")        # UNCLEAR before MISSING
        for s in ("target_persona", "core_functionality", "primary_constraints"):
            m.apply_update({s: {"status": "DEFINED", "value": "x"}})
        m.apply_update({"security_rules": {"status": "UNCLEAR", "value": "x"}})
        self.assertEqual(sel.select(m, asks), "security_rules")
        asks["security_rules"] = 2
        self.assertEqual(sel.select(m, asks), "data_sources")              # asked twice: skipped
        for s in ("data_sources", "platform", "integration_needs"):
            asks[s] = 2
        self.assertIsNone(sel.select(m, asks))                             # Nice-to-have never asked

    def test_stopping_rule(self):
        chk, m = StoppingConditionChecker(CFG), Matrix()
        for s in ("target_persona", "core_functionality", "primary_constraints", "data_sources", "platform"):
            m.apply_update({s: {"status": "DEFINED", "value": "x"}})
        self.assertFalse(chk.check(m, 5)["stop"])                          # 5/7 = 71%
        m.apply_update({"integration_needs": {"status": "EXCLUDED", "value": "none"}})
        self.assertEqual(chk.check(m, 5)["reason"], "complete")            # EXCLUDED counts: 6/7 = 86%
        self.assertEqual(chk.check(Matrix(), 12)["reason"], "max_questions")

    def test_critical_slots_are_a_hard_gate(self):
        chk, m = StoppingConditionChecker(CFG), Matrix()
        for s in ("data_sources", "platform", "security_rules", "integration_needs", "target_persona"):
            m.apply_update({s: {"status": "DEFINED", "value": "x"}})
        m.apply_update({"core_functionality": {"status": "DEFINED", "value": "x"}})   # 6/7 but constraints open
        self.assertFalse(chk.check(m, 3)["stop"])


class TestHelpers(unittest.TestCase):
    def test_first_question(self):
        self.assertEqual(first_question("Who uses it? And what platform?"), "Who uses it?")
        self.assertEqual(first_question("Who uses it"), "Who uses it?")
        self.assertEqual(first_question("   "), "")

    def test_section_check_and_fallback(self):
        m = Matrix()
        m.apply_update({"platform": {"status": "DEFINED", "value": "mobile"}})
        self.assertTrue(check_sections("## Platform\nMobile.", m)[0])
        self.assertFalse(check_sections("## Platform\nx\n\n## Data Sources\ny", m)[0])   # extra heading
        self.assertFalse(check_sections("", m)[0])
        self.assertIn("## Platform\nmobile", fallback_body(m))

    def test_document_has_three_buckets(self):
        m = Matrix()
        m.apply_update({"platform": {"status": "DEFINED", "value": "mobile"},
                        "integration_needs": {"status": "EXCLUDED", "value": "no payments in v1"},
                        "security_rules": {"status": "UNCLEAR", "value": "login needed"}})
        doc = build_document("idea", "## Platform\nMobile.", m)
        excluded = doc.split("## Explicitly Excluded")[1].split("## Unresolved")[0]
        self.assertIn("no payments in v1", excluded)
        self.assertNotIn("Security Rules", excluded)                       # unresolved is not excluded
        self.assertIn("**Security Rules** (partly specified)", doc.split("## Unresolved")[1])
        self.assertNotIn("Out of Scope", doc)


class TestInterpreterRetry(unittest.TestCase):
    def test_retry_recovers_then_fails_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            trace = Trace(Path(tmp), verbose=False)
            good = upd(platform=("DEFINED", "web"))
            m = Matrix()
            res = AnswerInterpreter(FakeLLM({"idea": ["", "garbage", good]}), PROMPTS, CFG, trace).interpret("idea", None, m, "t00")
            self.assertEqual((res.attempts, len(res.failures), m.status("platform")), (3, 2, "DEFINED"))
            m2 = Matrix()
            res2 = AnswerInterpreter(FakeLLM({"idea": ["", "", ""]}), PROMPTS, CFG, trace).interpret("idea", None, m2, "t01")
            self.assertIsNone(res2.updates)
            self.assertTrue(all(m2.status(s) == "MISSING" for s in ALL_SLOTS))


class TestFullRuns(unittest.TestCase):
    def test_walkthrough_matches_the_report_table(self):
        script = {
            "build me an app like Uber Eats": upd(core_functionality=("UNCLEAR", "food ordering and delivery")),
            "A_core": upd(core_functionality=("DEFINED", "browse, order, tracking")),
            "A_persona": upd(target_persona=("DEFINED", "customers, restaurants, drivers")),
            "A_constraints": upd(primary_constraints=("DEFINED", "3 months, 2 devs")),
            "A_data": upd(data_sources=("DEFINED", "restaurants enter menus")),
            "A_platform": upd(platform=("DEFINED", "mobile")),
            "A_login1": upd(security_rules=("UNCLEAR", "login needed, method not given")),
            "A_login2": upd(security_rules=("DEFINED", "email/password, 3 account types")),
        }
        answers = ["A_core", "A_persona", "A_constraints", "A_data", "A_platform", "A_login1", "A_login2"]
        with tempfile.TemporaryDirectory() as tmp:
            s, doc, eng = run_engine(FakeLLM(script), "build me an app like Uber Eats", answers, tmp)
            self.assertEqual([t["slot"] for t in s["turns"][1:]],
                             ["core_functionality", "target_persona", "primary_constraints", "data_sources",
                              "platform", "security_rules", "security_rules"])
            self.assertEqual((s["questions_asked"], s["stop_reason"], s["completeness"]), (7, "complete", 0.857))
            self.assertEqual([t["completeness"] for t in s["turns"]], [0.0, 0.143, 0.286, 0.429, 0.571, 0.714, 0.714, 0.857])
            self.assertIn("**Integrations** (not discussed)", doc)         # unresolved, NOT excluded
            self.assertEqual(s["buckets"]["excluded"], [])
            for name in ("run.log", "session.json", "vision_document.md", "trace/t00_interpreter_prompt_a1.txt",
                         "trace/t01_question_prompt.txt", "trace/t07_stopping_decision.json",
                         "trace/final_generator_prompt_a1.txt"):
                self.assertTrue((eng.run_dir / name).exists(), name)

    def test_explicit_exclusion_is_kept_and_counts_as_resolved(self):
        idea = "Uber Eats clone, no payments in version 1"
        script = {
            idea: upd(core_functionality=("UNCLEAR", "food delivery"), integration_needs=("EXCLUDED", "no payments in version 1")),
            "A_core": upd(core_functionality=("DEFINED", "order and track")),
            "A_persona": upd(target_persona=("DEFINED", "customers")),
            "A_constraints": upd(primary_constraints=("DEFINED", "3 months")),
            "A_data": upd(data_sources=("DEFINED", "menus by hand")),
            "A_platform": upd(platform=("DEFINED", "mobile")),
        }
        with tempfile.TemporaryDirectory() as tmp:
            s, doc, _ = run_engine(FakeLLM(script), idea, ["A_core", "A_persona", "A_constraints", "A_data", "A_platform"], tmp)
            self.assertEqual((s["questions_asked"], s["stop_reason"], s["completeness"]), (5, "complete", 0.857))
            self.assertEqual([i["slot"] for i in s["buckets"]["excluded"]], ["integration_needs"])
            self.assertIn("no payments in version 1", doc.split("## Explicitly Excluded")[1].split("## Unresolved")[0])
            self.assertIn("**Security Rules** (not discussed)", doc)

    def test_undecided_answers_stay_unresolved_and_are_never_excluded(self):
        script = {
            "an app": upd(),
            "A_core": upd(core_functionality=("DEFINED", "x")), "A_persona": upd(target_persona=("DEFINED", "x")),
            "A_constraints": upd(primary_constraints=("DEFINED", "x")), "A_data": upd(data_sources=("DEFINED", "x")),
            "A_platform": upd(platform=("DEFINED", "x")),
            "A_vague": upd(security_rules=("UNCLEAR", "not sure about login")),
            "A_maybe": upd(integration_needs=("UNCLEAR", "maybe payments")),
        }
        answers = ["A_core", "A_persona", "A_constraints", "A_data", "A_platform"] + ["A_vague"] * 2 + ["A_maybe"] * 2
        with tempfile.TemporaryDirectory() as tmp:
            s, doc, _ = run_engine(FakeLLM(script), "an app", answers, tmp)
            self.assertEqual((s["questions_asked"], s["stop_reason"]), (9, "no_askable_slot"))   # 2 asks per slot, then skipped
            self.assertEqual(s["buckets"]["excluded"], [])
            self.assertIn("**Security Rules** (partly specified): not sure about login", doc)
            self.assertIn("**Integrations** (partly specified): maybe payments", doc)
            self.assertIn("_None._", doc.split("## Explicitly Excluded")[1].split("## Unresolved")[0])

    def test_api_failures_abort_and_save_the_partial_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            s, doc, eng = run_engine(FakeLLM(fail_all=True), "an app", [], tmp)
            self.assertEqual(s["stop_reason"], "api_failures")
            self.assertTrue((eng.run_dir / "session.json").exists())
            self.assertIn("## Unresolved Requirements", doc)

    def test_bad_document_reply_falls_back_to_the_confirmed_notes(self):
        script = {"an app": upd(platform=("DEFINED", "mobile only"))}
        with tempfile.TemporaryDirectory() as tmp:
            m = Matrix()
            m.apply_update({"platform": {"status": "DEFINED", "value": "mobile only"}})
            eng = Engine(FakeLLM(script, bad_document=True), CFG, PROMPTS, out_dir=tmp, run_id="t", verbose=False)
            doc, info = eng.documents.generate("an app", m)
            self.assertTrue(info["fallback"])
            self.assertEqual(info["attempts"], 2)
            self.assertIn("mobile only", doc)


class TestDocumentRetryPrompt(unittest.TestCase):
    def test_retry_tells_the_llm_why_and_lists_the_headings(self):
        seen = []

        class Spy(FakeLLM):
            def complete(self, role, system, user, **kw):
                if role == "document_generator":
                    seen.append(user)
                return super().complete(role, system, user, **kw)

        m = Matrix()
        m.apply_update({"platform": {"status": "DEFINED", "value": "mobile only"}})
        with tempfile.TemporaryDirectory() as tmp:
            eng = Engine(Spy({}, bad_document=True), CFG, PROMPTS, out_dir=tmp, run_id="t", verbose=False)
            eng.documents.generate("an app", m)
        self.assertEqual(len(seen), 2)
        self.assertNotIn("was rejected", seen[0])
        self.assertIn("was rejected", seen[1])
        self.assertIn("exactly these section headings and no others: Platform", seen[1])


class TestCommandLine(unittest.TestCase):
    def test_entry_point_runs_and_reports_a_missing_key(self):
        """python -m elicitai.cli must actually run (run.bat depends on it) and exit with code 2
        when no API key is configured."""
        import os
        import subprocess
        env = dict(os.environ, PYTHONPATH=str(ROOT / "src"), LLM_API_KEY="")
        done = subprocess.run([sys.executable, "-m", "elicitai.cli", "--check"], env=env,
                              capture_output=True, text=True, cwd=str(ROOT))
        self.assertEqual(done.returncode, 2)
        self.assertIn("no API key", done.stdout)


if __name__ == "__main__":
    unittest.main()
