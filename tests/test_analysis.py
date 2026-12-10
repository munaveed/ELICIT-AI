"""Offline tests for the statistics, the analysis and the hand-check tools (no network, no key)."""
import csv
import itertools
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments"))

import analyze                                              # noqa: E402
import handcheck_report as hr                               # noqa: E402
import make_handcheck_sheets as mh                          # noqa: E402
from elicitai.schema import CORE_SLOTS                      # noqa: E402
from stats import cohens_kappa, compare, signed_rank_exact, wilson_ci   # noqa: E402


def brute_force_p(diffs):
    """Reference: enumerate every sign pattern of the observed ranks."""
    from scipy.stats import rankdata
    d = [x for x in diffs if abs(x) > 1e-12]
    r = rankdata([abs(x) for x in d], method="average")
    t_obs = sum(rk for rk, x in zip(r, d) if x > 0)
    mean = sum(r) / 2
    hits = sum(1 for signs in itertools.product([0, 1], repeat=len(d))
               if abs(sum(rk for rk, s in zip(r, signs) if s) - mean) >= abs(t_obs - mean) - 1e-9)
    return hits / 2 ** len(d)


class TestStats(unittest.TestCase):
    def test_smallest_possible_p(self):
        r = signed_rank_exact([0.5] * 10)
        self.assertAlmostEqual(r["p"], 2 / 1024)
        self.assertEqual((r["n"], r["w"]), (10, 0.0))
        self.assertAlmostEqual(signed_rank_exact([1, 2, 3])["p"], 0.25)

    def test_matches_brute_force_including_ties_and_zeros(self):
        rng = random.Random(7)
        for _ in range(25):
            diffs = [rng.choice([-0.4, -0.2, -0.1, 0, 0, 0.1, 0.2, 0.2, 0.4, 0.6]) for _ in range(rng.randint(3, 10))]
            if any(abs(x) > 1e-12 for x in diffs):
                self.assertAlmostEqual(signed_rank_exact(diffs)["p"], brute_force_p(diffs), msg=str(diffs))

    def test_no_differences(self):
        self.assertEqual(signed_rank_exact([0, 0, 0])["p"], 1.0)

    def test_compare_counts_wins_ties_losses(self):
        d = {"a": 1.0, "b": 0.5, "c": 0.2}
        o = {"a": 0.5, "b": 0.5, "c": 0.9}
        hi = compare(d, o, higher_is_better=True)
        self.assertEqual((hi["d_better"], hi["ties"], hi["d_worse"], hi["n"]), (1, 1, 1, 2))
        lo = compare(d, o, higher_is_better=False)
        self.assertEqual((lo["d_better"], lo["d_worse"]), (1, 1))

    def test_kappa_and_wilson(self):
        self.assertAlmostEqual(cohens_kappa(list("aabb"), list("aabb")), 1.0)
        self.assertAlmostEqual(cohens_kappa(list("aabb"), list("abab")), 0.0)
        lo, hi = wilson_ci(8, 10)
        self.assertTrue(0.4 < lo < 0.8 < hi < 0.98)


KEYS = ["REQUIRED"] * 5 + ["EXCLUDED", "UNDECIDED"]


def write_experiment(root, app_ids, behaviour):
    """behaviour[cond] = (placement/matches per topic list, stop_reason, questions, confidence)."""
    runs, judged = Path(root) / "raw", Path(root) / "processed"
    runs.mkdir(); judged.mkdir()
    sm = open(runs / "runs_summary.csv", "w", newline="", encoding="utf-8")
    jm = open(judged / "judgments.csv", "w", newline="", encoding="utf-8")
    sw = csv.writer(sm); jw = csv.writer(jm)
    sw.writerow(["app_id", "condition", "trial", "stop_reason", "questions_asked", "completeness"])
    jw.writerow(["run_id", "app_id", "condition", "trial", "topic", "key_status", "placement", "matches", "reason"])
    for app in app_ids:
        for cond, (verdicts, stop, q, conf) in behaviour.items():
            rid = f"{app}_{cond}_t1"
            sw.writerow([app, cond, 1, stop, q, 0.5])
            for slot, key, (pl, ma) in zip(CORE_SLOTS, KEYS, verdicts):
                jw.writerow([rid, app, cond, 1, slot, key, pl, ma, "x"])
            d = runs / rid
            d.mkdir()
            (d / "vision_document.md").write_text(f"# Document {rid}\n", encoding="utf-8")
            turns = [{"turn": 0, "slot": None, "question": None, "answer": "idea", "updates": {}}]
            turns += [{"turn": 1, "slot": "target_persona", "question": "Who?", "answer": "Me.", "updates": {"target_persona": {"status": "DEFINED", "value": "me"}}},
                      {"turn": 2, "slot": "platform", "question": "Where?", "answer": "No idea.", "updates": None}]
            (d / "session.json").write_text(json.dumps({"run_id": rid, "condition": cond, "turns": turns,
                                                        "stopping_decisions": [{"confidence": conf}]}), encoding="utf-8")
    sm.close(); jm.close()
    return runs, judged


Y, P, N = ("confirmed", "yes"), ("confirmed", "partial"), ("confirmed", "no")
U, X, NA = ("unresolved", "na"), ("excluded", "na"), ("absent", "na")
BEHAVIOUR = {
    "A": ([N, N, N, N, N, N, X], "direct", 0, None),                       # completeness 0, invents things
    "B": ([Y, U, Y, U, U, X, U], "all_asked", 7, None),                    # completeness 0.4
    "C": ([Y, P, Y, Y, P, X, U], "confident", 7, 90),                      # core only partial: a premature stop
    "D": ([Y, Y, Y, Y, P, X, U], "complete", 9, None),                     # completeness 0.8, nothing wrong
}


class TestAnalyze(unittest.TestCase):
    def test_full_analysis_on_a_synthetic_experiment(self):
        with tempfile.TemporaryDirectory() as tmp:
            runs, judged = write_experiment(tmp, [f"app{i:02d}" for i in range(1, 11)], BEHAVIOUR)
            res = analyze.analyze(runs, judged, Path(tmp) / "out")
            t = {r["id"]: r for r in res["tests"]}
            for tid in ("T1", "T2", "T3", "T4"):
                self.assertAlmostEqual(t[tid]["p"], 2 / 1024, msg=tid)
                self.assertEqual(t[tid]["verdict"], "significant at 0.0125", tid)
            self.assertEqual((t["T1"]["d_better"], t["T2"]["d_better"], t["T3"]["d_better"]), (10, 10, 10))
            self.assertEqual((t["T4"]["d_better"], t["T4"]["d_worse"]), (0, 10))      # D asks more questions than C
            self.assertAlmostEqual(res["means"][("completeness", "D")]["app01"], 0.8)
            self.assertAlmostEqual(res["means"][("completeness", "B")]["app01"], 0.4)
            self.assertEqual(res["means"][("premature_stop", "C")]["app01"], 1)
            self.assertEqual(res["means"][("premature_stop", "D")]["app01"], 0)
            self.assertEqual(res["means"][("premature_stop_lenient", "C")]["app01"], 0)   # partial counts as captured
            self.assertEqual(res["means"][("incorrect_exclusions", "A")]["app01"], 1)     # A excluded the undecided topic
            for name in ("analysis_report.md", "tests.csv", "per_run_metrics.csv", "descriptives.csv"):
                self.assertTrue((Path(tmp) / "out" / name).exists(), name)
            text = (Path(tmp) / "out" / "analysis_report.md").read_text(encoding="utf-8")
            self.assertIn("Confirmatory tests", text)
            self.assertIn("0.0125", text)

    def test_ties_can_make_the_threshold_unreachable(self):
        with tempfile.TemporaryDirectory() as tmp:
            same = dict(BEHAVIOUR)
            same["C"] = BEHAVIOUR["D"]
            runs, judged = write_experiment(tmp, [f"app{i:02d}" for i in range(1, 11)], same)
            res = analyze.analyze(runs, judged, Path(tmp) / "out")
            t3 = {r["id"]: r for r in res["tests"]}["T3"]
            self.assertEqual((t3["n_differing"], t3["p"]), (0, 1.0))
            self.assertIn("cannot reach", t3["verdict"])


class TestHandcheck(unittest.TestCase):
    def build(self, tmp):
        runs, judged = write_experiment(tmp, [f"app{i:02d}" for i in range(1, 7)], BEHAVIOUR)
        out = Path(tmp) / "hc"
        info = mh.make_sheets(runs, judged, out, seed=1)
        return out, info

    def test_sheets_are_blind_and_have_the_promised_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            out, info = self.build(tmp)
            self.assertEqual((info["judge_items"], info["judge_docs"]), (112, 16))
            self.assertEqual(len(list((out / "judge_docs").glob("H*.md"))), 16)
            header = next(csv.reader(open(out / "judge_check_A.csv", encoding="utf-8-sig")))
            self.assertNotIn("condition", header)
            self.assertNotIn("run_id", header)
            verdicts = list(csv.DictReader(open(out / "judge_verdicts_DO_NOT_OPEN_YET.csv", encoding="utf-8-sig")))
            self.assertEqual(Counter_len(verdicts, "condition"), {"A": 28, "B": 28, "C": 28, "D": 28})
            labels = list(csv.DictReader(open(out / "label_check_A.csv", encoding="utf-8-sig")))
            self.assertEqual(len(labels), info["label_items"])
            self.assertEqual(len({r["item"] for r in labels}), len(labels))
            system = list(csv.DictReader(open(out / "label_system_DO_NOT_OPEN_YET.csv", encoding="utf-8-sig")))
            self.assertEqual({r["system_label"] for r in system}, {"DEFINED", "NONE"})
            self.assertEqual({r["condition"] for r in system}, {"B", "C", "D"})

    def test_merge_and_report_for_the_judge(self):
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = self.build(tmp)
            verdicts = hr.read(out / "judge_verdicts_DO_NOT_OPEN_YET.csv")
            for who in "AB":                                           # both humans copy the judge, except human B on one item
                rows = hr.read(out / f"judge_check_{who}.csv")
                for r, v in zip(rows, verdicts):
                    r["placement"], r["matches"] = v["judge_placement"], v["judge_matches"]
                if who == "B":
                    rows[0]["placement"], rows[0]["matches"] = ("absent", "na") if rows[0]["placement"] != "absent" else ("unresolved", "na")
                hr.write(out / f"judge_check_{who}.csv", rows)
            merged = hr.judge_merge(out / "judge_check_A.csv", out / "judge_check_B.csv", out / "merged.csv")
            self.assertEqual([r["agreed"] for r in merged].count("FALSE"), 1)
            with self.assertRaises(SystemExit):                        # the disagreement is not settled yet
                hr.judge_report(out / "merged.csv", out / "judge_verdicts_DO_NOT_OPEN_YET.csv")
            rows = hr.read(out / "merged.csv")
            for r in rows:
                if r["agreed"] == "FALSE":
                    r["final_placement"], r["final_matches"] = r["a_placement"], r["a_matches"]
            hr.write(out / "merged.csv", rows)
            rep = hr.judge_report(out / "merged.csv", out / "judge_verdicts_DO_NOT_OPEN_YET.csv")
            self.assertEqual(rep["placement_agreement"], 1.0)           # the final answers equal the judge's everywhere
            self.assertEqual(rep["disagreements"], [])

    def test_label_report_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            human = ["DEFINED"] * 4 + ["UNCLEAR"] * 4 + ["NONE", "EXCLUDED"]
            system = ["DEFINED", "DEFINED", "DEFINED", "UNCLEAR"] + ["DEFINED", "DEFINED", "UNCLEAR", "UNCLEAR"] + ["NONE", "EXCLUDED"]
            hr.write(tmp / "m.csv", [{"item": f"L{i}", "slot": "x", "question": "q", "answer": "a", "a_label": h, "b_label": h, "agreed": "TRUE", "final_label": h}
                                     for i, h in enumerate(human)])
            hr.write(tmp / "s.csv", [{"item": f"L{i}", "run_id": "r", "condition": "D", "turn": 1, "system_label": s} for i, s in enumerate(system)])
            rep = hr.label_report(tmp / "m.csv", tmp / "s.csv")
            self.assertAlmostEqual(rep["accuracy"], 0.7)
            self.assertEqual((rep["false_defined"], rep["n_not_defined"]), (2, 6))    # two UNCLEAR answers wrongly labelled DEFINED


def Counter_len(rows, key):
    from collections import Counter
    return dict(Counter(r[key] for r in rows))


if __name__ == "__main__":
    unittest.main()
