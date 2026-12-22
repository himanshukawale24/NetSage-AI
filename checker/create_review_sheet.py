"""Preserve completed reviews and refuse to attach them to changed inputs."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1] / "ai_results"
FIELDS = ["human_decision", "human_correction", "review_reason", "final_diagnosis"]


def refresh(folder=ROOT):
    target = folder / "human_review.csv"
    review = pd.read_csv(folder / "evaluation.csv", keep_default_na=False, dtype=str)
    review = review.set_index("case_id", verify_integrity=True)
    review[FIELDS] = ""
    if target.exists():
        old = pd.read_csv(target, keep_default_na=False, dtype=str)
        old = old.set_index("case_id", verify_integrity=True)
        for key, row in old.iterrows():
            if not row[FIELDS].any():
                continue
            if key not in review.index or any(
                row[c] != review.at[key, c] for c in review if c not in FIELDS
            ):
                raise ValueError(
                    f"Case {key} changed. Archive its review before refreshing."
                )
            review.loc[key, FIELDS] = row[FIELDS]
    temp = target.with_suffix(".tmp")
    review.to_csv(temp)
    temp.replace(target)


if __name__ == "__main__":
    refresh()
