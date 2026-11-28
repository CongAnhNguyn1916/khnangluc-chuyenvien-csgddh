import unittest

from src.ahp import solve_ahp_pairwise_matrix


class TestAHP(unittest.TestCase):
    def test_consistent_matrix_weights_sum_to_one(self):
        criteria = ["C1", "C2", "C3"]
        matrix = [
            [1.0, 2.0, 4.0],
            [0.5, 1.0, 2.0],
            [0.25, 0.5, 1.0],
        ]
        res = solve_ahp_pairwise_matrix(criteria, matrix)
        self.assertTrue(res["is_consistent"])
        self.assertLess(res["consistency_ratio_CR"], 0.01)
        self.assertAlmostEqual(sum(res["weights"].values()), 1.0, places=3)

    def test_inconsistent_matrix_detected(self):
        criteria = ["C1", "C2", "C3"]
        matrix = [
            [1.0, 9.0, 0.111],
            [0.111, 1.0, 9.0],
            [9.0, 0.111, 1.0],
        ]
        res = solve_ahp_pairwise_matrix(criteria, matrix)
        self.assertFalse(res["is_consistent"])
        self.assertGreater(res["consistency_ratio_CR"], 0.10)


if __name__ == "__main__":
    unittest.main()
