import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))
import collect_example as c  # noqa: E402


class PackagingTests(unittest.TestCase):
    def test_collect_sorts_trace_files(self):
        t = Path(tempfile.mkdtemp())
        run = t / "runs" / "r1"
        (run / "trace").mkdir(parents=True)
        for n in ["t00_interpreter_prompt_a1.txt", "t00_interpreter_response_a1.txt",
                  "t00_interpreter_to_matrix.json", "t01_fixed_question.txt"]:
            (run / "trace" / n).write_text("x")
        for n in ["session.json", "vision_document.md", "run.log"]:
            (run / n).write_text("x")
        counts = c.collect(run, t / "ex")
        self.assertEqual(counts, {"prompts": 1, "llm_responses": 1, "intermediate": 2, "logs": 1, "output": 2})
        self.assertEqual(c.newest_run(t / "runs").name, "r1")

    def test_run_all_has_every_stage_and_crlf(self):
        raw = (ROOT / "run_all.bat").read_bytes()
        self.assertIn(b"\r\n", raw)
        self.assertNotIn(b"\n", raw.replace(b"\r\n", b""))
        for word in (b"--check", b"call run.bat", b"collect_example", b"run_experiment_demo.bat", b"run_analysis.bat"):
            self.assertIn(word, raw)


if __name__ == "__main__":
    unittest.main()
