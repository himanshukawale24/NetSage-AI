import json
import os
import time
from pathlib import Path

import pandas as pd
from google import genai
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]


# Expected AI response structure


class Diagnosis(BaseModel):
    root_cause: str
    confidence: str
    evidence: str
    osi_layer: str
    next_command: str
    fix_steps: str


# Gemini client


if not os.getenv("GEMINI_API_KEY") or not os.getenv("GEMINI_MODEL"):
    raise SystemExit(
        "Set GEMINI_API_KEY and GEMINI_MODEL for optional online inference."
    )
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


# Create results folder


os.makedirs(ROOT / "ai_results", exist_ok=True)


print("========================================")
print("       NetSage AI Batch Processing")
print("========================================")


# Process all 30 cases


for case_id in pd.read_csv(ROOT / "data/cases.csv").case_id:
    prompt_file = ROOT / f"ai_prompts/case_{case_id:02d}.md"
    result_file = ROOT / f"ai_results/case_{case_id:02d}_response.json"

    print(f"\nProcessing Case {case_id}...")

    # Skip cases that already have results
    if os.path.exists(result_file):
        print("Already completed - skipping.")
        continue

    # Check that prompt exists
    if not os.path.exists(prompt_file):
        print(f"Prompt file missing: {prompt_file}")
        raise SystemExit(1)

    # Read prompt
    with open(prompt_file, "r", encoding="utf-8") as file:
        prompt = file.read()

    try:
        # Send request to Gemini
        response = client.models.generate_content(
            model=os.environ["GEMINI_MODEL"],
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_schema": Diagnosis,
            },
        )

        # Validate Gemini response
        diagnosis = Diagnosis.model_validate_json(response.text)

        # Save result
        with open(result_file, "w", encoding="utf-8") as file:
            json.dump(diagnosis.model_dump(), file, indent=4)

        print("SUCCESS")
        print(f"Saved: {result_file}")

    except Exception as error:
        print("ERROR")
        print(type(error).__name__)

        # Stop if Gemini quota is exhausted
        if "429" in str(error) or "RESOURCE_EXHAUSTED" in str(error):
            print("\nGemini free-tier quota reached.")
            print("Stopping batch safely.")
            print("Run this script again when quota is available.")
            raise SystemExit(1)
        raise SystemExit(1) from None

    # Small delay between requests
    time.sleep(2)


print("\n========================================")
print("       Batch processing complete")
print("========================================")
