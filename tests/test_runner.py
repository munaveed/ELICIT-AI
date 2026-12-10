"""Offline tests for the experiment runner (plan, resume, failure handling). No network, no key."""
import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments"))

import make_fact_sheets                                   # noqa: E402
import run_experiment as rx                                # noqa: E402
from elicitai.llm import LLMResult                         # noqa: E402


class EchoLLM:
    """Answers every role with something harmless, so the runner's plumbing can be tested."""
    model = "echo-model"

    def __init__(self, fail=False):
        self.fail = fail
        self.calls = self.input_tokens = self.output_tokens = self.consecutive_failures = 0

    def complete(self, role, system, user, **kw):
        self.calls += 1
        if self.fail:
            self.consecutive_failures += 1
            return LLMResult("", error="simulated outage")
        self.consecutive_failures = 0
        return LLMResult({"answer_interpreter": '{"updates": {}}', "question_generator": "What about that?",
                          "client_simulator": "I am not sure.", "direct_generator": "## Target Users\nSomeone.",
                          "confidence": '{"confidence": 100}'}.get(role, ""))


class TestAppsAndSheets(unittest.TestCase):
    def test_every_app_has_a_balanced_key_and_a_fact_sheet(self):
        apps = make_fact_sheets.load_apps()
        self.assertEqual(len(apps), 12)
        self.assertEqual(len({a["id"] for a in apps}), 12)
        self.assertEqual(sorted(a["id"] for a in apps if a["role"] == "test"), [f"app{i:02d}" for i in range(1, 11)])
        self.assertEqual(sorted(a["id"] for a in apps if a["role"] == "demo"), ["app11", "app12"])
        for a in apps:
            st = [t["status"] for t in a["topics"].values()]
            self.assertEqual((st.count("REQUIRED"), st.count("UNDECIDED"), st.count("EXCLUDED")), (5, 1, 1), a["id"])
            sheet = make_fact_sheets.render(a)
            self.assertIn("(NOT WANTED)", sheet)
            self.assertIn("(UNDECIDED)", sheet)
            for t in a["topics"].values():                       # the sheet never contains a REQUIRED topic's full fact twice
                if t["status"] == "REQUIRED" and t.get("details"):
                    self.assertIn(t["details"], sheet)


class TestAppRoles(unittest.TestCase):
    def plan_size(self, extra):
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rx.main(["--plan"] + extra, llm=EchoLLM())
        return buf.getvalue().splitlines()[0]

    def test_full_run_uses_only_test_apps_and_the_demo_only_demo_apps(self):
        self.assertIn("120 runs planned: 10 app(s) x 4 condition(s) x 3 trial(s)", self.plan_size([]))
        self.assertIn("8 runs planned: 2 app(s) x 4 condition(s) x 1 trial(s)", self.plan_size(["--demo"]))

    def test_demo_apps_are_never_in_the_experiment_plan(self):
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rx.main(["--plan"], llm=EchoLLM())
        self.assertNotIn("app11", buf.getvalue())
        self.assertNotIn("app12", buf.getvalue())


class TestPlan(unittest.TestCase):
    def test_plan_size_and_rotation(self):
        ids = [f"app{i:02d}" for i in range(1, 11)]
        plan = rx.build_plan(ids, list("ABCD"), 3)
        self.assertEqual(len(plan), 120)
        self.assertEqual(len(set(plan)), 120)
        first_per_app = [plan[i][1] for i in range(0, 40, 4)]                      # trial 1: first condition of each app
        self.assertEqual(first_per_app[:5], ["A", "B", "C", "D", "A"])
        for cond in "ABCD":                                                         # balanced: 30 groups, each condition first 7 or 8 times
            self.assertIn(sum(1 for i in range(0, 120, 4) if plan[i][1] == cond), (7, 8))


class TestRunner(unittest.TestCase):
    def test_runs_are_saved_skipped_on_resume_and_retried_on_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = ["--apps", "app01", "--trials", "1", "--out", tmp]
            llm = EchoLLM()
            self.assertEqual(rx.main(args + ["--allow-changes"], llm=llm), 0)
            for name in ("app01_A_t1", "app01_B_t1", "app01_C_t1", "app01_D_t1"):
                self.assertTrue((Path(tmp) / name / "session.json").exists(), name)
            rows = list(csv.DictReader(open(Path(tmp) / "runs_summary.csv", encoding="utf-8")))
            self.assertEqual(sorted(r["condition"] for r in rows), ["A", "B", "C", "D"])
            self.assertEqual({r["model"] for r in rows}, {"echo-model"})
            calls = llm.calls
            self.assertEqual(rx.main(args + ["--allow-changes"], llm=llm), 0)       # resume: nothing left to do
            self.assertEqual(llm.calls, calls)

    def test_failed_runs_are_reported_then_retried(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = ["--apps", "app02", "--trials", "1", "--conditions", "D", "--out", tmp, "--allow-changes"]
            self.assertEqual(rx.main(args, llm=EchoLLM(fail=True)), 1)              # run fails: exit code 1
            s = json.loads((Path(tmp) / "app02_D_t1" / "session.json").read_text(encoding="utf-8"))
            self.assertEqual(s["stop_reason"], "api_failures")
            self.assertEqual(rx.main(args, llm=EchoLLM()), 1)                       # no retry requested: stays failed
            self.assertEqual(rx.main(args + ["--retry-failed"], llm=EchoLLM()), 0)  # retried successfully
            s = json.loads((Path(tmp) / "app02_D_t1" / "session.json").read_text(encoding="utf-8"))
            self.assertNotEqual(s["stop_reason"], "api_failures")

    def test_three_failed_runs_in_a_row_stop_the_experiment(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = rx.main(["--apps", "app01,app02", "--trials", "1", "--out", tmp, "--allow-changes"], llm=EchoLLM(fail=True))
            self.assertEqual(code, 1)
            self.assertEqual(len(list(Path(tmp).glob("*/session.json"))), 3)         # stopped after the third


if __name__ == "__main__":
    unittest.main()
