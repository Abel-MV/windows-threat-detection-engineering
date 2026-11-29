
#!/usr/bin/env python3
"""Synthetic detection tests for DE-002: Privileged Group Membership."""

import json
import unittest
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
FIXTURE_PATH = BASE_DIR / "fixtures" / "de002-group-events.json"

PRIVILEGED_GROUP_SIDS = {
    "S-1-5-32-544",  # Administrators
    "S-1-5-32-555",  # Remote Desktop Users
}


def detect_privileged_group_membership(event):
    """Identify additions to sensitive local Windows groups."""

    event_code = event.get("EventCode")
    target_sid = event.get("TargetSid", "")

    is_group_addition = event_code == 4732
    is_privileged_group = target_sid in PRIVILEGED_GROUP_SIDS

    return is_group_addition and is_privileged_group


class TestDE002(unittest.TestCase):
    """Validate DE-002 against synthetic Windows Security events."""

    @classmethod
    def setUpClass(cls):
        with FIXTURE_PATH.open(encoding="utf-8") as file:
            cls.events = json.load(file)

    def test_detection_cases(self):
        for event in self.events:
            with self.subTest(test_id=event["test_id"]):
                actual = detect_privileged_group_membership(event)
                expected = event["expected_detection"]

                self.assertEqual(
                    actual,
                    expected,
                    f"{event['test_id']}: {event['description']}",
                )

    def test_fixture_count(self):
        self.assertEqual(len(self.events), 6)

    def test_positive_and_negative_coverage(self):
        expected = [event["expected_detection"] for event in self.events]

        self.assertEqual(expected.count(True), 2)
        self.assertEqual(expected.count(False), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
