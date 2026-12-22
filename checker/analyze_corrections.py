from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


# Load human review data


df = pd.read_csv(ROOT / "ai_results/human_review.csv")


# Select cases where human edited the AI


corrections = df[df["human_decision"] == "Edited"].copy()


# Keep useful columns


corrections = corrections[
    [
        "case_id",
        "concept",
        "expected_fault",
        "ai_root_cause",
        "human_correction",
        "review_reason",
        "final_diagnosis",
    ]
]


# Save correction analysis


corrections.to_csv(ROOT / "ai_results/ai_corrections.csv", index=False)


# Display summary


print("========================================")
print("       AI CORRECTION ANALYSIS")
print("========================================")

print(f"Total corrections: {len(corrections)}")

print("\nCorrected cases:")
print("----------------------------------------")

for _, row in corrections.iterrows():
    print(f"Case {int(row['case_id'])}: {row['concept']}")

print("\n----------------------------------------")

print("Saved:")
print(ROOT / "ai_results/ai_corrections.csv")

print("========================================")
