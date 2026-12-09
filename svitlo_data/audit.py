"""Read-only pilot audit: enumerate catalog and isolate invalid group schedules."""
from svitlo_data.oe_adapter import decode

def audit(catalog, payload, day):
    result = []
    for operator in catalog["operators"]:
        row = {"region": operator["region"], "operator": operator["id"],
               "status": "not_connected", "groups": [], "errors": []}
        result.append(row)
        if operator["id"] != "poltavaoblenergo":
            continue
        row["status"] = "unverified"
        for q in range(1, 7):
            for s in (1, 2):
                group = f"{q}.{s}"
                try:
                    row["groups"].append(decode(payload, day, group))
                except (ValueError, KeyError, TypeError, OverflowError, OSError):
                    row["errors"].append({"group": group, "reason": "invalid_or_missing"})
    return {"date": day, "test_only": True, "operators": result}
