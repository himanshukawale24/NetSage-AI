"""Refresh local reports using saved responses, without any API requests."""

import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent


def main():
    cases = pd.read_csv(ROOT / "data/cases.csv")
    ids = cases.case_id
    if (
        cases.empty
        or cases.isna().any().any()
        or not ids.is_unique
        or ids.dtype.kind not in "iu"
        or ids.min() < 1
    ):
        raise ValueError("Expected complete cases with unique positive integer IDs")
    for step in (
        "prompt_generator",
        "evaluate_results",
        "create_review_sheet",
        "run_rule_checker",
        "compare_ai_rule",
        "analyze_comparison",
        "analyze_corrections",
        "create_audit_log",
        "calculate_metrics",
        "export_workbooks",
    ):
        subprocess.run([sys.executable, ROOT / "checker" / (step + ".py")], check=True)


if __name__ == "__main__":
    main()
