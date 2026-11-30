"""Unit tests cho mô-đun v3: LegalKnowledgeBase (RAG vòng đời văn bản) & Fairness/Privacy Suppression."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.fairness import apply_privacy_suppression, check_group_dif_mean_diff
from src.rag_legal import LegalDocument, LegalKnowledgeBase


class TestV3RagAndFairness(unittest.TestCase):
    def test_legal_kb_filters_expired_and_refuses_ungrounded(self):
        docs = [
            LegalDocument(
                doc_id="91/2025/QH15",
                title="Luật Bảo vệ dữ liệu cá nhân",
                issuer="Quốc hội",
                issue_date="2025-06-26",
                effective_date="2026-01-01",
                status="active",
                clause_id="Điều 12",
                content="Xử lý dữ liệu cá nhân phải có sự đồng ý rõ ràng và lập hồ sơ đánh giá tác động.",
            ),
            LegalDocument(
                doc_id="13/2023/NĐ-CP",
                title="Nghị định cũ hết hiệu lực",
                issuer="Chính phủ",
                issue_date="2023-04-17",
                effective_date="2023-07-01",
                expiry_date="2026-01-01",
                status="repealed",
                clause_id="Điều 5",
                content="Quy định cũ về dữ liệu cá nhân đã bị thay thế.",
            ),
        ]
        kb = LegalKnowledgeBase(docs)

        res_ok = kb.query("đánh giá tác động dữ liệu cá nhân", as_of_date="2026-11-30")
        self.assertTrue(res_ok["answered"])
        self.assertEqual(res_ok["citations"][0]["doc_id"], "91/2025/QH15")

        res_refuse = kb.query("quy trình đấu thầu xây dựng cầu đường", as_of_date="2026-11-30")
        self.assertFalse(res_refuse["answered"])
        self.assertEqual(res_refuse["citations"], [])

    def test_privacy_complementary_suppression_and_dif(self):
        counts = {"DaoTao": 45, "TCCB": 12, "PhapChe": 3, "TaiChinh": 10}
        sup = apply_privacy_suppression(counts, min_group_size=5)
        self.assertEqual(sup["primary_suppressed"], ["PhapChe"])
        # Vì chỉ có 1 nhóm < 5 nên nhóm nhỏ thứ hai (TaiChinh=10) cũng phải bị ẩn bổ sung
        self.assertEqual(sup["complementary_suppressed"], ["TaiChinh"])
        self.assertIsNone(sup["display_counts"]["PhapChe"])
        self.assertIsNone(sup["display_counts"]["TaiChinh"])

        # DIF giả lập: ở cùng tầng tổng điểm, nhóm B cao hơn nhóm A đúng 1.5 điểm ở câu item_cntt
        records = []
        for i in range(18):
            tot = 10 + (i % 3) * 10
            records.append({"grp": "A", "total": tot, "item_cntt": 2.0})
            records.append({"grp": "B", "total": tot, "item_cntt": 3.5})
        dif = check_group_dif_mean_diff(records, "item_cntt", "grp", "total", "A", "B", dif_threshold=0.5)
        self.assertTrue(dif["dif_flagged"])
        self.assertAlmostEqual(dif["mean_abs_diff"], 1.5, places=4)


if __name__ == "__main__":
    unittest.main()
