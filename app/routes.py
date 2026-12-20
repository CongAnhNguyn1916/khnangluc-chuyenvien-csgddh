from typing import Dict, List, Optional, Tuple

from app.api_schemas import (
    LearningPlanGeneratePayload,
    LearningPlanReviewPayload,
    LearningPlanUpdatePayload,
    SjtSubmitPayload,
    validate_payload,
)
from app.auth_store import DualPortalStore
from src.learning_plan import build_learning_plan_items, summarize_learning_plan
from src.sjt import get_sjt_bank, grade_sjt_submission


def build_health_payload(store: DualPortalStore) -> Tuple[int, Dict]:
    return 200, {
        "status": "ok",
        "schema_versions": store.get_schema_versions(),
    }


def _scores_list_to_domain_map(scores: List[float]) -> Dict[str, float]:
    if len(scores) == 5:
        keys = ["GRP1", "GRP2", "GRP3", "GRP4", "GRP5"]
    else:
        keys = ["D1", "D2", "D3", "D4", "D5", "D6"]
    return {keys[i]: float(scores[i]) for i in range(min(len(keys), len(scores)))}


def handle_get_learning_plan(store: DualPortalStore, user: Optional[Dict]) -> Tuple[int, Dict]:
    if not user:
        return 401, {"error": "Unauthorized"}
    items = store.list_learning_plan(user["id"])
    return 200, {"items": items, "summary": summarize_learning_plan(items)}


def handle_generate_learning_plan(
    store: DualPortalStore, user: Optional[Dict], data: Dict
) -> Tuple[int, Dict]:
    if not user:
        return 401, {"error": "Unauthorized"}
    try:
        parsed = validate_payload(LearningPlanGeneratePayload, data or {})
    except ValueError as exc:
        return 400, {"error": str(exc)}

    scores_map: Dict[str, float] = {}
    if parsed.scores:
        scores_map = _scores_list_to_domain_map(parsed.scores)
    else:
        assessments = store.list_learner_assessments(user["id"])
        if assessments:
            scores_map = _scores_list_to_domain_map(assessments[0].get("scores", []))

    attempts = store.list_sjt_attempts(user["id"], limit=1)
    sjt_scores = attempts[0]["group_scores"] if attempts else None
    if not scores_map and sjt_scores:
        scores_map = dict(sjt_scores)
    if not scores_map:
        scores_map = {f"D{i}": 3.0 for i in range(1, 7)}

    plan_defs = build_learning_plan_items(
        scores_by_domain=scores_map,
        role_type=user.get("role_type", "Học sinh / Sinh viên"),
        target_score=parsed.target_score,
        sjt_group_scores=sjt_scores,
    )
    items = store.create_learning_plan(user["id"], plan_defs)
    return 201, {"items": items, "summary": summarize_learning_plan(items)}


def handle_update_learning_plan(
    store: DualPortalStore, user: Optional[Dict], data: Dict
) -> Tuple[int, Dict]:
    if not user:
        return 401, {"error": "Unauthorized"}
    try:
        parsed = validate_payload(LearningPlanUpdatePayload, data or {})
        updated = store.update_learning_plan_item(
            account_id=user["id"],
            item_id=parsed.item_id,
            status=parsed.status,
            evidence_url=parsed.evidence_url,
            evidence_note=parsed.evidence_note,
        )
    except PermissionError as exc:
        return 403, {"error": str(exc)}
    except ValueError as exc:
        return 400, {"error": str(exc)}
    items = store.list_learning_plan(user["id"])
    return 200, {"item": updated, "summary": summarize_learning_plan(items)}


def handle_get_sjt(store: DualPortalStore, user: Optional[Dict]) -> Tuple[int, Dict]:
    if not user:
        return 401, {"error": "Unauthorized"}
    return 200, {
        "questions": get_sjt_bank(include_answers=False),
        "attempts": store.list_sjt_attempts(user["id"]),
    }


def handle_submit_sjt(
    store: DualPortalStore, user: Optional[Dict], data: Dict
) -> Tuple[int, Dict]:
    if not user:
        return 401, {"error": "Unauthorized"}
    try:
        parsed = validate_payload(SjtSubmitPayload, data or {})
        graded = grade_sjt_submission(parsed.answers)
    except ValueError as exc:
        return 400, {"error": str(exc)}
    saved = store.save_sjt_attempt(
        account_id=user["id"],
        overall_score=graded["overall_score"],
        accuracy_pct=graded["accuracy_pct"],
        group_scores=graded["group_scores"],
        answers={k.upper(): v.strip().upper() for k, v in parsed.answers.items()},
    )
    return 201, {"result": graded, "attempt": saved}


def handle_admin_list_learning_plans(
    store: DualPortalStore, admin_user: Optional[Dict]
) -> Tuple[int, Dict]:
    if not admin_user:
        return 401, {"error": "Unauthorized"}
    items = store.list_all_learning_plans_for_admin(limit=100)
    return 200, {"items": items, "summary": summarize_learning_plan(items)}


def handle_admin_review_learning_plan(
    store: DualPortalStore, admin_user: Optional[Dict], data: Dict
) -> Tuple[int, Dict]:
    if not admin_user:
        return 401, {"error": "Unauthorized"}
    try:
        parsed = validate_payload(LearningPlanReviewPayload, data or {})
        updated = store.review_learning_plan_item(
            item_id=parsed.item_id,
            review_status=parsed.review_status,
            reviewer_note=parsed.reviewer_note,
            reviewed_by=admin_user["username"],
        )
    except ValueError as exc:
        return 400, {"error": str(exc)}
    return 200, {"item": updated}
