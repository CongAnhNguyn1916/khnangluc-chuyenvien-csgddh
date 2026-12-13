import http.cookiejar
import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import HTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.server import CompetencyAppHandler
from src.eda_and_power import (
    compute_angoff_cut_scores,
    compute_mcdonalds_omega,
    simulate_power_analysis,
)
from src.neural_mlp import MLPRegressor, evaluate_mlp_cv
from src.semantic_crosswalk import run_retrieval_benchmark


class TestDLEdaAndLiveAnalytics(unittest.TestCase):
    def test_neural_mlp_fits_and_evaluates_cv(self):
        X = [[float(i), float((i * 2) % 7), float(i % 3)] for i in range(1, 61)]
        y = [1.5 * r[0] - 0.8 * r[1] + 0.5 * r[2] for r in X]
        model = MLPRegressor(hidden_sizes=(12, 6), lr=0.02, epochs=60, seed=42)
        model.fit(X, y)
        preds = model.predict(X[:5])
        self.assertEqual(len(preds), 5)

        cv_res = evaluate_mlp_cv(X, y, n_splits=5, hidden_sizes=(12, 6), lr=0.02, epochs=50, seed=42)
        self.assertGreater(cv_res["mlp_r2"], 0.80)
        self.assertGreaterEqual(cv_res["mlp_rmse"], 0.0)

    def test_semantic_retrieval_benchmark(self):
        res = run_retrieval_benchmark(k=5)
        self.assertEqual(res["n_queries"], 12)
        self.assertGreaterEqual(res["bm25"]["mrr_at_k"], 0.5)
        self.assertGreaterEqual(res["char_tfidf_semantic"]["recall_at_k"], 0.75)

    def test_omega_angoff_and_power_analysis(self):
        c1 = [1.0, 2.0, 3.0, 4.0, 5.0]
        c2 = [1.1, 1.9, 3.1, 3.9, 5.0]
        c3 = [0.9, 2.1, 2.9, 4.1, 4.9]
        omega = compute_mcdonalds_omega([c1, c2, c3])
        self.assertGreater(omega, 0.90)
        self.assertLessEqual(omega, 1.0)

        angoff = compute_angoff_cut_scores({"Bac_3": [0.70, 0.80, 0.75]})
        self.assertAlmostEqual(angoff["Bac_3"]["cut_proportion"], 0.75, places=3)
        self.assertAlmostEqual(angoff["Bac_3"]["cut_scale_5"], 4.0, places=3)

        pwr = simulate_power_analysis(effect_r=0.25, candidate_ns=(100, 300), n_sim=60, seed=7)
        self.assertGreater(pwr["power_by_n"]["300"], pwr["power_by_n"]["100"])

    def test_admin_analytics_endpoint_auth_and_suppression(self):
        srv = HTTPServer(("127.0.0.1", 0), CompetencyAppHandler)
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{port}"
        try:
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(base + "/api/admin/analytics")
            self.assertEqual(ctx.exception.code, 401)

            cj = http.cookiejar.CookieJar()
            opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
            req = urllib.request.Request(
                base + "/api/admin/login",
                data=json.dumps({"username": "daotao_admin", "password": "Admin@123"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            with opener.open(req) as r:
                self.assertEqual(r.status, 200)
            with opener.open(base + "/api/admin/analytics") as r:
                self.assertEqual(r.status, 200)
                payload = json.loads(r.read().decode("utf-8"))
                self.assertIn("units", payload)
                self.assertIn("appeals", payload)
                self.assertEqual(payload["min_group_size"], 5)
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
