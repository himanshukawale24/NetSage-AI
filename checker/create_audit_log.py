from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


# Load human review data


df = pd.read_csv(ROOT / "ai_results/human_review.csv")


# Create Responsible AI audit log


audit_log = df[
    [
        "case_id",
        "concept",
        "expected_fault",
        "ai_root_cause",
        "ai_confidence",
        "ai_evidence",
        "ai_osi_layer",
        "ai_next_command",
        "ai_fix_steps",
        "human_decision",
        "human_correction",
        "review_reason",
        "final_diagnosis",
        "status",
    ]
].copy()


# Add audit information


audit_log["human_review_required"] = [
    "No"
    if decision in ("Accepted", "Edited", "Rejected")
    else "Yes"
    if status == "READY_FOR_REVIEW"
    else "Pending"
    for decision, status in zip(df.human_decision, df.status)
]

audit_log["ai_was_modified"] = audit_log["human_decision"].apply(
    lambda x: "Yes" if x == "Edited" else "No"
)


# Save audit log


audit_log.to_csv(ROOT / "ai_results/responsible_ai_audit_log.csv", index=False)


# Display summary


print("========================================")
print("     RESPONSIBLE AI AUDIT LOG")
print("========================================")

print(f"Total cases: {len(audit_log)}")

print("Human-edited cases:", (audit_log["ai_was_modified"] == "Yes").sum())

print("Accepted cases:", (audit_log["human_decision"] == "Accepted").sum())

print("Rejected cases:", (audit_log["human_decision"] == "Rejected").sum())

print("\nSaved:")
print(ROOT / "ai_results/responsible_ai_audit_log.csv")

print("========================================")
