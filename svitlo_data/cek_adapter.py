"""Decode CEK candidate data from the documented YASNO dso 303 endpoint."""
from datetime import datetime
from .normalize import normalize_day
from .uem_sources import SOURCES, expected_groups

def make_adapter(payload):
    allowed = set(expected_groups("cek"))
    if not isinstance(payload, dict) or not payload or not set(payload) <= allowed:
        raise ValueError("Unexpected CEK groups")
    def decode(day, group):
        item = payload[group]
        matches = [item[k] for k in ("today", "tomorrow")
                   if isinstance(item.get(k), dict) and item[k].get("date", "")[:10] == day]
        if len(matches) != 1:
            raise ValueError("Missing or ambiguous date")
        plan = matches[0]
        if plan["status"] not in ("ScheduleApplies", "NoOutages"):
            raise ValueError("Schedule unavailable")
        rows = []
        def hm(n):
            if type(n) is not int or not 0 <= n <= 1440:
                raise ValueError("Invalid minute")
            return f"{n//60:02}:{n%60:02}"
        for slot in plan["slots"]:
            state = {"Definite": "off", "NotPlanned": "on", "Possible": "unknown"}[slot["type"]]
            rows.append({"start": hm(slot["start"]), "end": hm(slot["end"]), "state": state})
        if plan["status"] == "NoOutages":
            if any(row["state"] != "on" for row in rows):
                raise ValueError("Conflicting no-outage status")
            rows = [{"start": "00:00", "end": "24:00", "state": "on"}]
        if not rows:
            raise ValueError("Empty schedule")
        stamp = datetime.fromisoformat(item["updatedOn"])
        if stamp.utcoffset() is None:
            raise ValueError("Missing update timezone")
        return {"operator": "cek", "group": group, "source": SOURCES["cek"][0],
                "source_updated_at": stamp.isoformat(), "schedule_freshness_verified": False,
                "schedule": normalize_day(day, rows)}
    return {"discover": lambda: sorted(payload), "decode": decode}
