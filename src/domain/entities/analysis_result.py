from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional

from src.domain.entities.company import Company
from src.domain.entities.truth_post import TruthPost


class Sentiment(Enum):
    """Market sentiment direction derived from the post analysis."""

    POSITIVE = "positive"
    NEGATIVE = "negative"


@dataclass(frozen=True)
class CompanyAnalysis:
    """Analysis result linking a company to a post's market impact."""

    company: Company
    sentiment: Sentiment
    justification: str
    impact_score: float  # Normalized score from 0.0 (low) to 1.0 (high)

    def __post_init__(self) -> None:
        if not 0.0 <= self.impact_score <= 1.0:
            raise ValueError(
                f"impact_score must be between 0.0 and 1.0, got {self.impact_score}"
            )

    def __str__(self) -> str:
        label = "▲ POSITIVO" if self.sentiment == Sentiment.POSITIVE else "▼ NEGATIVO"
        return f"{label} | {self.company.symbol} (score: {self.impact_score:.2f})"


@dataclass(frozen=True)
class AnalysisResult:
    """Complete market impact analysis for a single Trump post."""

    post: TruthPost
    positively_affected: tuple[CompanyAnalysis, ...]
    negatively_affected: tuple[CompanyAnalysis, ...]
    summary: str
    analyzed_at: datetime

    @property
    def all_companies(self) -> tuple[CompanyAnalysis, ...]:
        """Returns all analyzed companies sorted by impact score descending."""
        combined = self.positively_affected + self.negatively_affected
        return tuple(sorted(combined, key=lambda c: c.impact_score, reverse=True))

    def __str__(self) -> str:
        return (
            f"Analysis [{self.analyzed_at:%Y-%m-%d %H:%M}] | "
            f"+{len(self.positively_affected)} positive, "
            f"-{len(self.negatively_affected)} negative"
        )
