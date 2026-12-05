import unittest

from validate_issue_event import validate_issue


class ValidateIssueEventTests(unittest.TestCase):
    def test_accepts_matching_type_and_single_category(self):
        issue = {
            "type": {"name": "ADR"},
            "labels": [{"name": "category:knowledge"}, {"name": "security"}],
        }
        self.assertEqual(validate_issue(issue), [])

    def test_rejects_a_mismatched_category(self):
        issue = {
            "type": {"name": "Feature"},
            "labels": [{"name": "category:work"}],
        }
        self.assertIn("requires exactly", validate_issue(issue)[0])

    def test_rejects_multiple_category_labels(self):
        issue = {
            "type": {"name": "Task"},
            "labels": [
                {"name": "category:work"},
                {"name": "category:knowledge"},
            ],
        }
        self.assertIn("requires exactly", validate_issue(issue)[0])

    def test_rejects_missing_issue_type(self):
        issue = {"type": None, "labels": [{"name": "category:work"}]}
        self.assertIn("missing or unrecognized", validate_issue(issue)[0])


if __name__ == "__main__":
    unittest.main()
