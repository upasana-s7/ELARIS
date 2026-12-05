"""Regression tests for opportunity evaluation and Groq-backed research."""

import unittest
from unittest.mock import patch

from agent.evaluator import evaluate_opportunities
from agent.workflow import run_research


def sample_record(url="https://example.org/internship"):
    return {
        "title": "Data Analyst Intern",
        "organization": "Example Org",
        "opportunity_type": "Internship",
        "location": "India",
        "work_mode": "Remote",
        "eligibility": "Students",
        "skills": ["Excel", "SQL"],
        "compensation": "Unknown",
        "duration": "3 months",
        "responsibilities": "Support reporting",
        "benefits": [],
        "application_url": url,
        "deadline": "Unknown",
        "source_url": url,
        "source_evidence": "Official listing evidence " * 100,
        "verification_status": "Browser search result; review original listing",
        "unknowns": [],
    }


class EvaluatorTests(unittest.TestCase):
    @patch("agent.evaluator.generate_json")
    def test_evaluation_is_compact_and_preserves_source_facts(self, generate):
        record = sample_record()
        generate.return_value = {
            "opportunities": [{
                "source_url": record["source_url"],
                "fit_score": 84,
                "fit_reason": "Relevant student role with matching skills.",
            }]
        }
        result = evaluate_opportunities("Student seeking data internships", [record])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["fit_score"], 84)
        self.assertEqual(result[0]["source_url"], record["source_url"])
        self.assertEqual(result[0]["source_evidence"], record["source_evidence"].strip())
        self.assertEqual(result[0]["verification_status"], record["verification_status"])
        args, kwargs = generate.call_args
        self.assertLessEqual(kwargs["max_completion_tokens"], 900)
        self.assertLessEqual(len(args[0]), 6000)

    @patch("agent.evaluator.generate_json")
    def test_invalid_ai_annotations_do_not_remove_original_listing(self, generate):
        record = sample_record()
        generate.return_value = {"opportunities": []}
        result = evaluate_opportunities("internship", [record])
        self.assertEqual(len(result), 1)
        self.assertIsNone(result[0]["fit_score"])
        self.assertEqual(result[0]["source_url"], record["source_url"])


class WorkflowTests(unittest.TestCase):
    @patch("agent.workflow.search_opportunities")
    def test_returns_source_linked_listings(self, search):
        record = sample_record()
        search.return_value = [record]
        result = run_research("India remote data analyst internships")
        self.assertEqual(result["opportunities"], [record])
        self.assertTrue(any("Groq Browser Search" in item for item in result["activity"]))

    @patch("agent.workflow.search_opportunities", side_effect=RuntimeError("provider failure"))
    def test_surfaces_actionable_search_failure(self, _search):
        with self.assertRaisesRegex(RuntimeError, "provider failure"):
            run_research("internships")

    def test_empty_request_does_not_call_provider(self):
        with patch("agent.workflow.search_opportunities") as search:
            result = run_research("  ")
        search.assert_not_called()
        self.assertEqual(result["opportunities"], [])


if __name__ == "__main__":
    unittest.main()
