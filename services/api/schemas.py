"""HTTP request models for B-07 (response bodies use S-01 schemas)."""

from __future__ import annotations

from typing import Literal

from pydantic import Field, model_validator

from schemas.models import StrictModel


class JobCreateRequest(StrictModel):
    run_id: str | None = Field(default=None, max_length=128)
    scenario_id: str | None = Field(default=None, max_length=128)
    video_uri: str | None = Field(default=None, max_length=512)
    mock: bool = True


class ReviewRequest(StrictModel):
    decision: Literal["confirm", "reject"]
    reviewer: str = Field(min_length=1, max_length=64)
    comment: str = Field(default="", max_length=500)

    @model_validator(mode="after")
    def reject_needs_reason(self) -> "ReviewRequest":
        if self.decision == "reject" and not self.comment.strip():
            raise ValueError("reject requires a comment")
        return self


class PresignRequest(StrictModel):
    filename: str = Field(min_length=1, max_length=255)
    content_type: str = Field(default="video/mp4", max_length=128)
