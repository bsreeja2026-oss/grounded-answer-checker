import unittest

from checker import check_answer


class CheckerTests(unittest.TestCase):
    def verdict(self, reference, answer):
        return check_answer(reference, answer)[0]

    def test_supported_claim(self):
        result = self.verdict("The system stores records for 30 days.", "The system stores records for 30 days.")
        self.assertEqual(result.verdict, "Supported")
        self.assertTrue(result.evidence)
        self.assertTrue(result.explanation)

    def test_unsupported_claim(self):
        result = self.verdict("The system stores records for 30 days.", "The system encrypts every record.")
        self.assertEqual(result.verdict, "Unsupported")

    def test_numerical_mismatch(self):
        result = self.verdict("The system stores records for 30 days.", "The system stores records for 90 days.")
        self.assertEqual(result.verdict, "Unsupported")
        self.assertIn("number", result.explanation)

    def test_negation_mismatch(self):
        result = self.verdict("The service supports offline access.", "The service does not support offline access.")
        self.assertEqual(result.verdict, "Unsupported")
        self.assertIn("negation", result.explanation)

    def test_important_words_are_not_discarded(self):
        self.assertEqual(self.verdict("Users must sign in.", "Users may sign in.").verdict, "Partially Supported")
        self.assertEqual(self.verdict("Managers can approve requests.", "Only managers can approve requests.").verdict, "Partially Supported")


if __name__ == "__main__":
    unittest.main()
