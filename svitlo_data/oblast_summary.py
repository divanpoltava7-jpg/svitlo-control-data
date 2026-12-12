"""Summarize candidate review coverage for the 16 configured oblasts; not production data."""
import argparse
import csv
from collections import defaultdict

FIELDS = ["oblast", "date", "operators", "candidate_groups", "total_groups", "missing_groups", "coverage_percent", "verification"]

def generate(registry_path, review_path, output_path):
    with open(registry_path, encoding="utf-8-sig", newline="") as f:
        registry = list(csv.DictReader(f))
    with open(review_path, encoding="utf-8-sig", newline="") as f:
        reviews = list(csv.DictReader(f))
    if len(registry) != 16 or len({r["oblast"] for r in registry}) != 16:
        raise ValueError("Expected exactly 16 unique oblasts")
    dates = sorted({r["date"] for r in reviews if r["date"]})
    if not dates:
        raise ValueError("No review dates")
    groups = defaultdict(dict)
    for row in reviews:
        key = (row["operator"], row["date"])
        group = row["group"]
        if not group:
            continue
        filled = row["status"] == "candidate_unverified" and any(row.get(k) for k in ("on", "off", "maybe"))
        groups[key][group] = groups[key].get(group, False) or filled
    with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for entry in registry:
            operators = entry["operators"].split(";")
            for day in dates:
                per_operator = [groups.get((op, day), {}) for op in operators]
                total = sum(len(g) for g in per_operator)
                filled = sum(sum(g.values()) for g in per_operator)
                writer.writerow({
                    "oblast": entry["oblast"], "date": day, "operators": entry["operators"],
                    "candidate_groups": filled, "total_groups": total,
                    "missing_groups": total - filled,
                    "coverage_percent": round(100 * filled / total, 1) if total else "",
                    "verification": "unverified",
                })

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", default="oblast_coverage_16.csv")
    parser.add_argument("--review", default="review.csv")
    parser.add_argument("--output", default="oblast_daily_coverage.csv")
    args = parser.parse_args()
    generate(args.registry, args.review, args.output)
