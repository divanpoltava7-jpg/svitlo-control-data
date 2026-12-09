"""Test-only multi-operator audit with isolated failures and explicit coverage."""
def audit_all(catalog, adapters, dates):
    dates = list(dict.fromkeys(dates))
    result = []
    for op in catalog["operators"]:
        row = {"region": op["region"], "operator": op["id"], "groups": [], "errors": [],
               "status": "not_connected"}
        result.append(row)
        adapter = adapters.get(op["id"])
        if adapter is None:
            continue
        row["status"] = "candidate_unverified"
        try:
            groups = sorted(set(adapter["discover"]()))
            if not groups:
                raise ValueError("No groups")
        except Exception:
            row["status"] = "error"
            row["errors"].append({"reason": "discovery_failed"})
            continue
        for group in groups:
            entry = {"group": group, "days": {}}
            row["groups"].append(entry)
            for day in dates:
                try:
                    data = adapter["decode"](day, group)
                    if data["operator"] != op["id"] or data["group"] != group:
                        raise ValueError("Identity mismatch")
                    entry["days"][day] = dict(data, schedule_freshness_verified=False)
                except Exception:
                    entry["days"][day] = {"quality": "missing_or_invalid"}
                    row["errors"].append({"group": group, "date": day, "reason": "missing_or_invalid"})
    return {"schema_version": 1, "test_only": True, "production_ready": False,
            "dates": dates, "operators": result,
            "summary": {"regions": len({r["region"] for r in result}),
                        "operators": len(result),
                        "groups_discovered": sum(len(r["groups"]) for r in result),
                        "errors": sum(len(r["errors"]) for r in result)}}
