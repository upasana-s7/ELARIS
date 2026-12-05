"""Tests for live opportunity discovery through Groq Browser Search."""

import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from agent.groq_search import _parse_payload, search_opportunities, GroqSearchError


class GroqSearchParsingTests(unittest.TestCase):
    def test_parses_json_wrapped_in_markdown_fence(self):
        fence = chr(96) * 3
        payload = _parse_payload(fence + 'json\\n{"opportunities": []}\\n' + fence)
        self.assertEqual(payload, {"opportunities": []})

    def test_rejects_unstructured_response(self):
        with self.assertRaises(GroqSearchError):
            _parse_payload("I found some internships, but no structured results.")


class GroqSearchWorkflowTests(unittest.TestCase):
    @patch("agent.groq_search._get_client")
    def test_returns_unique_valid_source_urls_only(self, get_client):
        records = [
            {"title": "Data Analyst Intern", "organization": "Example", "source_url": "https://example.org/role"},
            {"title": "Duplicate", "organization": "Example", "source_url": "https://example.org/role"},
            {"title": "Invalid", "organization": "Example", "source_url": "not-a-url"},
        ]
        message = SimpleNamespace(content=json.dumps({"opportunities": records}))
        response = SimpleNamespace(choices=[SimpleNamespace(message=message)])
        create = Mock(return_value=response)
        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
        get_client.return_value = client

        result = search_opportunities("Data analyst internships in India")

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["source_url"], "https://example.org/role")
        self.assertEqual(result[0]["application_url"], "https://example.org/role")
        self.assertIn("Groq Browser Search", result[0]["verification_status"])
        self.assertEqual(create.call_args.kwargs["tools"], [{"type": "browser_search"}])
        self.assertEqual(create.call_args.kwargs["tool_choice"], "required")


if __name__ == "__main__":
    unittest.main()
