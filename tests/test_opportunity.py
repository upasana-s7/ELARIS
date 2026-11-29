"""Unit tests for ELARIS opportunity normalization."""

import unittest

from models.opportunity import is_valid_source_url, normalize_opportunity


class OpportunityNormalizationTests(unittest.TestCase):
    def test_normalizes_common_fields_and_score(self):
        item = normalize_opportunity(
            {
                "role": "Software Intern",
                "company": "Example Labs",
                "url": "https://example.com/careers",
                "required_skills": ["Python", "SQL"],
                "fit_score": 120,
            }
        )
        self.assertEqual(item["title"], "Software Intern")
        self.assertEqual(item["organization"], "Example Labs")
        self.assertEqual(item["skills"], ["Python", "SQL"])
        self.assertEqual(item["fit_score"], 100)
        self.assertEqual(item["verification_status"], "Unverified")

    def test_rejects_missing_or_invalid_source_url(self):
        for url in ("", None, "example.com/job", "ftp://example.com/job"):
            with self.subTest(url=url):
                self.assertFalse(is_valid_source_url(url))
                with self.assertRaises(ValueError):
                    normalize_opportunity({"title": "Test", "source_url": url})

    def test_missing_facts_remain_unknown(self):
        item = normalize_opportunity(
            {"title": "Analyst Intern", "source_url": "https://example.com/job"}
        )
        self.assertEqual(item["eligibility"], "Unknown")
        self.assertEqual(item["deadline"], "Unknown")
        self.assertEqual(item["compensation"], "Unknown")
        self.assertEqual(item["unknowns"], [])


if __name__ == "__main__":
    unittest.main()
