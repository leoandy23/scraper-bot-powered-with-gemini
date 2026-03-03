from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class TruthPost:
    """Immutable representation of a single post from TRUTH Social."""

    id: str
    content: str
    author: str
    created_at: datetime
    url: str
    likes_count: int = 0
    reblogs_count: int = 0
    replies_count: int = 0

    def __str__(self) -> str:
        return (
            f"[{self.created_at:%Y-%m-%d %H:%M}] @{self.author}: "
            f"{self.content[:80]}{'...' if len(self.content) > 80 else ''}"
        )
