import csv
import os
import unittest

from src.advisor import advise_he_staff, advise_teacher_or_student
from src.classifier import detect_label_leakage, predict_competency_class, train_and_evaluate_classifier
from src.clustering import train_kmeans_profiles


class TestModelsAndAdvisor(unittest.TestCase):
    def test_kmeans_clustering(self):
        features = [[1.5, 1.5], [1.6, 1.4], [3.0, 3.1], [4.5, 4.6], [4.7, 4.8]]
        res = train_kmeans_profiles(features, ["F1", "F2"], k=2)
        self.assertEqual(res["k"], 2)
        self.assertEqual(sum(p["count"] for p in res["profiles"]), 5)
        self.assertLess(res["profiles"][0]["overall_centroid_mean"], res["profiles"][1]["overall_centroid_mean"])

    def test_softmax_classifier_and_prediction(self):
        X = [[1.0, 1.0], [1.2, 1.1], [4.5, 4.6], [4.8, 4.7], [1.1, 1.3], [4.6, 4.4]]
        y = ["Low", "Low", "High", "High", "Low", "High"]
        model = train_and_evaluate_classifier(X, y, ["F1", "F2"], folds=2, cv_epochs=40, final_epochs=60)
        pred = predict_competency_class(model, [4.7, 4.7])
        self.assertEqual(pred["predicted_class"], "High")

    def test_label_leakage_detector_flags_deterministic_target(self):
        X = [[1.0, 1.0], [2.0, 2.0], [3.0, 3.0], [4.0, 4.0], [5.0, 5.0]]
        y = ["Tier1", "Tier1", "Tier2", "Tier3", "Tier3"]
        audit = detect_label_leakage(X, y, ["F1", "F2"])
        self.assertTrue(audit["leakage_detected"])
        self.assertGreaterEqual(audit["corr_with_row_mean"], 0.90)

    def test_label_leakage_detector_passes_independent_target(self):
        X = [[1.0, 4.0], [4.0, 1.0], [2.0, 3.0], [3.0, 2.0], [5.0, 1.0], [1.0, 5.0]]
        y = ["A", "B", "A", "B", "A", "B"]
        audit = detect_label_leakage(X, y, ["F1", "F2"])
        self.assertFalse(audit["leakage_detected"])

    def test_ahp_template_global_weights_sum_to_one(self):
        proj_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        path = os.path.join(proj_root, "datasets", "03_synthetic_demo_datasets", "SYNTHETIC_DEMO_Delphi_AHP_Template.csv")
        with open(path, "r", encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))[1:]
        total_global = sum(float(r[11]) for r in rows)
        self.assertAlmostEqual(total_global, 1.0, places=3)

    def test_he_advisor_detects_ai_gap(self):
        res = advise_he_staff([4.4, 3.8, 2.2, 3.6, 4.5], [0.2136, 0.3084, 0.2441, 0.1220, 0.1119])
        self.assertEqual(res["priority_gaps"][0]["code"], "GRP3")
        self.assertFalse(res["mentor_role_eligible"])

    def test_teacher_advisor_detects_weakest_domain(self):
        res = advise_teacher_or_student([3.8, 3.9, 3.6, 3.8, 3.2, 2.1])
        self.assertEqual(res["priority_gaps"][0]["code"], "D6")


if __name__ == "__main__":
    unittest.main()
