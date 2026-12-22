"""Export only public, educational lab data for the static website."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def export():
    reviews = {r["case_id"]: r for r in rows("ai_results/human_review.csv")}
    rules = {r["case_id"]: r for r in rows("rule_results/rule_results.csv")}
    cases = []
    for c in rows("data/cases.csv"):
        key = c["case_id"]
        cases.append({**c, **reviews[key], **rules[key], "case_id": int(key)})
    dest = ROOT / "frontend" / "public" / "cases.json"
    dest.write_text(json.dumps(cases, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return cases


if __name__ == "__main__":
    export()
