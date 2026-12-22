import json
import unittest
from pathlib import Path

from fastapi.testclient import TestClient
from backend.app import app
from backend.export_data import export


class WebTests(unittest.TestCase):
    def test_export(self):
        data = export()
        self.assertEqual(len(data), 30)
        self.assertEqual(len({c["case_id"] for c in data}), 30)
        self.assertEqual(sum(c["human_decision"] == "Accepted" for c in data), 18)
        self.assertEqual(sum(c["rule_result"] == "FAULT DETECTED" for c in data), 15)
        self.assertTrue(all(c["final_diagnosis"] for c in data))

    def test_rules(self):
        client = TestClient(app)
        self.assertEqual(client.get("/api/health").json()["status"], "ok")
        for evidence, expected in [("show arp: duplicate gateway", "FAULT DETECTED"),
                                   ("show arp", "REVIEW REQUIRED"),
                                   ("no duplicate gateway", "REVIEW REQUIRED")]:
            r = client.post("/api/rules", json={"concept": "Gateway", "evidence": evidence})
            self.assertEqual(r.status_code, 200)
            self.assertEqual(r.json()["rule_result"], expected)
        self.assertEqual(client.post("/api/rules", json={"concept": "invalid", "evidence":"test"}).status_code, 422)

    def test_ai_unconfigured(self):
        from unittest.mock import patch
        with patch.dict("os.environ", {"GEMINI_API_KEY": "", "GEMINI_MODEL": ""}):
            self.assertEqual(TestClient(app).post("/api/assist", json={"problem":"no wifi"}).status_code, 503)
