"""What a reader with only the README ran into, 30 December 2026."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def message(id, body):
    return {"id": id, "sender": f"{id}@example.invalid", "subject": "", "body": body}


def obligation(id, message_id, quote, **more):
    return {"id": id, "message_id": message_id, "quote": quote, "topic": "t", "question": quote,
            "scope": {"product": "v2"}, "criteria": {"answer": "yes or no"}, **more}


def run(corpus, *args, encoding="utf-8"):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "c.json"
        path.write_text(json.dumps(corpus), encoding="utf-8")
        import os
        return subprocess.run([sys.executable, "-B", "-m", "scm", "--corpus", str(path), *args], cwd=ROOT,
                              capture_output=True, env={**os.environ, "PYTHONIOENCODING": encoding})


class StrangersFindings(unittest.TestCase):
    def test_the_inbox_shows_every_letters_own_words(self):
        r = run({"messages": [message("a", "Can I use it in the EU?"), message("b", "Can I use it outside the EU?")],
                 "obligations": [obligation("in", "a", "Can I use it in the EU?"), obligation("out", "b", "Can I use it outside the EU?")]}, "inbox")
        tasks = json.loads(r.stdout)["tasks"]
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["quotes"], {"in": "Can I use it in the EU?", "out": "Can I use it outside the EU?"})

    def test_a_field_that_is_almost_ours_is_refused(self):
        one = [message("a", "Why?")]
        for corpus, word in (({"messages": one, "obligations": [obligation("q", "a", "Why?", uncertian=True)]}, b"uncertain"),
                             ({"messages": one, "obligation": []}, b"obligations")):
            with self.subTest(word):
                r = run(corpus, "inbox")
                self.assertEqual(r.returncode, 2)
                self.assertIn(b"did you mean", r.stderr)
                self.assertIn(word, r.stderr)
        self.assertEqual(run({"messages": one, "obligations": [obligation("q", "a", "Why?", document="x", notes="y")]}, "inbox").returncode, 0)

    def test_nor_does_another_spelling_of_a_field_get_past(self):
        two = [message("a", "Here?"), message("b", "There?")]
        for slip in ("UNCERTAIN", "Uncertain", " uncertain", "un-certain", "uncertain?"):
            with self.subTest(slip):
                r = run({"messages": two, "obligations": [obligation("x", "a", "Here?"), obligation("y", "b", "There?", **{slip: True})]}, "inbox")
                self.assertEqual(r.returncode, 2, r.stdout)
                self.assertIn(b"did you mean 'uncertain'", r.stderr.replace(b"\\", b""))
        for slip in ("obligation", "Obligations", "OBLIGATIONS"):
            with self.subTest(slip):
                r = run({"messages": two, "obligations": [], slip: [obligation("x", "a", "Here?")]}, "inbox")
                self.assertEqual(r.returncode, 2, r.stdout)
        r = run({"messages": two, "obligations": [obligation("x", "a", "Here?"), obligation("y", "b", "There?", uncertain=True)]}, "inbox")
        self.assertEqual([task["uncertain"] for task in json.loads(r.stdout)["tasks"]], [False, True])

    def test_all_bad_quotes_are_named_at_once_and_why(self):
        r = run({"messages": [message("a", "Why?\n> Why?"), message("b", "One\r\ntwo?"), message("c", "Na\u030ar?"), message("d", "Yes.")],
                 "obligations": [obligation("twice", "a", "Why?"), obligation("crlf", "b", "One\ntwo?"),
                                 obligation("accent", "c", "N\u00e5r?"), obligation("gone", "d", "No.")]}, "inbox")
        self.assertEqual(r.returncode, 2)
        for name in (b"twice", b"crlf", b"accent", b"gone"):
            self.assertIn(name, r.stderr)
        self.assertEqual(r.stderr.count(b"looks the same"), 2)

    def test_letters_are_readable_and_cannot_steer_the_terminal(self):
        corpus = {"messages": [message("a", "N\u00e5r g\u00e5r st\u00f8tten ut? \x1b[2J \x9b \u202e")]}
        out = run(corpus, "source", "a").stdout.decode("utf-8")
        self.assertIn("N\u00e5r g\u00e5r st\u00f8tten ut?", out)
        for sign in "\x1b\x9b\u202e":
            self.assertNotIn(sign, out)
        self.assertEqual(json.loads(out)["body"], corpus["messages"][0]["body"])
        self.assertEqual(json.loads(run(corpus, "source", "a", encoding="ascii").stdout)["body"], corpus["messages"][0]["body"])


if __name__ == "__main__":
    unittest.main()
