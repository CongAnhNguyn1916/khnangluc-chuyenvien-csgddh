import csv
import http.client
import json
import random
import tempfile
import threading
import unittest
from http.server import HTTPServer
from pathlib import Path

from app import server as app_server
from app.api_schemas import (
    LearningPlanUpdatePayload,
    PredictPayload,
    validate_payload,
)
from app.auth_store import DualPortalStore
from app.migrations import apply_learner_migrations
from scripts.real_study_ingest import (
    analyze_ahp_csv,
    analyze_delphi_csv,
    analyze_survey_csv,
    check_templates,
)


class TestM3ProductionAndIngest(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.store = DualPortalStore(self.tmpdir.name)
        self.old_store = app_server.STORE
        app_server.STORE = self.store
        self.httpd = HTTPServer(("127.0.0.1", 0), app_server.CompetencyAppHandler)
        self.port = self.httpd.server_address[1]
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        app_server.STORE = self.old_store
        self.tmpdir.cleanup()

    def _req(self, method, path, body=None, cookie=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        headers = {}
        payload = None
        if body is not None:
            payload = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if cookie:
            headers["Cookie"] = cookie
        conn.request(method, path, body=payload, headers=headers)
        resp = conn.getresponse()
        raw = resp.read().decode("utf-8")
        set_cookie = resp.getheader("Set-Cookie")
        conn.close()
        return resp.status, json.loads(raw), set_cookie

    def test_migrations_idempotent_and_healthz(self):
        vers = self.store.get_schema_versions()
        self.assertIn("v1_base_tables", vers["admin"])
        self.assertIn("v4_analytics_dimensions", vers["admin"])
        self.assertIn("v3_learning_plan_and_sjt", vers["learner"])
        self.assertIn("v4_analytics_dimensions", vers["learner"])

        with self.store._connect(self.store.learner_db_path) as conn:
            second = apply_learner_migrations(conn)
        self.assertEqual(second, [])

        st, body, _ = self._req("GET", "/healthz")
        self.assertEqual(st, 200)
        self.assertEqual(body["status"], "ok")
        self.assertEqual(body["schema_versions"]["learner"], vers["learner"])

    def test_api_schemas_validation(self):
        p = validate_payload(PredictPayload, {"role": "he_admin", "scores": [3.0, 3.5, 4.0, 3.2, 4.1]})
        self.assertEqual(len(p.scores), 5)
        with self.assertRaises(ValueError):
            validate_payload(PredictPayload, {"role": "he_admin", "scores": [3.0, 3.5]})
        with self.assertRaises(ValueError):
            validate_payload(
                LearningPlanUpdatePayload,
                {"item_id": 0, "status": "completed", "evidence_url": "", "evidence_note": ""},
            )

    def test_analytics_tenure_and_oecd_tier_suppression(self):
        for i in range(6):
            acc = self.store.create_account(
                "learner",
                f"staff_t_{i}",
                f"Staff {i}",
                "Chuyên viên hành chính",
                "Phòng Đào tạo",
                "Pass@123",
                tenure_group="3-5 năm",
                oecd_tier="Chuyên viên",
            )
            self.store.save_learner_assessment(acc["id"], 3.5 + (i % 2) * 0.2, "TC2", [3.5] * 6)
        small_acc = self.store.create_account(
            "learner",
            "staff_small",
            "Small Group",
            "Chuyên viên hành chính",
            "Phòng Nhỏ",
            "Pass@123",
            tenure_group=">10 năm",
            oecd_tier="Lãnh đạo phòng",
        )
        self.store.save_learner_assessment(small_acc["id"], 4.2, "NC1", [4.2] * 6)

        st, _, ck_raw = self._req("POST", "/api/admin/login", {"username": "daotao_admin", "password": "Admin@123"})
        self.assertEqual(st, 200)
        ck = ck_raw.split(";", 1)[0]
        st, analytics, _ = self._req("GET", "/api/admin/analytics", cookie=ck)
        self.assertEqual(st, 200)
        self.assertIn("by_tenure", analytics)
        self.assertIn("by_oecd_tier", analytics)
        self.assertTrue(len(analytics["by_tenure"]["primary_suppressed"]) >= 1)
        self.assertTrue(len(analytics["by_oecd_tier"]["primary_suppressed"]) >= 1)
        for g in analytics["by_tenure"]["groups"]:
            if g["suppressed"]:
                self.assertIsNone(g["count"])
                self.assertIsNone(g["avg_score"])

    def test_templates_and_real_study_ingest(self):
        tpl = check_templates()
        self.assertTrue(tpl["all_ok"])

        dpath = Path(self.tmpdir.name) / "delphi.csv"
        with open(dpath, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["expert_id", "round_no", "indicator_code", "relevance_score", "clarity_score", "comment"])
            for exp in ("E1", "E2", "E3", "E4", "E5"):
                for item in ("GRP1_1", "GRP2_1", "GRP3_6"):
                    w.writerow([exp, 1, item, 4, 4, ""])
        d_res = analyze_delphi_csv(dpath)
        self.assertEqual(d_res["n_experts"], 5)
        self.assertIn("s_cvi_ave", d_res["cvi"])

        apath = Path(self.tmpdir.name) / "ahp.csv"
        with open(apath, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["expert_id", "row_criterion", "GRP1", "GRP2", "GRP3", "GRP4", "GRP5"])
            for exp in ("E1", "E2"):
                w.writerow([exp, "GRP1", 1, 1, 1, 2, 2])
                w.writerow([exp, "GRP2", 1, 1, 1, 2, 2])
                w.writerow([exp, "GRP3", 1, 1, 1, 2, 2])
                w.writerow([exp, "GRP4", 0.5, 0.5, 0.5, 1, 1])
                w.writerow([exp, "GRP5", 0.5, 0.5, 0.5, 1, 1])
        a_res = analyze_ahp_csv(apath)
        self.assertEqual(a_res["n_experts"], 2)
        self.assertTrue(a_res["aggregated"]["is_consistent"])

        spath = Path(self.tmpdir.name) / "survey.csv"
        rng = random.Random(42)
        with open(spath, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow([
                "respondent_id", "university_code", "unit", "tenure_group", "oecd_tier", "gender",
                "GRP1_1", "GRP1_2", "GRP2_1", "GRP2_2", "GRP3_1", "GRP3_2",
                "SJT_Score_Independent", "Annual_Perf_Rating",
            ])
            for i in range(40):
                items = [rng.randint(2, 5) for _ in range(6)]
                sjt_indep = round(min(5.0, max(1.0, 2.0 + 0.35 * (sum(items) / 6.0) + rng.gauss(0.0, 0.7))), 2)
                w.writerow([
                    f"R{i:03d}", "UNI_A", "Phòng Đào tạo", "3-5 năm", "Chuyên viên",
                    "Nam" if i % 2 == 0 else "Nữ",
                    *items, sjt_indep, rng.randint(2, 5),
                ])
        s_res = analyze_survey_csv(spath)
        self.assertEqual(s_res["n_rows"], 40)
        self.assertFalse(s_res["leakage_audit_sjt_independent"]["leakage_detected"])
        self.assertIn("ridge", s_res["models"])
        self.assertIn("mlp_dropout_015", s_res["models"])


if __name__ == "__main__":
    unittest.main()
