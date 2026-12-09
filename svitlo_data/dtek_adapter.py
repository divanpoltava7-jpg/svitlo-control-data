"""DTEK candidate format; no production or redistribution approval."""
import re
from svitlo_data.oe_adapter import decode_slots

BASE = "https://raw.githubusercontent.com/uapowerguardkit/outage-data-ua/main/data/"
REGISTRY = {"dtek-dnipro":"dnipro", "dtek-kyiv-region":"kyiv-region",
            "dtek-kyiv":"kyiv", "dtek-odesa":"odesa"}

def make_adapter(operator, payload):
    region = REGISTRY[operator]
    if payload["regionId"] != region:
        raise ValueError("Unexpected region")
    status = payload["lastUpdateStatus"]
    if status.get("ok") is not True or status.get("status") != "parsed":
        raise ValueError("Upstream parse unsuccessful")
    def discover():
        return sorted({key[3:] for rows in payload["fact"]["data"].values()
                       for key in rows if re.fullmatch(r"GPV[0-9]+\.[0-9]+", key)
                       and int(key[3:].split(".")[0]) < 1000})
    def decode(day, group):
        if group not in discover():
            raise ValueError("Unknown group or separate operator")
        result = decode_slots(payload, day, group, operator, region, BASE+region+".json")
        result["source_schedule_updated_local"] = payload["fact"].get("update")
        result["source_fetch_updated_at"] = result.pop("source_updated_at")
        result["source_updated_at"] = None
        result["attention"] = payload.get("attention", {}).get("text")
        return result
    return {"discover": discover, "decode": decode}
