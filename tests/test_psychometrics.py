import unittest

from src.psychometrics import compute_cronbach_alpha, evaluate_scale_reliability, pearson_corr


class TestPsychometrics(unittest.TestCase):
    def test_pearson_perfect_positive(self):
        self.assertAlmostEqual(pearson_corr([1, 2, 3, 4], [2, 4, 6, 8]), 1.0, places=5)

    def test_cronbach_alpha_high_consistency(self):
        matrix = [
            [1.0, 1.0, 1.0],
            [2.0, 2.0, 2.1],
            [3.0, 3.1, 3.0],
            [4.0, 4.0, 3.9],
            [5.0, 5.0, 5.0],
        ]
        alpha = compute_cronbach_alpha(matrix)
        self.assertGreater(alpha, 0.95)

    def test_evaluate_scale_reliability_structure(self):
        matrix = [
            [2.0, 2.0, 3.0],
            [3.0, 3.0, 3.0],
            [4.0, 4.0, 4.0],
            [5.0, 4.0, 5.0],
        ]
        rep = evaluate_scale_reliability("TestScale", ["Q1", "Q2", "Q3"], matrix)
        self.assertEqual(rep.n_samples, 4)
        self.assertEqual(rep.n_items, 3)
        self.assertEqual(len(rep.items), 3)


if __name__ == "__main__":
    unittest.main()
