"""Export private diagnostic review rows; never publish as verified schedules."""
import csv
import io
from .uem_sources import include_pending_candidates, SOURCES, REFERENCE
from .oe_adapter import REGISTRY as OE_REGISTRY
from .dtek_adapter import REGISTRY as DTEK_REGISTRY

FIELDS = ["region", "operator", "group", "date", "status", "off", "maybe", "on", "unknown",
          "source_updated_at", "source_schedule_updated_local", "source_fetch_updated_at",
          "source", "provider", "github_repository", "adapter", "source_format", "official_url", "manual_review"]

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
                operator = op["operator"]
                if operator in OE_REGISTRY:
                    row.update(provider="OE_OUTAGE_DATA", github_repository="https://github.com/yaroslav2901/OE_OUTAGE_DATA", adapter="oe_adapter", source_format="json")
                elif operator in DTEK_REGISTRY:
                    row.update(provider="outage-data-ua", github_repository="https://github.com/uapowerguardkit/outage-data-ua", adapter="dtek_adapter", source_format="json")
                elif operator in SOURCES:
                    row.update(provider="Ukraine Energy Monitor (reference)", github_repository="https://github.com/fastiuk/ukraine-energy-monitor", adapter="cek_adapter" if operator == "cek" else "pending", source_format=SOURCES[operator][1])
                for state, col in (("off","off"),("on","on"),("unknown","unknown")):
                    row[col] = "; ".join(
                        i["start"][11:16]+"–"+("24:00" if i["end"][:10] != day else i["end"][11:16])
                        for i in data.get("schedule", {}).get("intervals", []) if i["state"] == state)
                # UNKNOWN coverage is not an explicitly published MAYBE outage.
                row["maybe"] = "; ".join(
                    i["start"][11:16] + "–" +
                    ("24:00" if i["end"][:10] != day else i["end"][11:16])
                    for i in data.get("warnings", []) if i.get("state") == "maybe"
                )
                writer.writerow({k: safe(v) for k,v in row.items()})
    return out.getvalue()
