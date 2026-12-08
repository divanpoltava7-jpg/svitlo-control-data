"""Decode upstream schedules; provenance approval remains separate."""
from datetime import datetime
from svitlo_data.normalize import normalize_day, KYIV

SOURCE = "https://raw.githubusercontent.com/yaroslav2901/OE_OUTAGE_DATA/main/data/Poltavaoblenergo.json"
STATES = {"yes":("on","on"),"no":("off","off"),"first":("off","on"),
          "second":("on","off"),"mfirst":("unknown","on"),"msecond":("on","unknown")}

def decode(payload, day, group):
    if payload["regionId"] != "Poltava":
        raise ValueError("Unexpected region")
    matches = [rows for key, rows in payload["fact"]["data"].items()
               if datetime.fromtimestamp(int(key), KYIV).date().isoformat() == day]
    if len(matches) != 1:
        raise ValueError("Missing or ambiguous day")
    hours = matches[0]["GPV"+group]
    if set(hours) != {str(i) for i in range(1,25)}:
        raise ValueError("Incomplete day")
    rows, warnings = [], []
    def clock(m):
        return f"{m//60:02d}:{m%60:02d}"
    for h in range(24):
        code = hours[str(h+1)]
        for half,state in enumerate(STATES[code]):
            start = h*60+half*30
            row = {"start":clock(start),"end":clock(start+30),"state":state}
            rows.append(row)
            if state == "unknown":
                warnings.append(dict(row,state="maybe"))
    return {"operator":"poltavaoblenergo","group":group,"source":SOURCE,
            "source_updated_at":payload["lastUpdated"],
            "schedule_freshness_verified":False,"schedule":normalize_day(day,rows),
            "warnings":warnings}
