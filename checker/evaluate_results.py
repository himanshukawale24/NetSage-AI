import json
import os
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

# Load the original cases
cases = pd.read_csv(ROOT / "data/cases.csv")

results = []

for _, case in cases.iterrows():
    case_id = int(case["case_id"])

    result_file = ROOT / f"ai_results/case_{case_id:02d}_response.json"

    # Check whether Gemini has processed this case
    if not os.path.exists(result_file):
        results.append(
            {
                "case_id": case_id,
                "concept": case["concept"],
                "expected_fault": case["expected_fault"],
                "ai_root_cause": "",
                "ai_confidence": "",
                "ai_evidence": "",
                "ai_osi_layer": "",
                "ai_next_command": "",
                "ai_fix_steps": "",
                "status": "PENDING",
            }
        )

        continue

    # Read Gemini result
    with open(result_file, "r", encoding="utf-8") as file:
        ai_result = json.load(file)

    fields = (
        "root_cause",
        "confidence",
        "evidence",
        "osi_layer",
        "next_command",
        "fix_steps",
    )
    if not isinstance(ai_result, dict) or not all(
        isinstance(ai_result.get(k), str) and ai_result[k].strip() for k in fields
    ):
        raise ValueError(f"Incomplete AI response in {result_file}")
    results.append(
        {
            "case_id": case_id,
            "concept": case["concept"],
            "expected_fault": case["expected_fault"],
            "ai_root_cause": ai_result.get("root_cause", ""),
            "ai_confidence": ai_result.get("confidence", ""),
            "ai_evidence": ai_result.get("evidence", ""),
            "ai_osi_layer": ai_result.get("osi_layer", ""),
            "ai_next_command": ai_result.get("next_command", ""),
            "ai_fix_steps": ai_result.get("fix_steps", ""),
            "status": "READY_FOR_REVIEW",
        }
    )


# Create evaluation table
evaluation = pd.DataFrame(results)

# Save it
evaluation.to_csv(ROOT / "ai_results/evaluation.csv", index=False)

print("========================================")
print("       EVALUATION COMPLETE")
print("========================================")

print(f"Total cases: {len(evaluation)}")
print("Ready for review:", (evaluation["status"] == "READY_FOR_REVIEW").sum())
print("Pending:", (evaluation["status"] == "PENDING").sum())

print("\nSaved:")
print(ROOT / "ai_results/evaluation.csv")
