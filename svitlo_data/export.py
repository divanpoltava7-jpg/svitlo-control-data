"""Pilot export contract. Never labels fixture data as live."""
from svitlo_data.normalize import normalize_day

def pilot_fixture():
    day = "2026-12-08"
    rows = [{"start":a,"end":b,"state":"off"} for a,b in
            [("04:30","06:30"),("10:30","14:00"),("16:30","20:00"),("22:30","24:00")]]
    return {"schema_version":1,"test_only":True,"schedule_freshness_verified":False,
            "operator":"poltavaoblenergo","group":"3.2",
            "schedule":normalize_day(day,rows,complete_off_only=True)}

if __name__ == "__main__":
    import json
    print(json.dumps(pilot_fixture(),ensure_ascii=False))
