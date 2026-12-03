"""Regression checks for preserving obligations and clearing answers by source."""

from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest


PROJECT = Path(__file__).resolve().parents[1]
EXAMPLES = PROJECT / "examples"


def example(name):
    return json.loads((EXAMPLES / name).read_text(encoding="utf-8"))


def run_scm(*args):
    result = subprocess.run(
        [sys.executable, "-B", "-m", "scm", *map(str, args)],
        cwd=PROJECT, check=True, capture_output=True, text=True,
    )
    return json.loads(result.stdout)


class WorkflowTest(unittest.TestCase):
    def test_replay_preserves_membership_and_original_sources(self):
        expected = example("expected.json")
        corpus_file = EXAMPLES / "corpus.json"
        command = ("--corpus", corpus_file)
        ledger = run_scm(*command, "ledger")
        reviewed_inbox = run_scm(*command, "--reviews", EXAMPLES / "reviews.json", "inbox")
        inbox = run_scm(*command, "inbox")

        self.assertEqual({task["id"]: task["obligations"] for task in inbox["tasks"]}, expected["tasks"])
        self.assertEqual(
            {task["id"]: task["obligations"] for task in reviewed_inbox["tasks"]},
            expected["reviewed_tasks"],
        )
        self.assertEqual(
            [message["id"] for message in inbox["unindexed_messages"]],
            expected["unindexed_messages"],
        )
        self.assertEqual(ledger["messages"], example("corpus.json")["messages"])
        messages = {message["id"]: message for message in ledger["messages"]}
        for obligation in ledger["obligations"]:
            body = messages[obligation["message_id"]]["body"]
            self.assertEqual(body[obligation["start"]:obligation["end"]], obligation["quote"])

    def test_clearance_requires_current_review_of_each_source(self):
        answer = example("answer.json")
        corpus = example("corpus.json")

        def statuses():
            with tempfile.TemporaryDirectory() as directory:
                corpus_file = Path(directory) / "corpus.json"
                answer_file = Path(directory) / "answer.json"
                corpus_file.write_text(json.dumps(corpus), encoding="utf-8")
                answer_file.write_text(json.dumps(answer), encoding="utf-8")
                preview = run_scm("--corpus", corpus_file, "check-answer", answer_file)
                return {key: source["status"] for key, source in preview["sources"].items()}

        self.assertEqual(statuses(), example("expected.json")["answer_status"])
        withheld = {"cut-basis": "withhold", "cut-paraphrase": "withhold"}
        original = answer["text"]
        answer["text"] += " An additional sentence changes the answer revision."
        self.assertEqual(statuses(), withheld)
        answer["text"] = original
        corpus["messages"][0]["body"] += " Context added outside the quoted passage."
        self.assertEqual(statuses(), withheld)


if __name__ == "__main__":
    unittest.main()
