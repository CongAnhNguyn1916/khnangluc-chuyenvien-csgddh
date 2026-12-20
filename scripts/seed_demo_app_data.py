import argparse
import json
import os
import sys
import time
from typing import Dict

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJ_ROOT not in sys.path:
    sys.path.insert(0, PROJ_ROOT)

from app.auth_store import DualPortalStore
from src.learning_plan import build_learning_plan_items
from src.sjt import grade_sjt_submission

DEFAULT_DATASET_PATH = os.path.join(
    PROJ_ROOT,
    "datasets",
    "03_synthetic_demo_datasets",
    "SYNTHETIC_APP_TEST_DATASET.json",
)


def _clear_storage_files(storage_dir: str) -> None:
    if not os.path.isdir(storage_dir):
        return
    for name in ("admin_portal.db", "learner_portal.db", ".vault_key"):
        path = os.path.join(storage_dir, name)
        if os.path.exists(path):
            os.remove(path)
        for suffix in ("-wal", "-shm", "-journal"):
            aux = path + suffix
            if os.path.exists(aux):
                os.remove(aux)


def _backdate_latest_assessment(store: DualPortalStore, assessment_id: int, account_id: int, days_ago: int) -> None:
    if days_ago <= 0:
        return
    ts = int(time.time()) - int(days_ago) * 86400
    with store._connect(store.learner_db_path) as conn:
        row = conn.execute(
            "SELECT period_type, term_label, avg_score, rank_label, scores_json FROM assessments WHERE id = ? AND account_id = ?",
            (int(assessment_id), int(account_id)),
        ).fetchone()
        if not row:
            return
        sig = store._sign_assessment(
            account_id,
            row["period_type"],
            row["term_label"],
            row["avg_score"],
            row["rank_label"],
            row["scores_json"],
            ts,
        )
        conn.execute(
            "UPDATE assessments SET created_at = ?, record_hmac = ? WHERE id = ? AND account_id = ?",
            (ts, sig, int(assessment_id), int(account_id)),
        )


def seed_app_test_dataset(
    storage_dir: str,
    dataset_path: str = DEFAULT_DATASET_PATH,
    reset: bool = False,
) -> Dict:
    if reset:
        _clear_storage_files(storage_dir)
    with open(dataset_path, "r", encoding="utf-8") as f:
        dataset = json.load(f)

    store = DualPortalStore(storage_dir)
    default_password = dataset.get("default_password", "Test@123")
    sjt_profiles = dataset.get("sjt_profiles", {})

    existing_learners = {a["username"]: a for a in store.list_accounts("learner")}
    created_accounts = 0
    skipped_accounts = 0
    created_assessments = 0
    created_sjt = 0
    created_idp_items = 0

    for acc in dataset.get("accounts", []):
        uname = acc["username"]
        if uname in existing_learners:
            skipped_accounts += 1
            continue
        user = store.create_account(
            "learner",
            uname,
            acc["full_name"],
            acc.get("role_type", "Chuyên viên hành chính"),
            acc.get("unit", ""),
            acc.get("password", default_password),
            tenure_group=acc.get("tenure_group", ""),
            oecd_tier=acc.get("oecd_tier", ""),
        )
        created_accounts += 1
        uid = int(user["id"])

        latest_scores = []
        for row in acc.get("assessments", []):
            rec = store.save_learner_assessment(
                uid,
                float(row["avg_score"]),
                row["rank_label"],
                [float(x) for x in row["scores"]],
                term_label=row["term_label"],
                period_type=row.get("period_type", "semester"),
            )
            _backdate_latest_assessment(store, rec["id"], uid, int(row.get("days_ago", 0)))
            latest_scores = [float(x) for x in row["scores"]]
            created_assessments += 1

        sjt_group_scores = None
        sjt_key = acc.get("sjt_profile")
        if sjt_key and sjt_key in sjt_profiles:
            answers = sjt_profiles[sjt_key]
            graded = grade_sjt_submission(answers)
            store.save_sjt_attempt(
                uid,
                graded["overall_score"],
                graded["accuracy_pct"],
                graded["group_scores"],
                answers,
            )
            sjt_group_scores = graded["group_scores"]
            created_sjt += 1

        idp_cfg = acc.get("idp_demo")
        if idp_cfg:
            if len(latest_scores) >= 5:
                domain_map = {f"GRP{i + 1}": latest_scores[i] for i in range(5)}
            else:
                domain_map = {"GRP1": 3.2, "GRP2": 3.1, "GRP3": 2.6, "GRP4": 3.0, "GRP5": 3.5}
            plan_items = build_learning_plan_items(
                domain_map,
                role_type=acc.get("role_type", "Chuyên viên hành chính"),
                target_score=float(idp_cfg.get("target_score", 4.0)),
                sjt_group_scores=sjt_group_scores,
            )
            saved_items = store.create_learning_plan(uid, plan_items)
            created_idp_items += len(saved_items)
            for upd in idp_cfg.get("updates", []):
                idx = int(upd["index"])
                if idx < 0 or idx >= len(saved_items):
                    continue
                item_id = saved_items[idx]["id"]
                store.update_learning_plan_item(
                    uid,
                    item_id,
                    upd.get("status", "in_progress"),
                    evidence_url=upd.get("evidence_url", ""),
                    evidence_note=upd.get("evidence_note", ""),
                )
                rv_status = upd.get("review_status", "unreviewed")
                if rv_status in ("approved", "needs_revision"):
                    store.review_learning_plan_item(
                        item_id,
                        rv_status,
                        upd.get("reviewer_note", ""),
                        upd.get("reviewed_by", "daotao_admin"),
                    )

    existing_appeals = {(a["staff_id"], a["note"]) for a in store.list_appeals(limit=200)}
    created_appeals = 0
    for ap in dataset.get("appeals", []):
        key = (ap["staff_id"], ap["note"])
        if key in existing_appeals:
            continue
        store.save_appeal(ap["staff_id"], ap.get("requested_by", "daotao_admin"), ap["note"])
        created_appeals += 1

    sample_integrity = {}
    for acc in dataset.get("accounts", []):
        if acc["username"] in ("cv_daotao_01", "cv_hcth_01"):
            row = next((a for a in store.list_accounts("learner") if a["username"] == acc["username"]), None)
            if row:
                sample_integrity[acc["username"]] = store.verify_learner_vault_integrity(row["id"])

    analytics = store.get_live_unit_analytics()
    return {
        "dataset_type": dataset.get("dataset_type", "SYNTHETIC_APP_TEST_DEMO"),
        "storage_dir": storage_dir,
        "created_accounts": created_accounts,
        "skipped_accounts": skipped_accounts,
        "created_assessments": created_assessments,
        "created_sjt_attempts": created_sjt,
        "created_idp_items": created_idp_items,
        "created_appeals": created_appeals,
        "total_learner_accounts": len(store.list_accounts("learner")),
        "total_assessments": analytics["total_assessments"],
        "visible_units": [u["unit"] for u in analytics["units"] if not u["suppressed"]],
        "suppressed_units": [u["unit"] for u in analytics["units"] if u["suppressed"]],
        "sample_integrity": sample_integrity,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--storage-dir", default=os.path.join(PROJ_ROOT, "storage"))
    parser.add_argument("--dataset", default=DEFAULT_DATASET_PATH)
    parser.add_argument("--reset", action="store_true")
    args = parser.parse_args()
    summary = seed_app_test_dataset(args.storage_dir, dataset_path=args.dataset, reset=args.reset)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
