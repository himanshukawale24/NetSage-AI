"""Build shareable workbook snapshots from the validated reviews."""

from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
reviews = pd.read_csv(ROOT / "ai_results/human_review.csv", keep_default_na=False)
for path, columns in [
    ("ai_results/ai_diagnosis.xlsx", list(reviews.columns)),
    (
        "responsible_ai/review_log.xlsx",
        [
            "case_id",
            "ai_root_cause",
            "expected_fault",
            "human_decision",
            "human_correction",
            "review_reason",
            "final_diagnosis",
        ],
    ),
]:
    target = ROOT / path
    target.parent.mkdir(exist_ok=True)
    with pd.ExcelWriter(target, engine="openpyxl") as writer:
        reviews[columns].to_excel(writer, index=False, sheet_name="Cases")
        sheet = writer.sheets["Cases"]
        sheet.freeze_panes = "B2"
        sheet.auto_filter.ref = sheet.dimensions
        for i, name in enumerate(columns, 1):
            width = min(
                52, max(len(name) + 4, reviews[name].astype(str).str.len().max() + 2)
            )
            sheet.column_dimensions[get_column_letter(i)].width = width
        for row in sheet:
            header = row[0].row == 1
            sheet.row_dimensions[row[0].row].height = 26 if header else 90
            for cell in row:
                if cell.data_type == "f":
                    cell.data_type = "s"
                cell.font = Font(
                    name="Calibri",
                    size=11,
                    bold=header,
                    color="FFFFFF" if header else "18334D",
                )
                cell.fill = PatternFill(
                    "solid",
                    fgColor="154A67"
                    if header
                    else ("E6F5F3" if cell.row % 2 else "FFFFFF"),
                )
                cell.alignment = Alignment(wrap_text=True, vertical="center")
