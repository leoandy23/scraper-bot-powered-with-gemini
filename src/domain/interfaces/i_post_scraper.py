from abc import ABC, abstractmethod

from src.domain.entities.truth_post import TruthPost


class IPostScraper(ABC):
    """Interface for fetching posts from a social network.

    Implementations must not raise on empty results — return an empty list instead.
    Implementations must raise a concrete exception (e.g. ScraperError) on network failures.
    """

    @abstractmethod
    def get_latest_post(self) -> TruthPost:
        """Fetch the single most recent post.

        Raises:
            ScraperError: If the post cannot be retrieved.
        """
        ...

    @abstractmethod
    def get_posts(self, limit: int = 10) -> list[TruthPost]:
        """Fetch the most recent N posts in reverse chronological order.

        Args:
            limit: Maximum number of posts to return.

        Raises:
            ScraperError: If posts cannot be retrieved.
        """
        ...
