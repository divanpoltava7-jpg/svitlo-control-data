"""Normalize published daily schedules, not actual power availability."""
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

KYIV = ZoneInfo("Europe/Kyiv")


def normalize_day(day: str, intervals: list[dict], *, complete_off_only: bool = False) -> dict:
    """Input: local HH:MM boundaries and on/off/unknown states.
    Only explicitly verified complete off-only feeds may infer on gaps.
    DST ambiguity is rejected rather than silently resolved.
    """
    d = date.fromisoformat(day)
    def boundary(value):
        if value == "24:00":
            naive = datetime.combine(d + timedelta(days=1), time())
        else:
            if not isinstance(value, str) or len(value) != 5 or value[2] != ":":
                raise ValueError("Expected HH:MM")
            naive = datetime.combine(d, time.fromisoformat(value))
        a = naive.replace(tzinfo=KYIV, fold=0)
        b = naive.replace(tzinfo=KYIV, fold=1)
        if a.utcoffset() != b.utcoffset():
            raise ValueError("Ambiguous or nonexistent local boundary")
        return a.astimezone(timezone.utc)

    start, end = boundary("00:00"), boundary("24:00")
    rows = []
    for item in intervals:
        a, b = boundary(item["start"]), boundary(item["end"])
        state = item["state"]
        if state not in ("on", "off", "unknown") or not start <= a < b <= end:
            raise ValueError("Invalid interval")
        if complete_off_only and state != "off":
            raise ValueError("Expected off-only feed")
        rows.append((a, b, state))
    rows.sort()
    result = []
    def append(a, b, state):
        if a == b:
            return
        if result and result[-1][1] == a and result[-1][2] == state:
            result[-1] = (result[-1][0], b, state)
        else:
            result.append((a, b, state))
    cursor = start
    gap = "on" if complete_off_only else "unknown"
    for a, b, state in rows:
        if a < cursor:
            raise ValueError("Overlapping intervals")
        append(cursor, a, gap)
        append(a, b, state)
        cursor = b
    append(cursor, end, gap)
    totals = {s: 0 for s in ("on", "off", "unknown")}
    output = []
    for a, b, state in result:
        totals[state] += int((b-a).total_seconds() // 60)
        output.append({"start": a.astimezone(KYIV).isoformat(),
                       "end": b.astimezone(KYIV).isoformat(),
                       "start_utc": a.isoformat(), "end_utc": b.isoformat(),
                       "state": state})
    return {"date": day, "timezone": "Europe/Kyiv", "kind": "planned",
            "intervals": output, "minutes": totals}
