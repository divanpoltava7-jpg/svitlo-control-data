"""Conservative freshness checks for published schedules."""
from datetime import datetime, timedelta, timezone


def _utc(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Timezone-aware timestamp required")
    return value.astimezone(timezone.utc)


def assess_freshness(*, fetched_at: datetime, now: datetime,
                     valid_until: datetime | None,
                     max_fetch_age: timedelta,
                     coverage_verified: bool) -> str:
    """Return fresh, stale or unknown; never infer actual power availability.

    Explicit source validity and fetch recency are separate requirements.
    A missing validity bound cannot be treated as verified freshness.
    """
    now, fetched_at = _utc(now), _utc(fetched_at)
    if max_fetch_age <= timedelta(0):
        raise ValueError("Positive fetch age required")
    if fetched_at > now:
        return "unknown"
    if valid_until is not None and _utc(valid_until) <= now:
        return "stale"
    if now - fetched_at > max_fetch_age:
        return "stale"
    if not coverage_verified or valid_until is None:
        return "unknown"
    return "fresh"
