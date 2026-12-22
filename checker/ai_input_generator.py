from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

# Load the troubleshooting cases
cases = pd.read_csv(ROOT / "data/cases.csv")

print("========================================")
print("       NetSage AI Input Generator")
print("========================================")

print(f"Total cases loaded: {len(cases)}")

# Generate AI input for every case
for index, case in cases.iterrows():
    diagnosis_input = f"""
CASE ID: {case["case_id"]}

Symptom:
{case["symptom"]}

Topology:
{case["topology_note"]}

Show Outputs:
{case["show_outputs"]}

Diagnose this networking problem.
Do not assume the expected fault.
Use only the evidence provided.
"""

    print("\n----------------------------------------")
    print(diagnosis_input)
    print("----------------------------------------")
