import unittest
from unittest.mock import patch, MagicMock
import os
import json

# Set MOCK_LLM=true for tests to avoid API calls
os.environ["MOCK_LLM"] = "true"
os.environ["GEMINI_API_KEY"] = "fake_key"

from llm.extractor import extract_regulatory_data, generate_morning_digest

class TestLLMExtractor(unittest.TestCase):

    def test_extract_regulatory_data_mock(self):
        result = extract_regulatory_data("some text", "Banxico", "2024-05-05")
        self.assertIsNotNone(result)
        self.assertEqual(result["regulator"], "Banxico")
        self.assertEqual(result["publication_date"], "2024-05-05")

    def test_generate_morning_digest_mock(self):
        extractions = [
            {"regulator": "Banxico", "country": "MX"},
            {"regulator": "SFC", "country": "CO"}
        ]
        result = generate_morning_digest(extractions)
        self.assertIsNotNone(result)
        self.assertIn("MOCK MORNING DIGEST", result)

    def test_generate_morning_digest_empty(self):
        result = generate_morning_digest([])
        self.assertIn("NOTHING NEW", result)

if __name__ == "__main__":
    unittest.main()
