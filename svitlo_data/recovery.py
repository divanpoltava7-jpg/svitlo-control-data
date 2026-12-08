"""Offline recovery for one operator/group/day; upstream validation required."""
from datetime import datetime, timedelta
from pathlib import Path
from svitlo_data.freshness import assess_freshness
from svitlo_data.fallback import select_schedule
from svitlo_data.storage import load_snapshot, save_snapshot


def recover(path: Path, current: dict | None, *, identity: tuple[str, str, str],
            now: datetime, max_fetch_age: timedelta) -> dict:
    def checked(candidate):
        if not isinstance(candidate, dict):
            return None
        key = candidate.get("identity")
        if not isinstance(key, (list, tuple)) or tuple(key) != identity:
            return None
        try:
            validity = candidate.get("valid_until")
            status = assess_freshness(
                fetched_at=datetime.fromisoformat(candidate["fetched_at"]),
                valid_until=datetime.fromisoformat(validity) if validity else None,
                now=now, max_fetch_age=max_fetch_age,
                coverage_verified=candidate.get("coverage_verified") is True)
        except (ValueError, TypeError, KeyError):
            return None
        return dict(candidate, freshness=status)

    current = checked(current)
    previous = checked(load_snapshot(path))
    result = select_schedule(current, previous, identity=identity)
    if result["source"] == "current":
        save_snapshot(path, current)
    return result
