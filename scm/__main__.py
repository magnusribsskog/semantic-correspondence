"""Inspect correspondence and preview answers without changing the source files."""

import argparse
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re
import sys

from . import __version__
from .ledger import build, with_message_fallback
from .replay import replay
from .semantics import applicability, is_uncertain


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def _invalid_constant(value):
    raise ValueError(f"invalid JSON constant {value!r}")


def _finite_float(value):
    number = float(value)
    if not isfinite(number):
        raise ValueError(f"JSON number exceeds the supported range: {value!r}")
    return number


def _read(path):
    return json.loads(
        Path(path).read_text(encoding="utf-8"),
        object_pairs_hook=_unique_object,
        parse_constant=_invalid_constant,
        parse_float=_finite_float,
    )


def _show(value, indent=None):
    """JSON a person can read. Control and direction characters stay escaped, so a letter can't steer the terminal."""
    text = json.dumps(value, indent=indent, ensure_ascii=False, allow_nan=False)
    text = re.sub(
        "[\x7f-\x9f\u061c\u200b-\u200f\u2028-\u202e\u2060-\u206f\ufeff\ud800-\udfff]",
        lambda match: f"\\u{ord(match.group()):04x}", text,
    )
    encoding = sys.stdout.encoding or "ascii"
    try:
        text.encode(encoding)
    except UnicodeEncodeError:
        return json.dumps(value, indent=indent, ensure_ascii=True, allow_nan=False)
    return text


def _find(records, record_id, label):
    for record in records:
        if record["id"] == record_id:
            return record
    raise ValueError(f"unknown {label} {record_id!r}")


def inbox(ledger):
    indexed = {item["message_id"] for item in ledger["obligations"]}
    senders = {message["id"]: message["sender"] for message in ledger["messages"]}
    assignments = {decision["obligation_id"]: decision for decision in ledger["decisions"]}
    tasks = []
    for task in ledger["tasks"]:
        anchor = task["anchor"]
        tasks.append({
            "id": task["id"],
            "question": anchor["question"],
            "quotes": {item["id"]: item["quote"] for item in task["members"]},
            "scope": anchor["scope"],
            "obligations": [item["id"] for item in task["members"]],
            "correspondents": len({senders[item["message_id"]] for item in task["members"]}),
            "uncertain": is_uncertain(anchor),
            "assignment_reason": assignments[anchor["id"]]["reason"],
        })
    return {
        "tasks": tasks,
        "unindexed_messages": [
            {"id": message["id"], "subject": message["subject"]}
            for message in ledger["messages"] if message["id"] not in indexed
        ],
    }


def _fingerprint(value):
    serialized = json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":"))
    return sha256(serialized.encode("ascii")).hexdigest()


def check_answer(ledger, answer):
    if not isinstance(answer, dict) or not isinstance(answer.get("task_id"), str):
        raise ValueError("answer must be an object with a task_id")
    if not isinstance(answer.get("text"), str) or not answer["text"].strip():
        raise ValueError("answer.text must be a nonblank string")
    for field in ("scope", "evidence"):
        if not isinstance(answer.get(field), dict) or any(
            not isinstance(key, str) or not isinstance(value, str)
            for key, value in answer[field].items()
        ):
            raise ValueError(f"answer.{field} must map strings to strings")

    task = _find(ledger["tasks"], answer["task_id"], "task")
    members = {item["id"]: item for item in task["members"]}
    messages = {message["id"]: message for message in ledger["messages"]}
    reviews = answer.get("source_reviews", {})
    if not isinstance(reviews, dict) or (reviews.keys() - members.keys()):
        raise ValueError("source_reviews must be an object keyed by members of the task")

    revision = _fingerprint({field: answer[field] for field in ("task_id", "text", "scope", "evidence")})
    sources = {}
    for obligation_id, obligation in members.items():
        message = messages[obligation["message_id"]]
        source = _fingerprint({"message": message, "obligation": obligation})
        review = reviews.get(obligation_id)
        if obligation_id in reviews and (
            not isinstance(review, dict)
            or review.keys() != {"status", "reason", "answer_sha256", "source_sha256"}
            or any(not isinstance(value, str) for value in review.values())
            or review.get("status") not in ("covered", "withhold")
            or not isinstance(review.get("reason"), str)
            or not review["reason"].strip()
        ):
            raise ValueError(
                f"source review for {obligation_id!r} needs status (covered or withhold), "
                "reason, answer_sha256 and source_sha256, and nothing else"
            )

        structural = applicability(obligation, answer)
        status, reason = structural["status"], structural["reason"]
        current = review is not None and (
            review.get("answer_sha256") == revision and review.get("source_sha256") == source
        )
        if status == "covered":
            if current:
                status, reason = review["status"], review["reason"]
            else:
                status = "withhold"
                reason = "An independent review of this source and answer revision is required."

        sources[obligation_id] = {
            "message_id": message["id"],
            "quote": obligation["quote"],
            "source_sha256": source,
            "status": status,
            "reason": reason,
            "structural_check": structural,
        }
    return {"task_id": task["id"], "answer_sha256": revision, "sources": sources}


def _demo():
    examples = Path(__file__).resolve().parents[1] / "examples"
    corpus = _read(examples / "corpus.json")
    ledger = build(corpus)
    reviewed = build(corpus, _read(examples / "reviews.json"))
    answer = _read(examples / "answer.json")
    preview = check_answer(ledger, answer)
    task = _find(ledger["tasks"], preview["task_id"], "task")
    neighbor = _find(ledger["obligations"], "axiom-trace", "obligation")
    decision = next(item for item in ledger["decisions"] if item["obligation_id"] == neighbor["id"])
    comparison = next(item for item in decision["candidates"] if item["task_id"] == task["id"])

    print(f"Semantic Correspondence Management {__version__}")
    print(f"{len(ledger['obligations'])} declared obligations in {len(ledger['tasks'])} tasks.")
    print("\nTwo correspondents can share this task.")
    for obligation in task["members"]:
        print(f"  {obligation['message_id']}  {obligation['quote']}")
    print("\nA neighboring question stays open on its own.")
    print(f"  {neighbor['message_id']}  {neighbor['quote']}")
    print(f"  {comparison['reason']}")
    print("\nOne proposed answer receives two source decisions.")
    print(f"  {answer['text']}")
    for source in preview["sources"].values():
        print(f"  {source['message_id']}  {source['status']}: {source['reason']}")
    print(f"\nApply the split review and the inbox has {len(reviewed['tasks'])} tasks.")
    cleared = sum(source["status"] == "covered" for source in preview["sources"].values())
    total = len(ledger["obligations"])
    print(f"\nStill owed: {total - cleared} of {total} obligations need a cleared answer.")
    print(f"  {cleared} cleared in this preview. Delivery and discharge are outside this demo.")



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--corpus", help="local message and obligation JSON or replay archive")
    parser.add_argument("--reviews", help="local separation decisions JSON")
    subcommands = parser.add_subparsers(dest="command", required=True)
    subcommands.add_parser("demo", help="walk through the built-in fictional correspondence")
    subcommands.add_parser("inbox", help="list tasks and messages without an index")
    subcommands.add_parser("ledger", help="show all messages, tasks, and decisions")
    subcommands.add_parser("task", help="show a task with its exact spans and decisions").add_argument("id")
    subcommands.add_parser("source", help="read an original message and its metadata").add_argument("id")
    subcommands.add_parser("check-answer", help="preview per-source answer applicability").add_argument("answer")
    historical = subcommands.add_parser("replay", help="rebuild the inbox as correspondence arrives")
    historical.add_argument("--at", help="inspect one inclusive cutoff, using a timestamp with timezone")
    args = parser.parse_args()

    if args.command == "demo" and (args.corpus is not None or args.reviews is not None):
        parser.error("demo uses the built-in sample")
    if args.command != "demo" and args.corpus is None:
        parser.error("--corpus is required for this command")

    try:
        if args.command == "demo":
            _demo()
            return
        corpus = _read(args.corpus)
        if args.command == "replay":
            if args.reviews is not None:
                raise ValueError("replay accepts only the incoming archive")
            for frame in replay(corpus, at=args.at):
                print(_show(frame))
            return

        corpus = with_message_fallback(corpus)
        reviews = _read(args.reviews) if args.reviews is not None else {}
        if not isinstance(reviews, dict):
            raise ValueError("reviews file must contain a JSON object")
        ledger = build(corpus, reviews)
        if args.command == "inbox":
            result = inbox(ledger)
        elif args.command == "ledger":
            result = ledger
        elif args.command == "task":
            task = _find(ledger["tasks"], args.id, "task")
            result = {**task, "decisions": [
                decision for decision in ledger["decisions"] if decision["task_id"] == args.id
            ]}
        elif args.command == "source":
            result = _find(ledger["messages"], args.id, "source")
        else:
            result = check_answer(ledger, _read(args.answer))
        print(_show(result, indent=2))
    except (OSError, ValueError, RecursionError) as error:
        parser.exit(2, f"scm: {str(error)!r}\n")


if __name__ == "__main__":
    main()
