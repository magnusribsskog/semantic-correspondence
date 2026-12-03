"""Rebuild the ledger at historical cutoffs from an incoming-only archive."""

from copy import deepcopy
from datetime import datetime, timezone
from itertools import groupby

from .ledger import build, with_message_fallback


_REQUIRED = {"id", "sender", "subject", "body", "available_at"}
_OPTIONAL = {"source_url", "in_reply_to"}


def _instant(value):
    if isinstance(value, str):
        normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
        try:
            parsed = datetime.fromisoformat(normalized)
            if parsed.utcoffset() is not None:
                return parsed.astimezone(timezone.utc)
        except (ValueError, OverflowError):
            pass
    raise ValueError(f"expected an ISO 8601 timestamp with a timezone, got {value!r}")


def _events(archive):
    if not isinstance(archive, dict) or archive.keys() != {"project_id", "messages"}:
        raise ValueError("replay archive must contain only project_id and messages")
    project = archive["project_id"]
    if not isinstance(project, str) or not project.strip() or not isinstance(archive["messages"], list):
        raise ValueError("replay requires a nonblank project_id and a messages list")

    seen = set()
    events = []
    for position, message in enumerate(archive["messages"]):
        if (
            not isinstance(message, dict)
            or not _REQUIRED <= message.keys() <= _REQUIRED | _OPTIONAL
            or any(not isinstance(value, str) for value in message.values())
        ):
            raise ValueError(f"replay message {position} must contain only supported string fields")
        message_id = message["id"]
        if not message_id.strip() or not message["sender"].strip() or message_id in seen:
            raise ValueError(f"replay message {position} needs a unique id and a nonblank sender")
        seen.add(message_id)
        events.append((_instant(message["available_at"]), message.copy()))
    return sorted(events, key=lambda event: event[0])


def _frame(project_id, instant, visible, extract):
    corpus = {"messages": visible}
    if extract is None:
        corpus = with_message_fallback(corpus)
    else:
        corpus["obligations"] = extract(deepcopy(visible))
    return {
        "project_id": project_id,
        "as_of": instant.isoformat().replace("+00:00", "Z"),
        "ledger": build(corpus),
    }


def replay(archive, *, at=None, extract=None):
    """Yield an inclusive cutoff or advance once per distinct arrival instant.

    Equal instants arrive in one batch, in archive order. The optional offline
    extractor receives a copy of the visible messages and returns declarations
    in the usual ledger format. It receives neither archive metadata nor labels.
    """
    events = _events(archive)
    project = archive["project_id"]
    if at is not None:
        instant = _instant(at)
        visible = [message for arrived, message in events if arrived <= instant]
        yield _frame(project, instant, visible, extract)
        return

    visible = []
    for instant, batch in groupby(events, key=lambda event: event[0]):
        visible.extend(message for _, message in batch)
        yield _frame(project, instant, visible, extract)
