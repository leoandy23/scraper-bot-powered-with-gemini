from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Company:
    """Immutable representation of an S&P 500 company with its market data."""

    symbol: str
    name: str
    sector: str
    current_price: float
    price_change_pct: float
    market_cap: Optional[float] = None

    def __str__(self) -> str:
        direction = "+" if self.price_change_pct >= 0 else ""
        return (
            f"{self.symbol} — {self.name} ({self.sector}) | "
            f"${self.current_price:.2f} ({direction}{self.price_change_pct:.2f}%)"
        )
