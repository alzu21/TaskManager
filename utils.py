# utils.py
from datetime import datetime, timezone
from typing import Optional

def parse_iso_or_none(s: Optional[str]):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s)
    except Exception:
        # try fallback parsing
        try:
            return datetime.fromisoformat(s.replace("Z", "+00:00"))
        except Exception:
            return None

def is_overdue(task) -> bool:
    if task.get("completed"):
        return False
    due = parse_iso_or_none(task.get("due_date"))
    if not due:
        return False
    # compare in UTC
    now = datetime.now(timezone.utc)
    if due.tzinfo is None:
        # assume UTC if no tzinfo
        due = due.replace(tzinfo=timezone.utc)
    return due < now
