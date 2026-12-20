from typing import Dict, List, Literal, Optional, Type

from pydantic import BaseModel, Field, ValidationError


class LoginPayload(BaseModel):
    username: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=128)


class PredictPayload(BaseModel):
    role: str = Field(default="he_admin", max_length=40)
    scores: List[float] = Field(min_length=5, max_length=6)


class AssessmentPayload(BaseModel):
    avg_score: float = Field(ge=0.0, le=5.0)
    rank_label: str = Field(default="", max_length=80)
    scores: List[float] = Field(min_length=1, max_length=6)
    term_label: str = Field(default="HK2 2026-2027", max_length=40)
    period_type: Literal["semester", "month"] = "semester"


class LearningPlanGeneratePayload(BaseModel):
    target_score: float = Field(default=3.8, ge=2.0, le=5.0)
    scores: Optional[List[float]] = None


class LearningPlanUpdatePayload(BaseModel):
    item_id: int = Field(gt=0)
    status: Literal["pending", "in_progress", "completed"]
    evidence_url: str = Field(default="", max_length=500)
    evidence_note: str = Field(default="", max_length=500)


class LearningPlanReviewPayload(BaseModel):
    item_id: int = Field(gt=0)
    review_status: Literal["unreviewed", "approved", "needs_revision"]
    reviewer_note: str = Field(default="", max_length=500)


class SjtSubmitPayload(BaseModel):
    answers: Dict[str, str] = Field(min_length=1)


class AppealPayload(BaseModel):
    staff_id: str = Field(default="", max_length=64)
    note: str = Field(default="", max_length=1000)


def validate_payload(schema_cls: Type[BaseModel], data: dict) -> BaseModel:
    try:
        return schema_cls.model_validate(data)
    except ValidationError as exc:
        first = exc.errors()[0]
        loc = ".".join(str(x) for x in first.get("loc", ()))
        msg = first.get("msg", "Dữ liệu không hợp lệ")
        raise ValueError(f"{loc}: {msg}" if loc else msg)
