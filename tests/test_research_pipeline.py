"""Regression tests for bounded opportunity discovery and AI degradation."""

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
        "verification_status": "Page content retrieved; claims still require review",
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
        self.assertNotIn("Official listing evidence " * 30, args[0])

    @patch("agent.evaluator.generate_json")
    def test_invalid_ai_annotations_do_not_remove_original_listing(self, generate):
        record = sample_record()
        generate.return_value = {"opportunities": []}

        result = evaluate_opportunities("internship", [record])

        self.assertEqual(len(result), 1)
        self.assertIsNone(result[0]["fit_score"])
        self.assertEqual(result[0]["source_url"], record["source_url"])


class WorkflowTests(unittest.TestCase):
    @patch("agent.workflow.evaluate_opportunities", side_effect=RuntimeError("temporary Groq limit"))
    @patch("agent.workflow.search_opportunities")
    @patch("agent.workflow.create_research_plan", side_effect=RuntimeError("temporary Groq limit"))
    def test_source_listings_survive_groq_planning_and_scoring_failures(
        self, _planner, search, _evaluator
    ):
        record = sample_record()
        search.return_value = [record]

        result = run_research("India remote data analyst internships")

        self.assertEqual(len(result["opportunities"]), 1)
        self.assertEqual(result["opportunities"][0]["source_url"], record["source_url"])
        self.assertTrue(any("direct-search plan" in item for item in result["activity"]))
        self.assertTrue(any("AI fit review temporarily unavailable" in item for item in result["activity"]))

    @patch("agent.workflow.search_opportunities", side_effect=RuntimeError("Olostep key rejected"))
    @patch("agent.workflow.create_research_plan")
    def test_all_source_search_failures_return_actionable_error(self, _planner, _search):
        _planner.return_value = {
            "summary": "test",
            "search_queries": ["query one", "query two"],
            "constraints": [],
        }

        with self.assertRaisesRegex(RuntimeError, "Olostep could not complete any searches"):
            run_research("internships")


if __name__ == "__main__":
    unittest.main()
