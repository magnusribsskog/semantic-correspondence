"""Historical replay must expose only the evidence available at the cutoff."""

from copy import deepcopy
import unittest

from scm.replay import replay


def message(message_id, timestamp, body):
    return {
        "id": message_id,
        "available_at": timestamp,
        "sender": "Archive participant",
        "subject": "",
        "body": body,
    }


class ReplayTest(unittest.TestCase):
    def test_clock_reveals_ties_together_and_excludes_future_replies(self):
        archive = {
            "project_id": "example",
            "messages": [
                message("later", "2008-01-02T00:00:00Z", "Later disposition in a public reply."),
                message("first", "2008-01-01T01:00:00+01:00", "Original question?"),
                message("same", "2008-01-01T00:00:00Z", "Same timestamp."),
            ],
        }
        seen = []

        def extract(visible):
            seen.append([item["id"] for item in visible])
            # The caller can annotate its input without mutating the ledger's evidence.
            visible[0]["body"] = "Edited by extractor."
            return []

        frames = list(replay(archive, extract=extract))
        self.assertEqual(seen, [["first", "same"], ["first", "same", "later"]])
        self.assertEqual(frames[0]["as_of"], "2008-01-01T00:00:00Z")
        self.assertEqual(frames[0]["ledger"]["messages"][0]["body"], "Original question?")
        self.assertEqual(
            list(replay(archive, at="2008-01-01T00:00:00Z", extract=extract)),
            frames[:1],
        )
        self.assertEqual(
            list(replay(archive, at="2007-12-31T23:59:59Z"))[0]["ledger"]["messages"],
            [],
        )

    def test_oracle_fields_are_rejected_before_extraction(self):
        archive = {
            "project_id": "example",
            "messages": [message("first", "2008-01-01T00:00:00Z", "Question?")],
        }
        top_level = {**archive, "dispositions": []}
        message_level = deepcopy(archive)
        message_level["messages"][0]["resolution"] = "accepted"

        def extract(_visible):
            self.fail("An archive with labels must fail before extraction.")

        for contaminated in (top_level, message_level):
            with self.assertRaises(ValueError):
                list(replay(contaminated, extract=extract))


if __name__ == "__main__":
    unittest.main()
