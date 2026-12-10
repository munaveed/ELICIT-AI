"""Offline tests for the two read-only views (no network, no key)."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from test_core import CFG, PROMPTS, FakeLLM, upd          # noqa: E402
from elicitai.documents import build_document              # noqa: E402
from elicitai.engine import Engine                          # noqa: E402
from elicitai.schema import ALL_SLOTS, Matrix                # noqa: E402
from elicitai.views import confirmed_prose, render_rup, render_status   # noqa: E402


def session_for(matrix, **kw):
    s = {"run_id": "r1", "condition": "D", "model": "m", "initial_idea": "an app", "questions_asked": 5, "stop_reason": "complete",
         "critical_all_defined": matrix.critical_all_defined(), "final_matrix": matrix.snapshot()}
    s.update(kw)
    return s


def mixed_matrix():
    m = Matrix()
    m.apply_update({"target_persona": {"status": "DEFINED", "value": "two kinds of users"},
                    "platform": {"status": "UNCLEAR", "value": "web or phone, undecided"},
                    "integration_needs": {"status": "EXCLUDED", "value": "no payments in version 1"}})
    return m


class TestViews(unittest.TestCase):
    def test_rup_layout_marks_what_was_never_asked_and_keeps_every_status(self):
        m = mixed_matrix()
        doc = build_document("an app", "## Target Users\nStaff and adopters.", m)
        rup = render_rup(session_for(m), doc)
        for head in ("## 1. Introduction", "## 2. Positioning", "## 3. Stakeholder and User Descriptions", "## 4. Product Overview",
                     "## 5. Product Features", "## 6. Constraints", "## 7. Other Product Requirements", "## 8. Precedence and Priority"):
            self.assertIn(head, rup)
        self.assertEqual(rup.count("Not elicited in this session"), 3)             # 2.1, 2.2 and 8
        self.assertIn("**Target Users** (confirmed): Staff and adopters.", rup)        # the LLM's sentence is reused
        self.assertIn("**Platform** (open, partly specified): web or phone, undecided", rup)
        self.assertIn("**Integrations** (explicitly excluded by the client): no payments in version 1", rup)
        self.assertIn("**Security Rules** (open, not discussed)", rup)
        self.assertIn("Explicitly excluded by the client: Integrations.", rup)
        for s in ALL_SLOTS:                                                           # every topic appears exactly once
            self.assertEqual(rup.count(f"**{__import__('elicitai.schema', fromlist=['HEADINGS']).HEADINGS[s]}**"), 1, s)
        self.assertNotIn("Out of Scope", rup)

    def test_status_sheet(self):
        text = render_status(session_for(mixed_matrix()))
        self.assertIn("| Target Users | Critical | DEFINED | two kinds of users |", text)
        self.assertIn("| Integrations | Important | EXCLUDED | no payments in version 1 |", text)
        self.assertIn("1 confirmed, 1 explicitly excluded, 8 open", text)
        self.assertIn("Scored topics resolved: 2 of 7 (29%)", text)
        self.assertNotIn("No requirement was confirmed", text)

    def test_nothing_confirmed_is_stated_plainly(self):
        text = render_status(session_for(Matrix(), stop_reason="api_failures"))
        self.assertIn("**No requirement was confirmed in this session.**", text)
        self.assertIn("could not be reached", text)

    def test_prose_is_read_back_from_the_document(self):
        m = Matrix()
        m.apply_update({"platform": {"status": "DEFINED", "value": "mobile"}, "data_sources": {"status": "DEFINED", "value": "typed in"}})
        doc = build_document("an app", "## Data Sources\nTyped in by staff.\n\n## Platform\nA phone app.", m)
        self.assertEqual(confirmed_prose(doc), {"Data Sources": "Typed in by staff.", "Platform": "A phone app."})

    def test_engine_writes_the_views_for_d_but_not_for_a(self):
        import test_conditions
        with tempfile.TemporaryDirectory() as tmp:
            engA = Engine(test_conditions.FakeLLM2(), CFG, PROMPTS, out_dir=tmp, run_id="a", verbose=False, condition="A")
            engA.run("an app")
            self.assertTrue((engA.run_dir / "vision_document.md").exists())
            self.assertFalse((engA.run_dir / "vision_document_rup.md").exists())      # no matrix, nothing to arrange
            script = {"an app": upd(), "a_core": upd(core_functionality=("DEFINED", "order and track"))}
            engD = Engine(FakeLLM(script), dict(CFG, max_questions=1), PROMPTS, out_dir=tmp, run_id="d", verbose=False, condition="D")
            engD.run("an app", lambda q, h: "a_core")
            self.assertTrue((engD.run_dir / "vision_document_rup.md").exists())
            self.assertIn("order and track", (engD.run_dir / "vision_document_rup.md").read_text(encoding="utf-8"))
            self.assertTrue((engD.run_dir / "requirements_status.md").exists())


if __name__ == "__main__":
    unittest.main()
