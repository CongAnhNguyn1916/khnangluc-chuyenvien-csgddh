"""Unit tests cho DualPortalStore: tách biệt hoàn toàn 2 kho tài khoản Admin và Learner."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.auth_store import DualPortalStore


class TestDualPortalStore(unittest.TestCase):
    def test_strict_isolation_between_admin_and_learner_dbs(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DualPortalStore(tmp)

            # Tài khoản admin không thể đăng nhập ở cổng learner và ngược lại
            self.assertIsNone(store.authenticate("learner", "daotao_admin", "Admin@123"))
            self.assertIsNone(store.authenticate("admin", "giaovien01", "Gv@12345"))

            admin_auth = store.authenticate("admin", "daotao_admin", "Admin@123")
            learner_auth = store.authenticate("learner", "giaovien01", "Gv@12345")
            self.assertIsNotNone(admin_auth)
            self.assertIsNotNone(learner_auth)

            # Token bên learner không hợp lệ ở kho admin và ngược lại
            self.assertIsNone(store.get_user_by_token("admin", learner_auth["token"]))
            self.assertIsNone(store.get_user_by_token("learner", admin_auth["token"]))
            self.assertEqual(store.get_user_by_token("admin", admin_auth["token"])["username"], "daotao_admin")
            self.assertEqual(store.get_user_by_token("learner", learner_auth["token"])["username"], "giaovien01")

    def test_issue_account_appeals_and_learner_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DualPortalStore(tmp)
            created = store.create_account("learner", "canbo_moi", "Trần Mới", "Chuyên viên", "Phòng Đào tạo", "Pass@123")
            self.assertEqual(created["username"], "canbo_moi")

            auth = store.authenticate("learner", "canbo_moi", "Pass@123")
            self.assertIsNotNone(auth)

            saved = store.save_learner_assessment(auth["user"]["id"], 3.85, "TC2 (Thành thạo)", [3.8, 3.8, 4.7, 3.8, 3.8, 3.2])
            self.assertEqual(saved["avg_score"], 3.85)
            hist = store.list_learner_assessments(auth["user"]["id"])
            self.assertEqual(len(hist), 1)
            self.assertEqual(hist[0]["scores"], [3.8, 3.8, 4.7, 3.8, 3.8, 3.2])

            appeal = store.save_appeal("CV_0104", "daotao_admin", "Bổ sung chứng chỉ")
            self.assertEqual(appeal["status"], "pending_review")


if __name__ == "__main__":
    unittest.main()
