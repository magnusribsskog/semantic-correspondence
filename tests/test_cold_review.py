"""Five faults a cold review found, most serious first."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from scm.__main__ import check_answer, inbox
from scm.ledger import build, with_message_fallback
from scm.replay import replay


PROJECT = Path(__file__).resolve().parents[1]
EXAMPLES = PROJECT / "examples"


def _load(name):
    return json.loads((EXAMPLES / name).read_text(encoding="utf-8"))


class ColdReviewTests(unittest.TestCase):
    def test_01_separating_anchor_obligation_keeps_it_separate_from_later_matches(self):
        """scm/ledger.py:95-98, 129-136: marking the first (anchor) obligation
        action='separate' in reviews must not allow later matching obligations
        to merge into that separated task."""
        corpus = _load("corpus.json")
        reviews = {
            "cut-basis": {
                "action": "separate",
                "reason": "Reader A requested separate review for the anchor obligation.",
            }
        }
        ledger = build(corpus, reviews)
        tasks_by_id = {task["id"]: [m["id"] for m in task["members"]] for task in ledger["tasks"]}
        self.assertEqual(
            tasks_by_id["task:cut-basis"],
            ["cut-basis"],
            "cut-basis was explicitly marked separate, yet cut-paraphrase merged into task:cut-basis",
        )
        self.assertEqual(
            tasks_by_id.get("task:cut-paraphrase"),
            ["cut-paraphrase"],
        )

    def test_02_unreviewed_fallback_does_not_cross_retrieve_unrelated_raw_messages(self):
        """with_message_fallback stamps every raw message with the same synthetic
        topic 'Unreviewed correspondence', causing every raw message to retrieve
        every preceding raw message as a candidate (corrupting the decision trail
        and causing O(N^2) ledger / O(N^3) replay blowup)."""
        raw_corpus = {
            "messages": [
                {
                    "id": "m1",
                    "sender": "alice@example.invalid",
                    "subject": "Proof step 2",
                    "body": "Does lemma 2 require compactness?",
                },
                {
                    "id": "m2",
                    "sender": "bob@example.invalid",
                    "subject": "Typo in appendix",
                    "body": "There is a spelling error on page 19.",
                },
                {
                    "id": "m3",
                    "sender": "carol@example.invalid",
                    "subject": "Dataset license",
                    "body": "Which license covers the supplemental CSV?",
                },
            ]
        }
        ledger = build(with_message_fallback(raw_corpus))
        for decision in ledger["decisions"]:
            self.assertEqual(
                decision["candidates"],
                [],
                f"{decision['obligation_id']} retrieved spurious unreviewed candidates: {decision['candidates']}",
            )
        summary = inbox(ledger)
        for task in summary["tasks"]:
            self.assertEqual(task["assignment_reason"], "No candidate tasks were retrieved.")

        # Also verify the shipped replay fixture does not emit spurious candidates.
        frames = list(replay(_load("replay/fictional.json")))
        last_decisions = frames[-1]["ledger"]["decisions"]
        self.assertEqual(
            sum(len(d["candidates"]) for d in last_decisions),
            0,
            "replay fallback emitted spurious cross-message candidates solely from the placeholder topic",
        )

    def test_03_check_answer_rejects_malformed_source_reviews_schema(self):
        """scm/__main__.py:105-123: check_answer only checks status and reason
        on source_reviews entries; missing/non-string hashes or typo keys pass
        without raising ValueError and silently drop a reviewer's withhold reason."""
        ledger = build(_load("corpus.json"))
        base_answer = _load("answer.json")

        # Case A: missing answer_sha256 / source_sha256 on a withhold review
        with self.subTest("missing_hashes"):
            missing_hashes = deepcopy(base_answer)
            missing_hashes["source_reviews"]["cut-basis"] = {
                "status": "withhold",
                "reason": "Reader assumed norm convergence; needs a dedicated sentence.",
            }
            with self.assertRaises(ValueError):
                check_answer(ledger, missing_hashes)

        # Case B: misspelled hash key ('answer_sha' instead of 'answer_sha256')
        with self.subTest("typo_key"):
            typo_key = deepcopy(base_answer)
            review = typo_key["source_reviews"]["cut-basis"]
            review["answer_sha"] = review.pop("answer_sha256")
            with self.assertRaises(ValueError):
                check_answer(ledger, typo_key)

        # Case C: non-string hash value
        with self.subTest("non_string_hash"):
            bad_hash_type = deepcopy(base_answer)
            bad_hash_type["source_reviews"]["cut-basis"]["answer_sha256"] = 12345
            with self.assertRaises(ValueError):
                check_answer(ledger, bad_hash_type)

    def test_04_cli_rejects_empty_reviews_argument(self):
        """scm/__main__.py:195, 202: truthiness checks (`if args.reviews:`)
        allow `--reviews ""` on `replay` (which must reject `--reviews`) and
        silently ignore `--reviews ""` on `inbox` instead of failing."""
        with self.subTest("replay_empty_reviews"):
            replay_proc = subprocess.run(
                [
                    sys.executable, "-B", "-m", "scm",
                    "--corpus", str(EXAMPLES / "replay/fictional.json"),
                    "--reviews", "",
                    "replay",
                ],
                cwd=PROJECT,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(
                replay_proc.returncode,
                0,
                "replay silently accepted `--reviews \"\"` instead of rejecting --reviews",
            )

        with self.subTest("inbox_empty_reviews"):
            inbox_proc = subprocess.run(
                [
                    sys.executable, "-B", "-m", "scm",
                    "--corpus", str(EXAMPLES / "corpus.json"),
                    "--reviews", "",
                    "inbox",
                ],
                cwd=PROJECT,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(
                inbox_proc.returncode,
                0,
                "inbox silently ignored `--reviews \"\"` instead of failing on an empty path",
            )

    def test_05_check_answer_rejects_non_string_keys_with_value_error(self):
        """scm/__main__.py:86-90: validation checks only `.values()` while
        claiming `answer.{field} must map strings to strings`, so non-string
        dict keys raise an unhandled TypeError in json.dumps(sort_keys=True)."""
        ledger = build(_load("corpus.json"))
        answer = deepcopy(_load("answer.json"))
        answer["evidence"][123] = "convergence in the weak operator topology"
        try:
            check_answer(ledger, answer)
        except ValueError:
            return
        except TypeError as exc:
            self.fail(f"expected ValueError for non-string evidence key, got unhandled TypeError: {exc}")
        self.fail("expected ValueError for non-string evidence key, but check_answer succeeded")

    def test_a_third_match_stays_apart_whichever_of_the_first_two_was_separated(self):
        corpus = _load("corpus.json")
        first = next(o for o in corpus["obligations"] if o["id"] == "cut-basis")
        third = {**deepcopy(first), "id": "cut-third"}
        corpus["obligations"].append(third)
        for chosen in ("cut-basis", "cut-paraphrase"):
            ledger = build(corpus, {chosen: {"action": "separate", "reason": "Asked for."}})
            members = {task["id"]: [m["id"] for m in task["members"]] for task in ledger["tasks"]}
            for one in ("cut-basis", "cut-paraphrase", "cut-third"):
                self.assertEqual(members[f"task:{one}"], [one], chosen)
        joined = {task["id"]: len(task["members"]) for task in build(corpus)["tasks"]}
        self.assertEqual(joined["task:cut-basis"], 3)


if __name__ == "__main__":
    unittest.main()
