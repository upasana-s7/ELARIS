"""Persistence tests for the opportunity shortlist and new opportunity fields."""

import os
import tempfile
import unittest
from unittest.mock import patch

import database.db as db


class OpportunityPersistenceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = os.path.join(self.temp_dir.name, "elaris-test.sqlite3")
        self.path_patch = patch.object(db, "DATABASE_PATH", self.database_path)
        self.path_patch.start()
        db.initialize_database()

    def tearDown(self):
        self.path_patch.stop()
        self.temp_dir.cleanup()

    def test_saves_and_reads_extended_opportunity_details(self):
        opportunity = {
            "title": "Data Analyst Intern",
            "organization": "Example Organisation",
            "source_url": "https://example.org/internship",
            "application_url": "https://example.org/apply",
            "duration": "3 months",
            "responsibilities": "Support reporting and data cleaning",
            "benefits": ["Completion certificate", "Mentorship"],
            "skills": ["Excel", "SQL"],
        }
        self.assertTrue(db.save_opportunity(opportunity))
        self.assertFalse(db.save_opportunity(opportunity))
        saved = db.get_saved_opportunities()[0]
        self.assertEqual(saved["duration"], "3 months")
        self.assertEqual(saved["responsibilities"], "Support reporting and data cleaning")
        self.assertEqual(saved["benefits"], ["Completion certificate", "Mentorship"])
        self.assertEqual(saved["application_url"], "https://example.org/apply")


if __name__ == "__main__":
    unittest.main()
