import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import pandas as pd
from streamlit.testing.v1 import AppTest

from checker.create_review_sheet import refresh
from checker.rule_checker import check_duplicate_ips, check_missing_routes
from checker.run_rule_checker import diagnose_case

ROOT = Path(__file__).resolve().parents[1]


class ProjectTests(TestCase):
    def test_gateway(self):
        case = dict(
            case_id=8, concept="Gateway", show_outputs="show arp: duplicate gateway"
        )
        self.assertEqual(diagnose_case(case)["rule_result"], "FAULT DETECTED")
        for evidence in ("show arp", "no duplicate gateway", ""):
            case.update(show_outputs=evidence, expected_fault="duplicate gateway")
            self.assertEqual(diagnose_case(case)["rule_result"], "REVIEW REQUIRED")

    def test_helpers(self):
        self.assertEqual(check_duplicate_ips(["a", "b", "a", "a"]), ["a"])
        self.assertEqual(check_missing_routes(["a", "b"], ["a"]), ["b"])

    def test_review_updates(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            f = folder / "evaluation.csv"
            out = folder / "human_review.csv"
            f.write_text("case_id,ai_root_cause\n1,VLAN\n")
            refresh(folder)
            data = pd.read_csv(out, keep_default_na=False)
            data.loc[0, "human_decision"] = "Accepted"
            data.to_csv(out, index=False)
            f.write_text("case_id,ai_root_cause\n2,DNS\n1,VLAN\n")
            refresh(folder)
            self.assertEqual(
                pd.read_csv(out, keep_default_na=False).human_decision.tolist(),
                ["", "Accepted"],
            )
            original = out.read_bytes()
            for rows in ("1,DNS", "2,DNS", "1,VLAN\n1,VLAN"):
                f.write_text("case_id,ai_root_cause\n" + rows + "\n")
                with self.assertRaises(ValueError):
                    refresh(folder)
                self.assertEqual(out.read_bytes(), original)

    def test_offline_replay(self):
        import shutil

        with TemporaryDirectory() as tmp:
            clone = Path(tmp) / "project"
            shutil.copytree(
                ROOT,
                clone,
                ignore=shutil.ignore_patterns(
                    ".git", ".venv", "__pycache__", "rule_results"
                ),
            )
            review = clone / "ai_results/human_review.csv"
            before = pd.read_csv(review)
            subprocess.run(
                [sys.executable, clone / "run.py"],
                check=True,
                cwd=tmp,
                stdout=subprocess.DEVNULL,
            )
            pd.testing.assert_frame_equal(before, pd.read_csv(review))
            report = pd.read_csv(clone / "ai_results/final_comparison_report.csv")
            self.assertEqual(report.case_id.tolist(), list(range(1, 31)))
            self.assertEqual(
                report.rule_result.value_counts().to_dict(),
                {"FAULT DETECTED": 15, "REVIEW REQUIRED": 15},
            )
            self.assertEqual(
                report.human_decision.value_counts().to_dict(),
                {"Accepted": 18, "Edited": 12},
            )
            self.assertEqual(report.loc[7, "rule_result"], "FAULT DETECTED")

    def test_dashboard(self):
        app = AppTest.from_file(
            str(ROOT / "dashboard/app.py"), default_timeout=20
        ).run()
        self.assertFalse(app.exception)
        self.assertEqual([m.value for m in app.metric[:4]], ["30", "18", "12", "60.0%"])
        for i in range(1, 31):
            app.selectbox[0].select(i).run()
            self.assertFalse(app.exception)
            self.assertEqual(app.selectbox[0].value, i)
            self.assertFalse(app.warning)

    def test_duplicate_ids_block_replay(self):
        import shutil

        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            shutil.copy(ROOT / "run.py", folder)
            (folder / "data").mkdir()
            (folder / "data/cases.csv").write_text("case_id\n1\n1\n")
            p = subprocess.run(
                [sys.executable, folder / "run.py"], capture_output=True, text=True
            )
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("unique positive integer IDs", p.stderr)

    def test_invalid_ai_result(self):
        import shutil

        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ("data", "checker", "ai_results"):
                (folder / name).mkdir()
            shutil.copy(ROOT / "data/cases.csv", folder / "data")
            script = folder / "checker/evaluate_results.py"
            shutil.copy(ROOT / "checker/evaluate_results.py", script)
            (folder / "ai_results/case_01_response.json").write_text("{}")
            p = subprocess.run([sys.executable, script], capture_output=True, text=True)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("Incomplete AI response", p.stderr)
