import unittest

from src.advisor import advise_he_staff, advise_teacher_or_student
from src.classifier import predict_competency_class, train_and_evaluate_classifier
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

    def test_he_advisor_detects_ai_gap(self):
        res = advise_he_staff([4.4, 3.8, 2.2, 3.6, 4.5], [0.216, 0.246, 0.229, 0.163, 0.145])
        self.assertEqual(res["priority_gaps"][0]["code"], "GRP3")
        self.assertFalse(res["mentor_role_eligible"])

    def test_teacher_advisor_detects_weakest_domain(self):
        res = advise_teacher_or_student([3.8, 3.9, 3.6, 3.8, 3.2, 2.1])
        self.assertEqual(res["priority_gaps"][0]["code"], "D6")


if __name__ == "__main__":
    unittest.main()
