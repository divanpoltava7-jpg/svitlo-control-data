"""Read-only candidate collection; output is for private manual review."""
import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path
from urllib.request import Request, urlopen
from . import oe_adapter, dtek_adapter, cek_adapter, mykolaiv_adapter
from .normalize import KYIV
from .mass_audit import audit_all
from .review_csv import review_csv
from .uem_sources import SOURCES

def fetch_json(url):
    req = Request(url, headers={"User-Agent": "SvitloControlData/0.1 (private schedule review)", "Accept": "application/json"})
    with urlopen(req, timeout=15) as response:
        raw = response.read(4_000_001)
    if len(raw) > 4_000_000:
        raise ValueError("Response too large")
    return json.loads(raw)

def collect(catalog, dates, fetch=fetch_json):
    adapters, failures = {}, {}
    sources = [(op, oe_adapter.SOURCE.rsplit("/",1)[0]+"/"+name[0]+".json",
                lambda payload, op=op: oe_adapter.make_adapter(op,payload))
               for op,name in oe_adapter.REGISTRY.items()]
    sources += [(op,dtek_adapter.BASE+name+".json",
                 lambda payload, op=op: dtek_adapter.make_adapter(op,payload))
                for op,name in dtek_adapter.REGISTRY.items()]
    sources.append(("cek", SOURCES["cek"][0], cek_adapter.make_adapter))
    for op,url,make in sources:
        try:
            adapters[op] = make(fetch(url))
        except Exception as exc:
            failures[op] = type(exc).__name__
    try:
        base = "https://off.energy.mk.ua/api/"
        adapters["mykolaivoblenergo"] = mykolaiv_adapter.make_adapter(
            fetch(base+"outage-queue/by-type/3"),
            fetch(base+"schedule/time-series"),
            fetch(base+"v2/schedule/active"))
    except Exception as exc:
        failures["mykolaivoblenergo"] = type(exc).__name__
    report = audit_all(catalog, adapters, dates)
    report["fetch_failures"] = failures
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", default="catalog.json")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    today = datetime.now(KYIV).date()
    report = collect(json.loads(Path(args.catalog).read_text()),
                     [today.isoformat(), (today+timedelta(days=1)).isoformat()])
    Path(args.output).write_text(review_csv(report), encoding="utf-8-sig")
    print(json.dumps({"summary": report["summary"], "fetch_failures": report["fetch_failures"]}))

if __name__ == "__main__":
    main()
