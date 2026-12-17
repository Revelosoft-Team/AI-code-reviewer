
from pydantic import BaseModel, Field
from typing import Literal


class ReviewIssue(BaseModel):
    """One issue identified by the AI reviewer."""

    severity: Literal["critical", "high", "medium", "low"]
    filename: str
    line_number: int = Field(ge=1)
    title: str
    description: str
    suggested_fix: str = ""


class CodeReviewResult(BaseModel):
    """Complete AI code review result."""

    summary: str
    issues: list[ReviewIssue] = Field(default_factory=list)
