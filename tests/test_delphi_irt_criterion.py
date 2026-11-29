"""Unit tests cho các mô-đun v2: Delphi, AHP AIJ/Saaty, IRT/CAT và Criterion ML."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ahp import aggregate_ahp_experts, validate_saaty_matrix
from src.criterion import k_fold_r2_and_permutation_test
from src.delphi import compute_aikens_v, compute_cvi, compute_iqr, compute_kendalls_w, evaluate_delphi_round
from src.irt import (
    estimate_theta_eap,
    fisher_info_2pl,
    prob_2pl,
    simulate_cat_session,
    simulate_multidomain_cat,
)


class TestV2Modules(unittest.TestCase):
    def test_delphi_consensus_and_cvi(self):
        self.assertEqual(compute_iqr([4, 4, 5, 5, 5]), 1.0)
        self.assertEqual(compute_aikens_v([5, 5, 5], 1, 5), 1.0)
        cvi = compute_cvi([[4, 3, 2], [4, 4, 2], [3, 4, 1]])
        self.assertEqual(cvi["i_cvi"], [1.0, 1.0, 0.0])
        self.assertAlmostEqual(cvi["s_cvi_ave"], 0.6667, places=4)

        w = compute_kendalls_w([[1, 2, 3], [1, 2, 3], [1, 2, 3]])
        self.assertEqual(w, 1.0)

        res = evaluate_delphi_round({"G1.1": [4, 4, 5, 5], "G1.2": [2, 3, 4, 5]})
        self.assertTrue(res["items"]["G1.1"]["consensus_reached"])
        self.assertFalse(res["items"]["G1.2"]["consensus_reached"])

    def test_ahp_saaty_validation_and_aij_bootstrap(self):
        valid_mat = [
            [1, 2, 3],
            [0.5, 1, 2],
            [1 / 3, 0.5, 1],
        ]
        invalid_mat = [
            [1, 0.85, 3],
            [1.18, 1, 2],
            [1 / 3, 0.5, 1],
        ]
        self.assertTrue(validate_saaty_matrix(valid_mat)["valid"])
        self.assertFalse(validate_saaty_matrix(invalid_mat)["valid"])

        agg = aggregate_ahp_experts(["A", "B", "C"], [valid_mat, valid_mat, valid_mat], n_bootstrap=50)
        self.assertTrue(agg["is_consistent"])
        self.assertEqual(agg["n_consistent_experts"], 3)
        self.assertAlmostEqual(sum(agg["weights"].values()), 1.0, places=3)

    def test_irt_2pl_eap_and_cat_shortening(self):
        self.assertAlmostEqual(prob_2pl(0.0, 1.5, 0.0), 0.5, places=4)
        self.assertGreater(fisher_info_2pl(0.0, 1.5, 0.0), fisher_info_2pl(2.5, 1.5, 0.0))

        th, se = estimate_theta_eap([(1.5, -1.0, 1), (1.5, 0.0, 1), (1.5, 1.0, 0)])
        self.assertGreater(th, -0.5)
        self.assertLess(se, 1.0)

        bank = [{"id": f"Q{i}", "a": 1.4, "b": -2.0 + i * 0.15} for i in range(30)]
        sim = simulate_cat_session(0.5, bank, se_stop=0.35, min_items=5, max_items=30, seed=7)
        self.assertLess(sim["n_items_used"], 30)
        self.assertLessEqual(sim["se"], 0.36)

    def test_criterion_ridge_beats_dummy_and_permutation(self):
        # Dữ liệu tuyến tính có nhiễu nhẹ: tín hiệu rõ rệt
        X = [[float(i), float(i % 5)] for i in range(1, 61)]
        y = [2.0 * row[0] - 0.5 * row[1] + (1 if i % 2 == 0 else -1) for i, row in enumerate(X)]
        res = k_fold_r2_and_permutation_test(X, y, n_splits=5, n_perm=30, l2=0.1, seed=42)
        self.assertTrue(res["beats_baseline"])
        self.assertGreater(res["ridge_r2"], 0.90)
        self.assertLess(res["perm_p_value"], 0.05)

    def test_multidomain_cat_covers_all_five_domains(self):
        domains = ["GRP1", "GRP2", "GRP3", "GRP4", "GRP5"]
        bank = []
        for d in domains:
            for k in range(6):
                bank.append({"id": f"{d}_{k}", "domain": d, "a": 1.3, "b": -1.5 + k * 0.6})
        true_thetas = {"GRP1": 0.5, "GRP2": 0.2, "GRP3": -0.4, "GRP4": 0.0, "GRP5": 0.8}
        sim = simulate_multidomain_cat(
            true_thetas, bank, min_items_per_domain=3, max_total_items=20, se_stop=0.45, seed=11
        )
        self.assertLessEqual(sim["n_items_used"], 20)
        for d in domains:
            self.assertGreaterEqual(sim["items_per_domain"][d], 3)


if __name__ == "__main__":
    unittest.main()
