from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


# Load comparison data


df = pd.read_csv(ROOT / "ai_results/ai_vs_rule_comparison.csv")


# Create three-way analysis


df["human_final_available"] = df["final_diagnosis"].notna()


df["ai_required_correction"] = df["human_decision"].apply(
    lambda x: "Yes" if x == "Edited" else "No"
)


# Analyze rule outcome


df["rule_status"] = df["rule_result"].fillna("UNKNOWN")


# Categorize cases


def classify(row):

    if row["human_decision"] == "Edited":
        if row["rule_result"] == "REVIEW REQUIRED":
            return "AI Edited / Rule Deferred"

        return "AI Edited / Rule Detected Fault"

    if row["human_decision"] == "Accepted":
        if row["rule_result"] == "FAULT DETECTED":
            return "AI Accepted / Rule Detected Fault"

        if row["rule_result"] == "REVIEW REQUIRED":
            return "AI Accepted / Rule Deferred"

        return "AI Accepted / Rule No Fault"

    return "Other"


df["three_way_category"] = df.apply(classify, axis=1)


# Save detailed report


df.to_csv(ROOT / "ai_results/final_comparison_report.csv", index=False)


# Summary


print("========================================")
print("       THREE-WAY ANALYSIS")
print("========================================")

print(f"Total cases: {len(df)}")

print("\nCategories:")
print("----------------------------------------")

print(df["three_way_category"].value_counts())


print("\n----------------------------------------")

print("AI Human Agreement:")

print((df["human_decision"] == "Accepted").sum())

print("\nAI Human Corrections:")

print((df["human_decision"] == "Edited").sum())

print("\nRule Faults:")

print((df["rule_result"] == "FAULT DETECTED").sum())

print("\nRule Deferred:")

print((df["rule_result"] == "REVIEW REQUIRED").sum())


print("\nSaved:")
print(ROOT / "ai_results/final_comparison_report.csv")

print("========================================")
