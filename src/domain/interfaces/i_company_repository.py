from abc import ABC, abstractmethod
from typing import Optional

from src.domain.entities.company import Company


class ICompanyRepository(ABC):
    """Interface for accessing S&P 500 company data and market prices.

    Implementations are responsible for fetching both the company list
    and up-to-date market data without any manual intervention.
    """

    @abstractmethod
    def get_all(self) -> list[Company]:
        """Return all available companies with current market data.

        Raises:
            RepositoryError: If company data cannot be retrieved.
        """
        ...

    @abstractmethod
    def get_by_symbol(self, symbol: str) -> Optional[Company]:
        """Return a single company by its ticker symbol, or None if not found.

        Args:
            symbol: The ticker symbol (e.g. 'AAPL').
        """
        ...
