
#!/usr/bin/env python3
"""Synthetic detection tests for DE-001: Suspicious IIS Child Process."""

import json
import unittest
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
FIXTURE_PATH = BASE_DIR / "fixtures" / "de001-process-events.json"

SUSPICIOUS_CHILDREN = (
    "\\powershell.exe",
    "\\pwsh.exe",
    "\\cmd.exe",
)


def detect_suspicious_iis_child(event):
    """Evaluate the detection conditions defined in DE-001."""

    parent_image = event.get("ParentImage", "").lower()
    child_image = event.get("Image", "").lower()

    is_iis_parent = parent_image.endswith("\\w3wp.exe")
    is_command_interpreter = child_image.endswith(SUSPICIOUS_CHILDREN)

    return is_iis_parent and is_command_interpreter


class TestDE001(unittest.TestCase):
    """Validate detection behaviour against synthetic process events."""

    @classmethod
    def setUpClass(cls):
        with FIXTURE_PATH.open(encoding="utf-8") as file:
            cls.events = json.load(file)

    def test_detection_cases(self):
        for event in self.events:
            with self.subTest(test_id=event["test_id"]):
                actual = detect_suspicious_iis_child(event)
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

        self.assertEqual(expected.count(True), 3)
        self.assertEqual(expected.count(False), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
