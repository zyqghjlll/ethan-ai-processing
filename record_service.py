"""Prepare a save request and delegate persistence to the record store."""

import json
from datetime import datetime, timezone

from record_store import write_record


def save_record(
    *,
    source_name: str,
    user_token: str,
    timestamp: str,
    content_json: str,
) -> int:
    """Validate and save a record from a caller's request."""
    if not source_name.strip() or not user_token.strip():
        raise ValueError("source_name and user_token must be nonempty")
    occurred_at = datetime.fromisoformat(timestamp)
    if occurred_at.utcoffset() is None:
        raise ValueError("timestamp must include a timezone offset")

    content = json.loads(content_json)
    if not isinstance(content, dict):
        raise ValueError("content_json must contain a JSON object")
    response_text = content.pop("response_text", None)
    if response_text is not None and not isinstance(response_text, str):
        raise ValueError("response_text must be a string or null")

    return write_record(
        source_name=source_name,
        user_token=user_token,
        occurred_at=occurred_at.astimezone(timezone.utc).isoformat(timespec="microseconds"),
        content_json=json.dumps(content, sort_keys=True, ensure_ascii=False, allow_nan=False),
        response_text=response_text,
    )
