import tempfile
import unittest

from app.auth_store import DualPortalStore
from scripts.seed_demo_app_data import seed_app_test_dataset


class TestAppTestDataset(unittest.TestCase):
    def test_seed_dataset_integrity_idempotency_and_privacy(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            first = seed_app_test_dataset(tmpdir, reset=True)
            self.assertEqual(first["dataset_type"], "SYNTHETIC_APP_TEST_DEMO")
            self.assertEqual(first["created_accounts"], 16)
            self.assertEqual(first["total_learner_accounts"], 18)
            self.assertGreaterEqual(first["created_assessments"], 20)
            self.assertEqual(first["created_sjt_attempts"], 6)
            self.assertGreaterEqual(first["created_idp_items"], 12)
            self.assertEqual(first["created_appeals"], 3)
            self.assertIn("Phòng Đào tạo", first["visible_units"])
            self.assertIn("Phòng Hành chính - Tổng hợp", first["visible_units"])
            self.assertIn("Phòng Công nghệ thông tin", first["suppressed_units"])
            self.assertIn("Phòng Tài chính - Kế hoạch", first["suppressed_units"])
            for uname, integrity in first["sample_integrity"].items():
                self.assertTrue(integrity["vault_ok"], uname)
                self.assertEqual(integrity["tampered_records"], 0, uname)

            second = seed_app_test_dataset(tmpdir, reset=False)
            self.assertEqual(second["created_accounts"], 0)
            self.assertEqual(second["skipped_accounts"], 16)
            self.assertEqual(second["total_learner_accounts"], 18)
            self.assertEqual(second["total_assessments"], first["total_assessments"])

            store = DualPortalStore(tmpdir)
            plans = store.list_all_learning_plans_for_admin()
            review_states = {p["review_status"] for p in plans}
            self.assertIn("approved", review_states)
            self.assertIn("unreviewed", review_states)
            self.assertIn("needs_revision", review_states)
            for p in plans:
                self.assertTrue(p["integrity_verified"])

            analytics = store.get_live_unit_analytics()
            tier_visible = [g["group"] for g in analytics["by_oecd_tier"]["groups"] if not g["suppressed"]]
            tier_hidden = [g["group"] for g in analytics["by_oecd_tier"]["groups"] if g["suppressed"]]
            self.assertTrue(len(tier_visible) >= 1)
            self.assertTrue(len(tier_hidden) >= 1)
