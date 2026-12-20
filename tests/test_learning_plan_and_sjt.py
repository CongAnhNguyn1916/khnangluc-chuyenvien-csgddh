import http.client
import json
import sqlite3
import tempfile
import threading
import unittest
from http.server import HTTPServer

from app import server as app_server
from app.auth_store import DualPortalStore
from src.learning_plan import build_learning_plan_items, summarize_learning_plan
from src.sjt import get_sjt_bank, grade_sjt_submission


class TestLearningPlanAndSJT(unittest.TestCase):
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

    def _extract_cookie(self, header):
        return header.split(";", 1)[0] if header else None

    def test_sjt_bank_and_grading(self):
        public_bank = get_sjt_bank(include_answers=False)
        self.assertEqual(len(public_bank), 12)
        for q in public_bank:
            self.assertNotIn("best_option", q)
            self.assertNotIn("option_scores", q)

        full_bank = get_sjt_bank(include_answers=True)
        best_answers = {q["id"]: q["best_option"] for q in full_bank}
        graded = grade_sjt_submission(best_answers)
        self.assertEqual(graded["total_items"], 12)
        self.assertEqual(graded["best_matches"], 12)
        self.assertEqual(graded["accuracy_pct"], 100.0)
        self.assertEqual(graded["overall_score"], 5.0)
        self.assertEqual(set(graded["group_scores"].keys()), {"GRP1", "GRP2", "GRP3", "GRP4", "GRP5"})

        with self.assertRaises(ValueError):
            grade_sjt_submission({"SJT01": "B"})

    def test_learning_plan_builder_and_hmac_tamper(self):
        plan_defs = build_learning_plan_items(
            {"D1": 2.7, "D2": 3.8, "D3": 1.8, "D4": 3.8, "D5": 2.7, "D6": 1.8},
            role_type="Học sinh / Sinh viên",
            target_score=3.8,
        )
        self.assertGreaterEqual(len(plan_defs), 3)
        self.assertLessEqual(len(plan_defs), 6)
        self.assertEqual(plan_defs[0]["domain_code"], "D3")
        self.assertIn(plan_defs[0]["milestone_days"], (30, 60, 90))

        user = self.store.authenticate("learner", "hocsinh01", "Hs@12345")["user"]
        items = self.store.create_learning_plan(user["id"], plan_defs)
        self.assertTrue(all(it["integrity_verified"] for it in items))
        summary = summarize_learning_plan(items)
        self.assertEqual(summary["total"], len(items))
        self.assertEqual(summary["completed"], 0)

        with sqlite3.connect(self.store.learner_db_path) as conn:
            conn.execute("UPDATE learning_plan_items SET status = 'completed' WHERE id = ?", (items[0]["id"],))
        after = self.store.list_learning_plan(user["id"])
        target = next(it for it in after if it["id"] == items[0]["id"])
        self.assertFalse(target["integrity_verified"])

    def test_idor_protection_url_validation_and_admin_review_api(self):
        st, _, _ = self._req("GET", "/api/learner/learning-plan")
        self.assertEqual(st, 401)
        st, _, _ = self._req("GET", "/api/admin/learning-plans")
        self.assertEqual(st, 401)

        st, _, ck_hs_raw = self._req("POST", "/api/learner/login", {"username": "hocsinh01", "password": "Hs@12345"})
        self.assertEqual(st, 200)
        ck_hs = self._extract_cookie(ck_hs_raw)

        st, _, ck_gv_raw = self._req("POST", "/api/learner/login", {"username": "giaovien01", "password": "Gv@12345"})
        self.assertEqual(st, 200)
        ck_gv = self._extract_cookie(ck_gv_raw)

        full_bank = get_sjt_bank(include_answers=True)
        answers = {q["id"]: q["best_option"] for q in full_bank}
        st, sjt_resp, _ = self._req("POST", "/api/learner/sjt/submit", {"answers": answers}, cookie=ck_hs)
        self.assertEqual(st, 201)
        self.assertEqual(sjt_resp["result"]["accuracy_pct"], 100.0)
        self.assertTrue(sjt_resp["attempt"]["integrity_verified"])

        st, gen_resp, _ = self._req(
            "POST",
            "/api/learner/learning-plan/generate",
            {"target_score": 4.0, "scores": [2.7, 3.8, 1.8, 3.8, 2.7, 1.8]},
            cookie=ck_hs,
        )
        self.assertEqual(st, 201)
        item_id = gen_resp["items"][0]["id"]

        st, _, _ = self._req(
            "POST",
            "/api/learner/learning-plan/update",
            {"item_id": item_id, "status": "completed", "evidence_url": "javascript:alert(1)", "evidence_note": "bad"},
            cookie=ck_hs,
        )
        self.assertEqual(st, 400)

        st, _, _ = self._req(
            "POST",
            "/api/learner/learning-plan/update",
            {"item_id": item_id, "status": "completed", "evidence_url": "https://example.edu.vn/e", "evidence_note": "hack"},
            cookie=ck_gv,
        )
        self.assertEqual(st, 403)

        st, upd_resp, _ = self._req(
            "POST",
            "/api/learner/learning-plan/update",
            {"item_id": item_id, "status": "completed", "evidence_url": "https://example.edu.vn/evidence", "evidence_note": "done"},
            cookie=ck_hs,
        )
        self.assertEqual(st, 200)
        self.assertEqual(upd_resp["item"]["status"], "completed")
        self.assertTrue(upd_resp["item"]["integrity_verified"])
        self.assertEqual(upd_resp["summary"]["completed"], 1)

        st, _, ck_adm_raw = self._req("POST", "/api/admin/login", {"username": "daotao_admin", "password": "Admin@123"})
        self.assertEqual(st, 200)
        ck_adm = self._extract_cookie(ck_adm_raw)

        st, list_adm, _ = self._req("GET", "/api/admin/learning-plans", cookie=ck_adm)
        self.assertEqual(st, 200)
        self.assertGreaterEqual(len(list_adm["items"]), 3)

        st, rev_resp, _ = self._req(
            "POST",
            "/api/admin/learning-plans/review",
            {"item_id": item_id, "review_status": "approved", "reviewer_note": "Đạt yêu cầu minh chứng."},
            cookie=ck_adm,
        )
        self.assertEqual(st, 200)
        self.assertEqual(rev_resp["item"]["review_status"], "approved")
        self.assertEqual(rev_resp["item"]["reviewed_by"], "daotao_admin")
        self.assertTrue(rev_resp["item"]["integrity_verified"])


if __name__ == "__main__":
    unittest.main()
