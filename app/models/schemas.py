from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class APIModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ScoreComponent(APIModel):
    value: float | None = Field(ge=0, le=1)
    weight: float = Field(ge=0, le=1)
    points: float = Field(ge=0, le=100)
    status: Literal["used", "disabled", "unavailable"]


class Components(APIModel):
    tfidf: ScoreComponent
    semantic: ScoreComponent
    skills: ScoreComponent


class SectionScores(APIModel):
    skills: float | None = Field(ge=0, le=100)
    experience_keywords: float | None = Field(ge=0, le=100)
    education: float | None = Field(ge=0, le=100)
    overall_text_similarity: float | None = Field(ge=0, le=100)


class Suggestion(APIModel):
    priority: Literal["High", "Medium", "Low"]
    action: str
    reason: str


class AnalysisResponse(APIModel):
    score: float | None = Field(ge=0, le=100)
    mode: Literal["full", "lightweight"]
    components: Components
    matched_skills: list[str]
    missing_skills: list[str]
    section_scores: SectionScores
    suggestions: list[Suggestion]
    scored_at: datetime
    trace_id: UUID


class ErrorResponse(APIModel):
    code: str
    message: str
    trace_id: UUID
