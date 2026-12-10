"""Offline tests for the judge and the metric definitions (no network, no key)."""
import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments"))

import judge                                              # noqa: E402
from elicitai.llm import LLMResult                        # noqa: E402
from elicitai.schema import CORE_SLOTS                    # noqa: E402
from metrics import run_metrics                           # noqa: E402

SLOTS = CORE_SLOTS
KEYS = {s: "REQUIRED" for s in SLOTS}


def topics(**kw):
    """topics(target_persona=("REQUIRED","confirmed","yes"), ...) for all seven slots."""
    return {s: dict(zip(("key", "placement", "matches"), kw[s] if len(kw[s]) == 3 else (*kw[s], "na"))) for s in SLOTS}


def all_required_confirmed(**override):
    base = {s: ("REQUIRED", "confirmed", "yes") for s in SLOTS}
    base.update(override)
    return topics(**base)


class TestValidateJudgment(unittest.TestCase):
    def reply(self, **override):
        t = {s: {"placement": "confirmed", "matches": "yes", "reason": "ok"} for s in SLOTS}
        t.update(override)
        return json.dumps({"topics": t})

    def test_accepts_a_good_reply_and_forces_na_for_unconfirmed_topics(self):
        ok, r = judge.validate_judgment(self.reply(platform={"placement": "unresolved", "matches": "yes"}), KEYS)
        self.assertTrue(ok)
        self.assertEqual(r["platform"]["matches"], "na")

    def test_rejects_bad_replies(self):
        for raw in ["", "nope", '{"topics": {}}',
                    self.reply(platform={"placement": "maybe", "matches": "yes"}),
                    self.reply(platform={"placement": "confirmed", "matches": "na"}),
                    self.reply(platform={"placement": "confirmed"})[:-1]]:
            self.assertFalse(judge.validate_judgment(raw, KEYS)[0], raw)

    def test_na_is_accepted_for_a_confirmed_topic_the_client_did_not_require(self):
        """Seen in the demo: the judge answered 'na' for a confirmed topic whose key status was UNDECIDED or EXCLUDED."""
        keys = dict(KEYS, security_rules="EXCLUDED", integration_needs="UNDECIDED")
        raw = self.reply(security_rules={"placement": "confirmed", "matches": "na", "reason": "x"},
                         integration_needs={"placement": "confirmed", "matches": "no", "reason": "x"})
        ok, r = judge.validate_judgment(raw, keys)
        self.assertTrue(ok)
        self.assertEqual((r["security_rules"]["matches"], r["integration_needs"]["matches"]), ("na", "na"))
        # ... but for a REQUIRED topic, 'na' is still not an answer
        self.assertFalse(judge.validate_judgment(self.reply(platform={"placement": "confirmed", "matches": "na"}), KEYS)[0])


class TestMetrics(unittest.TestCase):
    def test_direct_generation_example_from_the_demo(self):
        """app02, condition A: the document invented a login, assumed a web app, and wrote that
        integrations 'will not' exist although the client had not decided."""
        t = topics(target_persona=("REQUIRED", "confirmed", "yes"),
                   core_functionality=("REQUIRED", "confirmed", "yes"),
                   primary_constraints=("REQUIRED", "confirmed", "no"),
                   data_sources=("REQUIRED", "confirmed", "yes"),
                   platform=("REQUIRED", "confirmed", "no"),
                   security_rules=("EXCLUDED", "confirmed", "no"),
                   integration_needs=("UNDECIDED", "excluded", "na"))
        m = run_metrics(t, "direct", "A")
        self.assertEqual((m["n_correct"], m["n_required"], m["completeness"]), (3, 5, 0.6))
        self.assertEqual(m["wrong_confirmations"], 3)          # constraints and platform contradict, security was not wanted
        self.assertEqual(m["incorrect_exclusions"], 1)         # integrations were undecided, not excluded
        self.assertIsNone(m["premature_stop"])                 # A never stops by itself

    def test_a_good_checklist_run(self):
        t = all_required_confirmed(security_rules=("EXCLUDED", "excluded"), integration_needs=("UNDECIDED", "unresolved"),
                                   platform=("REQUIRED", "confirmed", "yes"))
        t["security_rules"]["key"], t["integration_needs"]["key"] = "EXCLUDED", "UNDECIDED"
        # make exactly five required: persona, core, constraints, data, platform
        m = run_metrics(t, "complete", "D")
        self.assertEqual((m["completeness"], m["wrong_confirmations"], m["incorrect_exclusions"]), (1.0, 0, 0))
        self.assertEqual((m["undecided_left_open"], m["missed_exclusions"], m["premature_stop"]), (1, 0, 0))

    def test_premature_stop_is_a_stop_with_a_critical_topic_not_captured(self):
        t = all_required_confirmed(security_rules=("EXCLUDED", "excluded"), integration_needs=("UNDECIDED", "unresolved"),
                                   core_functionality=("REQUIRED", "confirmed", "partial"))
        self.assertEqual(run_metrics(t, "confident", "C")["premature_stop"], 1)
        self.assertEqual(run_metrics(t, "complete", "D")["premature_stop"], 1)
        self.assertEqual(run_metrics(t, "no_askable_slot", "D")["premature_stop"], 0)   # ran out of questions: not a premature stop
        self.assertIsNone(run_metrics(t, "all_asked", "B")["premature_stop"])

    def test_partial_credit_is_reported_separately(self):
        t = all_required_confirmed(security_rules=("EXCLUDED", "excluded"), integration_needs=("UNDECIDED", "unresolved"),
                                   core_functionality=("REQUIRED", "confirmed", "partial"))
        m = run_metrics(t, "complete", "D")
        self.assertEqual((m["completeness"], m["completeness_partial_credit"]), (0.8, 0.9))

    def test_unresolved_required_topic_is_incomplete_but_not_wrong(self):
        t = all_required_confirmed(security_rules=("EXCLUDED", "excluded"), integration_needs=("UNDECIDED", "unresolved"),
                                   core_functionality=("REQUIRED", "unresolved"))
        m = run_metrics(t, "no_askable_slot", "D")
        self.assertEqual((m["completeness"], m["wrong_confirmations"], m["incorrect_exclusions"]), (0.8, 0, 0))


class FakeJudgeLLM:
    model = "fake-judge"

    def __init__(self, bad=False):
        self.bad, self.calls = bad, 0
        self.consecutive_failures = 0

    def complete(self, role, system, user, **kw):
        self.calls += 1
        if self.bad:
            return LLMResult("not json")
        return LLMResult(json.dumps({"topics": {s: {"placement": "unresolved", "matches": "na", "reason": "x"} for s in SLOTS}}))


class TestJudgeRun(unittest.TestCase):
    def make_runs(self, tmp):
        for name in ("app02_A_t1", "app02_D_t1"):
            d = Path(tmp) / "runs" / name
            d.mkdir(parents=True)
            (d / "vision_document.md").write_text("# System Vision Document\n", encoding="utf-8")
        return Path(tmp) / "runs", Path(tmp) / "out"

    def test_judges_each_run_once_and_can_rejudge(self):
        with tempfile.TemporaryDirectory() as tmp:
            runs, out = self.make_runs(tmp)
            args = ["--runs", str(runs), "--out", str(out)]
            llm = FakeJudgeLLM()
            self.assertEqual(judge.main(args, llm=llm), 0)
            rows = list(csv.DictReader(open(out / "judgments.csv", encoding="utf-8")))
            self.assertEqual(len(rows), 14)                                       # 2 runs x 7 topics
            self.assertEqual({r["key_status"] for r in rows if r["app_id"] == "app02" and r["topic"] == "security_rules"}, {"EXCLUDED"})
            self.assertTrue((out / "judge_raw" / "app02_A_t1_prompt_a1.txt").exists())
            calls = llm.calls
            self.assertEqual(judge.main(args, llm=llm), 0)                        # nothing new to judge
            self.assertEqual(llm.calls, calls)
            self.assertEqual(judge.main(args + ["--rejudge"], llm=llm), 0)        # judge everything again
            self.assertEqual(llm.calls, calls + 2)                                # one more call for each of the two runs

    def test_an_unusable_judge_reply_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            runs, out = self.make_runs(tmp)
            self.assertEqual(judge.main(["--runs", str(runs), "--out", str(out)], llm=FakeJudgeLLM(bad=True)), 1)


class TestSummarize(unittest.TestCase):
    def test_table_and_condition_means(self):
        import summarize
        with tempfile.TemporaryDirectory() as tmp:
            runs, judged = Path(tmp) / "demo", Path(tmp) / "demo_judged"
            runs.mkdir(); judged.mkdir()
            with open(runs / "runs_summary.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["app_id", "condition", "trial", "stop_reason", "questions_asked", "completeness"])
                w.writerow(["app11", "D", 1, "complete", 9, 0.857])
                w.writerow(["app11", "A", 1, "direct", 0, ""])
            with open(judged / "judgments.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["run_id", "topic", "key_status", "placement", "matches"])
                for run in ("app11_D_t1", "app11_A_t1"):
                    for slot in SLOTS:
                        key = "REQUIRED" if slot in SLOTS[:5] else ("EXCLUDED" if slot == "security_rules" else "UNDECIDED")
                        w.writerow([run, slot, key, "confirmed" if key == "REQUIRED" else "unresolved", "yes" if key == "REQUIRED" else "na"])
            text = summarize.summarize(runs)
            self.assertIn("app11_D_t1", text)
            self.assertIn("Mean per condition", text)
            self.assertRegex(text, r"D\s+1\s+1\.00")                    # completeness 5/5 for the single D run


class TestAnswerKeySheet(unittest.TestCase):
    def test_sheet_lists_every_app_and_topic(self):
        import make_fact_sheets
        text = make_fact_sheets.render_keys(make_fact_sheets.load_apps())
        for i in range(1, 13):
            self.assertIn(f"## app{i:02d} -", text)
        self.assertEqual(text.count("| REQUIRED |"), 60)
        self.assertEqual(text.count("| UNDECIDED |"), 12)
        self.assertEqual(text.count("| EXCLUDED |"), 12)


if __name__ == "__main__":
    unittest.main()
