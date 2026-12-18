#!/usr/bin/env python3
"""Unit tests for the Staff (L6) Interview Story Bank Readiness Scorer."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from score_stories import (
    REQUIRED_COMPETENCIES,
    evaluate_bank,
    evaluate_story,
    main,
)


def make_strong_story(story_id: str, competencies: list[str]) -> dict:
    return {
        "id": story_id,
        "title": f"Cross-team initiative {story_id}",
        "teams_involved": 3,
        "competencies": competencies,
        "metrics": [
            "Reduced p99 latency by 45% (220ms to 121ms)",
            "Cut P1 incident rate from 4 per quarter to 0",
        ],
        "alternatives_considered": [
            "Option A: Tactical single-service patch",
            "Option B: Phased platform boundary extraction",
        ],
        "tradeoff_rationale": "Chose Option B to remove cross-team deploy coupling while keeping rollback reversible via feature flags.",
        "alignment_actions": [
            "Authored RFC and aligned 3 engineering managers on shared SLOs",
            "Ran a 3-day spike with the skeptical partner team to prove parity",
        ],
        "rollback_or_failure_reflection": "Initial canary exposed a cache key mismatch; rolled back via flag in 4 minutes and added automated parity diffs.",
    }


class TestScoreStories(unittest.TestCase):
    def test_strong_story_scores_100(self) -> None:
        ev = evaluate_story(make_strong_story("s1", ["org_influence"]), 0)
        self.assertEqual(ev.score, 100)
        self.assertEqual(ev.level_signal, "Staff (L6) Ready")
        self.assertEqual(ev.gaps, [])

    def test_weak_senior_story_flags_all_gaps(self) -> None:
        weak = {
            "id": "weak-1",
            "title": "Refactored a service",
            "teams_involved": 1,
            "competencies": [],
            "metrics": ["Made it much faster"],
            "alternatives_considered": [],
            "tradeoff_rationale": "Seemed cleaner",
            "alignment_actions": [],
            "rollback_or_failure_reflection": "",
        }
        ev = evaluate_story(weak, 0)
        self.assertEqual(ev.score, 0)
        self.assertEqual(ev.level_signal, "Senior (L5) or Below")
        self.assertGreaterEqual(len(ev.gaps), 5)

    def test_boolean_teams_involved_rejected(self) -> None:
        story = make_strong_story("bool-test", ["org_influence"])
        story["teams_involved"] = True
        ev = evaluate_story(story, 0)
        self.assertEqual(ev.score, 80)
        self.assertTrue(any("teams_involved" in g for g in ev.gaps))

    def test_full_bank_ready_when_all_competencies_covered(self) -> None:
        bank = {
            "stories": [
                make_strong_story("s1", ["org_influence", "multiplier_effect"]),
                make_strong_story("s2", ["executive_disagreement", "strategic_no"]),
                make_strong_story("s3", ["ambiguity_framing"]),
                make_strong_story("s4", ["high_stakes_failure"]),
            ]
        }
        report = evaluate_bank(bank)
        self.assertTrue(report.overall_ready)
        self.assertEqual(report.average_score, 100.0)
        self.assertEqual(report.missing_competencies, [])
        self.assertEqual(len(report.covered_competencies), len(REQUIRED_COMPETENCIES))

    def test_bank_not_ready_when_competency_missing(self) -> None:
        bank = {
            "stories": [
                make_strong_story("s1", ["org_influence"]),
                make_strong_story("s2", ["org_influence"]),
                make_strong_story("s3", ["ambiguity_framing"]),
                make_strong_story("s4", ["high_stakes_failure"]),
            ]
        }
        report = evaluate_bank(bank)
        self.assertFalse(report.overall_ready)
        self.assertIn("strategic_no", report.missing_competencies)
        self.assertIn("executive_disagreement", report.missing_competencies)

    def test_sample_stories_file_passes_cli(self) -> None:
        sample_path = Path(__file__).parent / "sample_stories.json"
        stdout_buf = io.StringIO()
        with redirect_stdout(stdout_buf):
            exit_code = main([str(sample_path), "--json"])
        self.assertEqual(exit_code, 0)
        payload = json.loads(stdout_buf.getvalue())
        self.assertTrue(payload["overall_ready"])
        self.assertEqual(payload["story_count"], 4)
        self.assertEqual(payload["missing_competencies"], [])

    def test_cli_returns_1_on_incomplete_bank(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "incomplete.json"
            p.write_text(
                json.dumps({"stories": [make_strong_story("only-one", ["org_influence"])]}),
                encoding="utf-8",
            )
            stdout_buf = io.StringIO()
            with redirect_stdout(stdout_buf):
                exit_code = main([str(p)])
            self.assertEqual(exit_code, 1)
            self.assertIn("NOT YET L6 READY", stdout_buf.getvalue())

    def test_cli_returns_2_on_missing_file_or_bad_json(self) -> None:
        stderr_buf = io.StringIO()
        with redirect_stderr(stderr_buf):
            exit_code = main(["/nonexistent/path/stories.json"])
        self.assertEqual(exit_code, 2)

        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("{not valid json", encoding="utf-8")
            stderr_buf2 = io.StringIO()
            with redirect_stderr(stderr_buf2):
                exit_code2 = main([str(bad)])
            self.assertEqual(exit_code2, 2)


if __name__ == "__main__":
    unittest.main()
