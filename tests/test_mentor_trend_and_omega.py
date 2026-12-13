import http.cookiejar
import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import HTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.server import CompetencyAppHandler
from src.advisor import advise_semester_trend
from src.eda_and_power import compute_mcdonalds_omega
from src.psychometrics import compute_cronbach_alpha


class TestMentorTrendAndOmega(unittest.TestCase):
    def test_omega_differs_from_alpha_under_unequal_loadings(self):
        latent = [float(i) for i in range(1, 31)]
        c1 = [0.9 * z + (0.1 if int(z) % 2 == 0 else -0.1) for z in latent]
        c2 = [0.6 * z + (0.8 if int(z) % 3 == 0 else -0.8) for z in latent]
        c3 = [0.15 * z + (2.5 if int(z) % 2 == 0 else -2.5) for z in latent]
        item_matrix = [[c1[i], c2[i], c3[i]] for i in range(len(latent))]
        alpha_val = round(compute_cronbach_alpha(item_matrix), 4)
        omega_val = compute_mcdonalds_omega([c1, c2, c3])
        self.assertNotEqual(alpha_val, omega_val)
        self.assertGreater(omega_val, alpha_val)

    def test_mentor_trend_up_down_and_personas(self):
        hist_up = [
            {"term_label": "HK1 2025-2026", "avg_score": 2.6, "scores": [2.7, 2.7, 1.8, 2.7, 2.7, 3.0]},
            {"term_label": "HK2 2025-2026", "avg_score": 3.5, "scores": [3.8, 3.8, 2.7, 3.8, 3.8, 3.1]},
        ]
        adv_sv = advise_semester_trend(hist_up, "Học sinh / Sinh viên")
        self.assertEqual(adv_sv["trend"], "up")
        self.assertEqual(adv_sv["mentor_title"], "Thầy/Cô hướng dẫn")
        self.assertIn("em", adv_sv["mentor_message"].lower())

        hist_down = [
            {"term_label": "HK1 2025-2026", "avg_score": 3.6, "scores": [3.8, 3.8, 3.8, 3.8, 3.4, 3.0]},
            {"term_label": "HK2 2025-2026", "avg_score": 3.1, "scores": [3.8, 3.8, 2.7, 3.8, 2.7, 1.8]},
        ]
        adv_gv = advise_semester_trend(hist_down, "Giáo viên")
        self.assertEqual(adv_gv["trend"], "down")
        self.assertEqual(adv_gv["mentor_title"], "Cố vấn chuyên môn")
        self.assertIn("Thầy/Cô", adv_gv["mentor_message"])

    def test_learner_assessments_term_label_and_trend_api(self):
        srv = HTTPServer(("127.0.0.1", 0), CompetencyAppHandler)
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{port}"
        try:
            cj = http.cookiejar.CookieJar()
            opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
            req = urllib.request.Request(
                base + "/api/learner/login",
                data=json.dumps({"username": "hocsinh01", "password": "Hs@12345"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            with opener.open(req) as r:
                self.assertEqual(r.status, 200)

            with opener.open(base + "/api/learner/assessments") as r:
                d = json.loads(r.read().decode("utf-8"))
                self.assertEqual(r.status, 200)
                self.assertIn("trend_advice", d)
                self.assertGreaterEqual(len(d["items"]), 3)

            req_post = urllib.request.Request(
                base + "/api/learner/assessments",
                data=json.dumps(
                    {
                        "term_label": "HK2 2026-2027",
                        "avg_score": 4.25,
                        "rank_label": "NC1 (Nâng cao)",
                        "scores": [4.7, 3.8, 4.7, 3.8, 4.7, 3.8],
                    }
                ).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            with opener.open(req_post) as r:
                saved = json.loads(r.read().decode("utf-8"))
                self.assertEqual(r.status, 201)
                self.assertEqual(saved["item"]["term_label"], "HK2 2026-2027")
                self.assertEqual(saved["trend_advice"]["trend"], "up")
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
