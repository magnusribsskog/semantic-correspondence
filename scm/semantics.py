"""Conservative decisions over curator-authored declarations and answer receipts."""

import re
from collections.abc import Iterable, Mapping


_UNKNOWN = frozenset({"?", "ambiguous", "tbd", "uncertain", "unknown", "unspecified"})


# The topic given to a message nobody has read yet. It says nothing about the message.
UNREVIEWED_TOPIC = "Unreviewed correspondence"


def _is_known_text(value: object) -> bool:
    return (
        isinstance(value, str)
        and bool(value.strip())
        and value.strip().casefold() not in _UNKNOWN
    )


def _is_complete(value: object) -> bool:
    return isinstance(value, Mapping) and bool(value) and all(
        _is_known_text(key) and _is_known_text(detail)
        for key, detail in value.items()
    )


def is_uncertain(obligation: Mapping) -> bool:
    return (
        obligation.get("uncertain", False) is not False
        or not _is_complete(obligation.get("scope"))
        or not _is_complete(obligation.get("criteria"))
    )


def _retrieval_keys(obligation: Mapping) -> set[tuple[str, ...]]:
    keys = set()
    topic = obligation.get("topic")
    if isinstance(topic, str) and topic != UNREVIEWED_TOPIC:
        keys.update(("topic", word) for word in re.findall(r"[^\W_]+", topic.casefold()))

    scope = obligation.get("scope")
    if isinstance(scope, Mapping):
        keys.update(
            ("scope", key.strip().casefold(), value.strip().casefold())
            for key, value in scope.items()
            if _is_known_text(key) and _is_known_text(value)
        )

    criteria = obligation.get("criteria")
    if isinstance(criteria, Mapping):
        keys.update(
            ("criterion", key.strip().casefold())
            for key in criteria
            if _is_known_text(key)
        )
    return keys


def retrieve(incoming: Mapping, tasks: Iterable[dict]) -> list[dict]:
    """Return candidates in task ID order using shared retrieval keys."""
    keys = _retrieval_keys(incoming)
    return sorted(
        (task for task in tasks if keys & _retrieval_keys(task["anchor"])),
        key=lambda task: task["id"],
    )


def adjudicate(anchor: Mapping, incoming: Mapping) -> dict[str, str]:
    """Compare the incoming obligation to the task's defining obligation."""
    if is_uncertain(anchor) or is_uncertain(incoming):
        return {
            "decision": "uncertain",
            "reason": "One or both obligations lack a complete and certain declaration.",
        }
    if anchor["scope"] != incoming["scope"]:
        return {
            "decision": "separate",
            "reason": "The declared scopes differ. An answer to the task could miss the incoming scope.",
        }
    if anchor["criteria"] != incoming["criteria"]:
        return {
            "decision": "separate",
            "reason": "The required answer criteria or their definitions differ.",
        }
    return {
        "decision": "join",
        "reason": "The declared scope and all answer criteria match the task definition.",
    }


def applicability(obligation: Mapping, answer: Mapping) -> dict[str, str]:
    """Check structural evidence coverage independently for one obligation."""
    if is_uncertain(obligation):
        return {
            "status": "withhold",
            "reason": "This obligation lacks a complete and certain declaration.",
        }
    if answer.get("scope") != obligation["scope"]:
        return {
            "status": "withhold",
            "reason": "The answer's declared scope does not match this obligation.",
        }

    text = answer.get("text")
    evidence = answer.get("evidence")
    if not isinstance(text, str) or not isinstance(evidence, Mapping):
        return {
            "status": "withhold",
            "reason": "The answer text or its evidence receipts are missing.",
        }

    missing = []
    for criterion in sorted(obligation["criteria"]):
        excerpt = evidence.get(criterion)
        if not isinstance(excerpt, str) or not excerpt.strip() or excerpt not in text:
            missing.append(criterion)
    if missing:
        return {
            "status": "withhold",
            "reason": "Missing or invalid answer excerpts for " + ", ".join(missing) + ".",
        }
    return {
        "status": "covered",
        "reason": "The scope matches and every criterion names an excerpt in the answer. "
        "This check establishes structural evidence coverage only.",
    }
