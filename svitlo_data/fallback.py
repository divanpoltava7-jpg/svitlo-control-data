"""Select a verified schedule without presenting stale data as current."""
from copy import deepcopy


def select_schedule(current: dict | None, previous: dict | None, *, identity: tuple[str, str, str]) -> dict:
    """Candidates must already have passed provenance and coverage validation.
    Identity is operator, group, date. Freshness must be reassessed by caller.
    """
    def eligible(candidate):
        return (isinstance(candidate, dict)
                and tuple(candidate.get("identity", ())) == identity
                and candidate.get("provenance_verified") is True
                and candidate.get("coverage_verified") is True
                and isinstance(candidate.get("schedule"), dict))
    for candidate, source in ((current, "current"), (previous, "fallback")):
        if eligible(candidate) and candidate.get("freshness") == "fresh":
            return {"status": "fresh", "source": source, "schedule": deepcopy(candidate["schedule"])}
    for candidate in (previous, current):
        if eligible(candidate) and candidate.get("freshness") == "stale":
            return {"status": "stale", "source": "historical", "schedule": None,
                    "last_known_schedule": deepcopy(candidate["schedule"])}
    return {"status": "unknown", "source": None, "schedule": None}
