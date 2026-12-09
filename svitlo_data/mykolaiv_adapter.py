"""Mykolaiv official queue, time-series and active schedule candidate decoder."""
from datetime import datetime
from .normalize import normalize_day, KYIV
from .uem_sources import SOURCES, expected_groups

def make_adapter(queues, series, days):
    names = {q["name"]: q["id"] for q in queues if q["name"] in expected_groups("mykolaivoblenergo")}
    if not names or len(set(names.values())) != len(names):
        raise ValueError("Invalid queue registry")
    times = {s["id"]: s for s in series}
    def decode(day, group):
        matches = [d for d in days if datetime.fromisoformat(d["from"]).astimezone(KYIV).date().isoformat() == day]
        if len(matches) != 1:
            raise ValueError("Missing or ambiguous day")
        rows = []
        for slot in matches[0]["series"]:
            if slot["outage_queue_id"] != names[group]:
                continue
            t = times[slot["time_series_id"]]
            start, end = t["start"][:5], t["end"][:5]
            if end == "00:00":
                end = "24:00"
            state = {"OFF":"off","SURE_OFF":"off","PROBABLY_OFF":"unknown","ENABLE":"on"}[slot["type"]]
            rows.append({"start":start,"end":end,"state":state})
        if not rows:
            raise ValueError("No explicit queue intervals")
        return {"operator":"mykolaivoblenergo","group":group,"source":SOURCES["mykolaivoblenergo"][0],
                "source_updated_at":None,"schedule_freshness_verified":False,
                "schedule":normalize_day(day,rows)}
    return {"discover":lambda:sorted(names),"decode":decode}
