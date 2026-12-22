from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


# Load datasets


human = pd.read_csv(ROOT / "ai_results/human_review.csv")

rules = pd.read_csv(ROOT / "rule_results/rule_results.csv")


# Select AI information


comparison = human[
    [
        "case_id",
        "concept",
        "expected_fault",
        "ai_root_cause",
        "human_decision",
        "human_correction",
        "final_diagnosis",
    ]
].copy()


# Add rule checker results


rule_data = rules[["case_id", "rule_triggered", "rule_result", "explanation"]]

comparison = comparison.merge(
    rule_data, on="case_id", how="left", validate="one_to_one"
)


# Determine AI/Human agreement


if comparison["rule_result"].isna().any() or set(human.case_id) != set(rules.case_id):
    raise ValueError("Rule results and human reviews must cover the same cases.")

comparison["ai_human_agreement"] = comparison["human_decision"].apply(
    lambda x: (
        "Yes" if x == "Accepted" else "No" if x in ("Edited", "Rejected") else "Pending"
    )
)


# Determine rule status


comparison["rule_requires_review"] = comparison["rule_result"].apply(
    lambda x: "Yes" if x == "REVIEW REQUIRED" else "No"
)


# Save comparison


comparison.to_csv(ROOT / "ai_results/ai_vs_rule_comparison.csv", index=False)


# Summary


total = len(comparison)

ai_accepted = (comparison["human_decision"] == "Accepted").sum()

ai_edited = (comparison["human_decision"] == "Edited").sum()

rule_faults = (comparison["rule_result"] == "FAULT DETECTED").sum()

rule_review = (comparison["rule_result"] == "REVIEW REQUIRED").sum()


print("========================================")
print("      AI vs RULE COMPARISON")
print("========================================")

print(f"Total cases:          {total}")
print(f"AI accepted:          {ai_accepted}")
print(f"AI edited:            {ai_edited}")
print(f"Rule faults detected: {rule_faults}")
print(f"Rule review required: {rule_review}")

print("\nSaved:")
print(ROOT / "ai_results/ai_vs_rule_comparison.csv")

print("========================================")
