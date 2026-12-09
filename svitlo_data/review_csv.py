"""Export private diagnostic review rows; never publish as verified schedules."""
import csv
import io
from .uem_sources import include_pending_candidates

FIELDS = ["region", "operator", "group", "date", "status", "off", "maybe", "on",
          "source_updated_at", "source_schedule_updated_local", "source_fetch_updated_at",
          "source", "official_url", "manual_review"]

def review_csv(report, official_urls=None):
    official_urls = official_urls or {}
    report = include_pending_candidates(report)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=FIELDS)
    writer.writeheader()
    def safe(value):
        value = str(value or "")
        return "'" + value if value.startswith(("=", "+", "-", "@", "\t", "\r")) else value
    for op in report["operators"]:
        for group in op["groups"] or op.get("expected_groups") or [{"group": "", "days": {}}]:
            for day in report["dates"]:
                data = group["days"].get(day, {})
                row = {"region": op["region"], "operator": op["operator"],
                       "group": group["group"], "date": day,
                       "status": "candidate_unverified" if "schedule" in data else
                           data.get("quality", op["status"]),
                       "manual_review": "pending", "official_url": official_urls.get(op["operator"], "")}
                for key in ("source", "source_updated_at", "source_schedule_updated_local", "source_fetch_updated_at"):
                    row[key] = data.get(key)
                for state, col in (("off","off"),("unknown","maybe"),("on","on")):
                    row[col] = "; ".join(
                        i["start"][11:16]+"–"+("24:00" if i["end"][:10] != day else i["end"][11:16])
                        for i in data.get("schedule", {}).get("intervals", []) if i["state"] == state)
                writer.writerow({k: safe(v) for k,v in row.items()})
    return out.getvalue()
