from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

# Load human review data
df = pd.read_csv(ROOT / "ai_results/human_review.csv")

# Total cases
total = df.human_decision.isin(["Accepted", "Edited", "Rejected"]).sum()

# Count decisions
accepted = (df["human_decision"] == "Accepted").sum()
edited = (df["human_decision"] == "Edited").sum()
rejected = (df["human_decision"] == "Rejected").sum()

# Calculate percentages
agreement_rate = (accepted / max(total, 1)) * 100
correction_rate = (edited / max(total, 1)) * 100
rejection_rate = (rejected / max(total, 1)) * 100

print("========================================")
print("        NETSAGE AI METRICS")
print("========================================")

print(f"Reviewed cases:       {total}")
print(f"Accepted:          {accepted}")
print(f"Edited:            {edited}")
print(f"Rejected:          {rejected}")

print("\n----------------------------------------")

print(f"AI/Human Agreement: {agreement_rate:.2f}%")
print(f"Correction Rate:    {correction_rate:.2f}%")
print(f"Rejection Rate:     {rejection_rate:.2f}%")

print("\n========================================")
