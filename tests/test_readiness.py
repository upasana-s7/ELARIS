"""Unit tests for evidence-led readiness assessment normalization."""

import unittest
from unittest.mock import patch

from agent.readiness import analyze_readiness


class ReadinessAnalysisTests(unittest.TestCase):
    @patch("agent.readiness.generate_json")
    def test_normalizes_score_and_invalid_labels(self, generate_json):
        generate_json.return_value = {
            "match_score": 125,
            "readiness_label": "Made up label",
            "eligibility_status": "Unknown value",
            "summary": "Some evidence aligns with the role.",
            "matching_requirements": [],
            "gaps_to_review": [],
            "strengths": [],
            "concerns": [],
            "missing_information": [],
        }
        result = analyze_readiness(
            {"education": "College student", "skills": "Python"},
            {"title": "Data Intern", "skills": ["Python"], "source_url": "https://example.com/job"},
        )
        self.assertEqual(result["match_score"], 100)
        self.assertEqual(result["readiness_label"], "Not enough information")
        self.assertEqual(result["eligibility_status"], "Cannot confirm")

    @patch("agent.readiness.generate_json")
    def test_handles_missing_lists_and_invalid_score(self, generate_json):
        generate_json.return_value = {
            "match_score": "not a score",
            "readiness_label": "Promising match",
            "eligibility_status": "Appears eligible",
            "summary": "Limited profile details are available.",
        }
        result = analyze_readiness({}, {})
        self.assertIsNone(result["match_score"])
        self.assertEqual(result["gaps_to_review"], [])
        self.assertEqual(result["matching_requirements"], [])


if __name__ == "__main__":
    unittest.main()
