"""Build a replayable task ledger from local correspondence and annotations."""

from copy import deepcopy
from difflib import get_close_matches
from unicodedata import normalize

from . import semantics


OBLIGATION_FIELDS = ("id", "message_id", "quote", "topic", "question", "scope", "criteria", "uncertain")


def _require_strings(record, fields, path, *, allow_blank=()):
    if not isinstance(record, dict):
        raise ValueError(f"{path} must be an object")
    for field in fields:
        value = record.get(field)
        if not isinstance(value, str) or (field not in allow_blank and not value.strip()):
            raise ValueError(f"{path}.{field} must be a string" + (
                "" if field in allow_blank else " with non-whitespace content"
            ))


def _no_near_misses(record, fields, path):
    """Other fields are welcome, but one that is almost ours is a slip, and must not pass in silence."""
    for key in record:
        near = [] if key in fields else get_close_matches(key.casefold(), fields, n=1, cutoff=0.8)
        if near:
            raise ValueError(f"{path} has a field {key!r}: did you mean {near[0]!r}?")


def _plain(text):
    return normalize("NFC", text.replace("\r\n", "\n"))


def _records(corpus, key):
    records = corpus.get(key)
    if not isinstance(records, list):
        raise ValueError(f"corpus.{key} must be a list")
    return deepcopy(records)


def _messages_by_id(messages):
    indexed = {}
    for index, message in enumerate(messages):
        _require_strings(
            message, ("id", "sender", "subject", "body"),
            f"messages[{index}]", allow_blank=("subject", "body"),
        )
        message_id = message["id"]
        if message_id in indexed:
            raise ValueError(f"duplicate message id {message_id!r}")
        indexed[message_id] = message
    return indexed


def _validate_obligations(obligations, messages):
    seen = set()
    faults = []
    for index, obligation in enumerate(obligations):
        path = f"obligations[{index}]"
        _require_strings(obligation, ("id", "message_id", "quote", "topic", "question"), path)
        _no_near_misses(obligation, OBLIGATION_FIELDS, path)
        obligation_id = obligation["id"]
        if obligation_id in seen:
            raise ValueError(f"duplicate obligation id {obligation_id!r}")
        seen.add(obligation_id)

        for field in ("scope", "criteria"):
            value = obligation.get(field)
            if not isinstance(value, dict) or any(
                not isinstance(key, str) or not key.strip()
                or not isinstance(item, str) or not item.strip()
                for key, item in value.items()
            ):
                raise ValueError(f"{path}.{field} must map nonblank strings to nonblank strings")
        if "uncertain" in obligation and not isinstance(obligation["uncertain"], bool):
            raise ValueError(f"{path}.uncertain must be a boolean")

        message_id = obligation["message_id"]
        if message_id not in messages:
            raise ValueError(f"{path} references unknown message id {message_id!r}")
        body = messages[message_id]["body"]
        quote = obligation["quote"]
        start = body.find(quote)
        if start == -1:
            looks_alike = _plain(quote) in _plain(body)
            faults.append(f"{path}.quote ({obligation_id!r}) does not appear in message {message_id!r}" + (
                ", though it looks the same: the line endings or the accents are stored differently" if looks_alike else ""
            ))
            continue
        if body.find(quote, start + 1) != -1:
            faults.append(
                f"{path}.quote ({obligation_id!r}) occurs more than once in message {message_id!r}: take in more of the text around it"
            )
            continue
        obligation["start"] = start
        obligation["end"] = start + len(quote)
    if faults:
        raise ValueError("; ".join(faults))
    return seen


def _validate_reviews(reviews, obligation_ids):
    if not isinstance(reviews, dict):
        raise ValueError("reviews must be an object keyed by obligation id")
    for obligation_id, review in reviews.items():
        if obligation_id not in obligation_ids:
            raise ValueError(f"review references unknown obligation id {obligation_id!r}")
        path = f"reviews[{obligation_id!r}]"
        _require_strings(review, ("action", "reason"), path)
        if review["action"] != "separate" or review.keys() != {"action", "reason"}:
            raise ValueError(f"{path} must specify a separate action and reason")


def _candidate_decisions(obligation, tasks):
    return [
        {"task_id": task["id"], **semantics.adjudicate(task["anchor"], obligation)}
        for task in semantics.retrieve(obligation, tasks)
    ]


def _assignment(candidates, review, set_apart):
    if review is not None:
        return None, "separate", review["reason"]
    eligible = [candidate for candidate in candidates if candidate["decision"] == "join"]
    if any(candidate["task_id"] in set_apart for candidate in eligible):
        return None, "create", "A reader set a matching task apart. Kept separate for review."
    if len(eligible) == 1:
        return eligible[0]["task_id"], "join", eligible[0]["reason"]
    if eligible:
        return None, "create", "Multiple tasks qualify. Kept separate for review."
    if any(candidate["decision"] == "uncertain" for candidate in candidates):
        return None, "create", "No candidate qualified and at least one comparison was uncertain."
    if candidates:
        return None, "create", "No candidate covered the obligation's declared scope and criteria."
    return None, "create", "No candidate tasks were retrieved."


def build(corpus, reviews=None):
    """Validate sources and derive tasks in corpus order without modifying inputs.

    Each source span uses a zero-based start and an exclusive end in the
    decoded message body. Task identifiers come from their anchor obligation.
    A separation review is replayed from the same inputs and can be undone
    by removing that review.
    """
    if not isinstance(corpus, dict):
        raise ValueError("corpus must be an object")
    messages = _records(corpus, "messages")
    obligations = _records(corpus, "obligations")
    message_index = _messages_by_id(messages)
    obligation_ids = _validate_obligations(obligations, message_index)
    reviews = {} if reviews is None else reviews
    _validate_reviews(reviews, obligation_ids)

    tasks = {}
    set_apart = set()    # tasks a review asked to keep apart: they match, but nothing joins them
    decisions = []
    for obligation in obligations:
        obligation_id = obligation["id"]
        candidates = _candidate_decisions(obligation, tasks.values())
        task_id, action, reason = _assignment(candidates, reviews.get(obligation_id), set_apart)
        if task_id is None:
            task_id = f"task:{obligation_id}"
            tasks[task_id] = {"id": task_id, "anchor": obligation, "members": []}
            if action == "separate":
                set_apart.add(task_id)
        tasks[task_id]["members"].append(obligation)
        decisions.append({
            "obligation_id": obligation_id,
            "task_id": task_id,
            "action": action,
            "reason": reason,
            "candidates": candidates,
        })

    return {
        "messages": messages,
        "obligations": obligations,
        "tasks": list(tasks.values()),
        "decisions": decisions,
    }


def with_message_fallback(corpus):
    """Put undeclared text before the reader with an explicit uncertainty flag."""
    if not isinstance(corpus, dict):
        return corpus
    _no_near_misses(corpus, ("messages", "obligations"), "corpus")
    if "obligations" in corpus:
        return corpus
    messages = corpus.get("messages")
    obligations = []
    if isinstance(messages, list):
        for message in messages:
            if not isinstance(message, dict):
                continue
            message_id, body = message.get("id"), message.get("body")
            if isinstance(message_id, str) and isinstance(body, str) and body.strip():
                obligations.append({
                    "id": f"unreviewed:{message_id}",
                    "message_id": message_id,
                    "quote": body,
                    "topic": semantics.UNREVIEWED_TOPIC,
                    "question": "Read the original and identify any obligations.",
                    "scope": {},
                    "criteria": {},
                    "uncertain": True,
                })
    return {**corpus, "obligations": obligations}
