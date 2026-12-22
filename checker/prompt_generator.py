import os
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

# Load the cases
cases = pd.read_csv(ROOT / "data/cases.csv")

# Load the AI instructions
with open(ROOT / "prompts/diagnose_prompt.md", "r", encoding="utf-8") as file:
    base_prompt = file.read()

# Create output folder


os.makedirs(ROOT / "ai_prompts", exist_ok=True)

print("========================================")
print("       NetSage AI Prompt Generator")
print("========================================")

print(f"Total cases: {len(cases)}")

for index, case in cases.iterrows():
    case_prompt = f"""
{base_prompt}

# CASE TO DIAGNOSE

Case ID:
{case["case_id"]}

Symptom:
{case["symptom"]}

Topology:
{case["topology_note"]}

Show Outputs:
{case["show_outputs"]}

## Instructions

Diagnose this case using only the symptom,
topology and provided evidence.

Do not use or infer the expected fault.

Return the diagnosis using the required JSON format.
"""

    filename = ROOT / f"ai_prompts/case_{int(case['case_id']):02d}.md"

    with open(filename, "w", encoding="utf-8") as file:
        file.write(case_prompt)

print("\nPrompt generation complete.")
print(f"{len(cases)} AI prompt files have been created.")
