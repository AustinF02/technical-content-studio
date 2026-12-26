"""Structural data checks only; no semantic or interactive behavior claims."""

import json
from pathlib import Path
import unittest


CATALOG = (
    Path(__file__).resolve().parents[2]
    / "skills/aws-technical-content-studio/examples/onboarding-questions.json"
)


class QuestionCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        cls.questions = cls.catalog["questions"]

    def test_complete_unique_catalog(self):
        expected = (
            [f"Q{i}" for i in range(1, 11)]
            + [f"P{i}" for i in range(1, 5)]
            + ["V1", "V2", "V3", "M1"]
        )
        self.assertEqual(self.catalog["catalog_version"], 1)
        self.assertEqual([q["id"] for q in self.questions], expected)

    def test_three_choices_and_free_text_in_both_languages(self):
        for question in self.questions:
            for language in ("ja", "en"):
                with self.subTest(question=question["id"], language=language):
                    localized = question[language]
                    self.assertTrue(localized["prompt"].strip())
                    choices = localized["choices"]
                    self.assertEqual([c["id"] for c in choices], list("ABC"))
                    self.assertEqual(len({c["text"] for c in choices}), 3)
                    self.assertTrue(all(c["text"].strip() for c in choices))
                    self.assertTrue(localized["custom_response"].strip())
                    self.assertNotIn(
                        localized["custom_response"], [c["text"] for c in choices]
                    )


if __name__ == "__main__":
    unittest.main()
