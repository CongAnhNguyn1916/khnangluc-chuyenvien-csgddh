import http.cookiejar
import json
import os
import random
import sys
import tempfile
import threading
import unittest
import urllib.request
from http.server import HTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app.server as server_mod
from app.auth_store import DualPortalStore
from src.classifier import train_and_evaluate_classifier
from src.neural_mlp import MLPRegressor, evaluate_mlp_cv


class TestDropoutAndEndToEnd(unittest.TestCase):
    def test_inverted_dropout_masks_and_deterministic_predict(self):
        with self.assertRaises(ValueError):
            MLPRegressor(dropout_rate=-0.1)
        with self.assertRaises(ValueError):
            MLPRegressor(dropout_rate=1.0)

        X = [[float(i), float((i * 3) % 5), float(i % 4)] for i in range(1, 31)]
        y = [1.2 * r[0] + 0.7 * r[1] - 0.5 * r[2] for r in X]
        model = MLPRegressor(hidden_sizes=(20, 10), lr=0.01, epochs=15, dropout_rate=0.5, seed=7)
        model.fit(X, y)

        x_norm = [(X[0][j] - model.means[j]) / model.stds[j] for j in range(3)]
        acts, _, masks = model._forward(x_norm, training=True, rng=random.Random(123))
        flat_masks = [v for layer in masks for v in layer]
        self.assertIn(0.0, flat_masks)
        self.assertIn(2.0, flat_masks)

        for l_idx, layer_mask in enumerate(masks):
            for j, m_val in enumerate(layer_mask):
                if m_val == 0.0:
                    self.assertEqual(acts[l_idx + 1][j], 0.0)

        pred_a = model.predict(X[:5])
        pred_b = model.predict(X[:5])
        self.assertEqual(pred_a, pred_b)

    def test_mlp_dropout_cv_with_noisy_features(self):
        rng = random.Random(99)
        X = []
        y = []
        for _ in range(80):
            s1, s2, s3 = rng.uniform(1.0, 5.0), rng.uniform(1.0, 5.0), rng.uniform(1.0, 5.0)
            noise = [rng.uniform(-2.0, 2.0) for _ in range(5)]
            X.append([s1, s2, s3] + noise)
            y.append(0.8 * s1 + 1.1 * s2 - 0.6 * s3 + rng.gauss(0.0, 0.25))

        res = evaluate_mlp_cv(
            X,
            y,
            n_splits=5,
            hidden_sizes=(16, 8),
            lr=0.01,
            epochs=45,
            l2=1e-3,
            dropout_rate=0.15,
            seed=42,
        )
        self.assertEqual(res["dropout_rate"], 0.15)
        self.assertGreater(res["mlp_r2"], 0.50)
        self.assertGreaterEqual(res["mlp_rmse"], 0.0)

    def test_classifier_cv_scales_inside_each_fold(self):
        rng = random.Random(21)
        X = []
        y = []
        for i in range(40):
            if i < 20:
                X.append([rng.uniform(1.0, 2.5), rng.uniform(1.0, 2.5), 100.0 if i == 0 else rng.uniform(0.0, 1.0)])
                y.append("Low")
            else:
                X.append([rng.uniform(3.5, 5.0), rng.uniform(3.5, 5.0), rng.uniform(0.0, 1.0)])
                y.append("High")
        res = train_and_evaluate_classifier(X, y, ["f1", "f2", "f3"], folds=5, seed=21)
        self.assertEqual(len(res["cv_5fold_accuracies"]), 5)
        self.assertIn("leakage_audit", res)
        self.assertEqual(len(res["weights"]), 2)
        self.assertEqual(len(res["biases"]), 2)

    def test_end_to_end_dual_portal_workflow(self):
        orig_store = server_mod.STORE
        with tempfile.TemporaryDirectory() as tmp_dir:
            server_mod.STORE = DualPortalStore(tmp_dir)
            srv = HTTPServer(("127.0.0.1", 0), server_mod.CompetencyAppHandler)
            port = srv.server_address[1]
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            base = f"http://127.0.0.1:{port}"
            try:
                admin_cj = http.cookiejar.CookieJar()
                admin_op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(admin_cj))
                req = urllib.request.Request(
                    base + "/api/admin/login",
                    data=json.dumps({"username": "daotao_admin", "password": "Admin@123"}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                )
                with admin_op.open(req) as r:
                    self.assertEqual(r.status, 200)

                req = urllib.request.Request(
                    base + "/api/admin/accounts",
                    data=json.dumps({
                        "portal": "learner",
                        "username": "e2e_user01",
                        "full_name": "Nguyen Van A",
                        "role_or_type": "Sinh viên",
                        "unit": "Khoa CNTT",
                        "password": "User@123",
                    }).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                )
                with admin_op.open(req) as r:
                    self.assertEqual(r.status, 201)

                learner_cj = http.cookiejar.CookieJar()
                learner_op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(learner_cj))
                req = urllib.request.Request(
                    base + "/api/learner/login",
                    data=json.dumps({"username": "e2e_user01", "password": "User@123"}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                )
                with learner_op.open(req) as r:
                    self.assertEqual(r.status, 200)

                for payload in (
                    {
                        "avg_score": 3.4,
                        "rank_label": "TC1",
                        "scores": [3.5, 3.6, 3.2, 3.4, 3.3, 3.4],
                        "term_label": "HK1 2026-2027",
                        "period_type": "semester",
                    },
                    {
                        "avg_score": 3.9,
                        "rank_label": "TC2",
                        "scores": [4.0, 4.1, 3.8, 3.9, 3.7, 3.9],
                        "term_label": "2026-12",
                        "period_type": "month",
                    },
                ):
                    req = urllib.request.Request(
                        base + "/api/learner/assessments",
                        data=json.dumps(payload).encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                    )
                    with learner_op.open(req) as r:
                        self.assertEqual(r.status, 201)

                with learner_op.open(base + "/api/learner/assessments?period_type=month") as r:
                    self.assertEqual(r.status, 200)
                    body = json.loads(r.read().decode("utf-8"))
                    self.assertEqual(len(body["items"]), 1)
                    self.assertEqual(body["items"][0]["period_type"], "month")
                    self.assertTrue(body["vault_integrity"]["vault_ok"])

                for pred_payload in (
                    {"role": "he_admin", "scores": [3.8, 3.6, 3.1, 3.9, 4.2]},
                    {"role": "teacher_or_student", "scores": [3.5, 3.7, 3.1, 3.6, 3.4, 3.0]},
                ):
                    req = urllib.request.Request(
                        base + "/api/predict",
                        data=json.dumps(pred_payload).encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                    )
                    with urllib.request.urlopen(req) as r:
                        self.assertEqual(r.status, 200)
                        pred_body = json.loads(r.read().decode("utf-8"))
                        self.assertIn("prediction", pred_body)
                        self.assertIn("advice", pred_body)

                req = urllib.request.Request(
                    base + "/api/admin/appeals",
                    data=json.dumps({"staff_id": "e2e_user01", "note": "Bo sung minh chung"}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                )
                with admin_op.open(req) as r:
                    self.assertEqual(r.status, 201)

                with admin_op.open(base + "/api/admin/analytics") as r:
                    self.assertEqual(r.status, 200)
                    ana = json.loads(r.read().decode("utf-8"))
                    self.assertEqual(ana["min_group_size"], 5)

                req = urllib.request.Request(
                    base + "/api/admin/backup",
                    data=json.dumps({}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                )
                with admin_op.open(req) as r:
                    self.assertEqual(r.status, 201)
                    bkp = json.loads(r.read().decode("utf-8"))["backup"]
                    self.assertIn("learner", bkp["backups"])
                    self.assertEqual(len(bkp["backups"]["learner"]["sha256"]), 64)
            finally:
                srv.shutdown()
                srv.server_close()
                server_mod.STORE = orig_store


if __name__ == "__main__":
    unittest.main()
