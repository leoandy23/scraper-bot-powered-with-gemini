from io import StringIO
from typing import Optional

import pandas as pd
import requests
import yfinance as yf

from src.domain.entities.company import Company
from src.domain.exceptions import RepositoryError
from src.domain.interfaces.i_company_repository import ICompanyRepository

_WIKIPEDIA_URL = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
_BROWSER_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/122.0.0.0 Safari/537.36"
)


class SP500Repository(ICompanyRepository):
    """Provides S&P 500 company data.

    Strategy:
    - ``get_all()`` fetches the full company list from Wikipedia (symbol, name,
      sector) with price placeholders. Results are cached for the session.
      Intended for passing context to the AI analyzer.
    - ``get_by_symbol()`` always fetches live market data from yfinance for a
      single company. Intended for enriching the 6 companies identified by
      the analysis.

    This two-step approach avoids making 500 concurrent yfinance requests.
    """

    def __init__(self) -> None:
        self._static_cache: list[Company] | None = None

    def get_all(self) -> list[Company]:
        """Return all S&P 500 companies with static data (no live prices).

        Prices are set to 0.0 as placeholders — call ``get_by_symbol()``
        to obtain live market data for specific companies after analysis.

        Raises:
            RepositoryError: If the Wikipedia page cannot be fetched or parsed.
        """
        if self._static_cache is not None:
            return self._static_cache

        try:
            # pandas.read_html uses urllib which Wikipedia blocks (403).
            # Fetch the HTML ourselves with a browser User-Agent, then parse.
            response = requests.get(
                _WIKIPEDIA_URL,
                headers={"User-Agent": _BROWSER_UA},
                timeout=15,
            )
            response.raise_for_status()
            tables = pd.read_html(StringIO(response.text))
            df = tables[0][["Symbol", "Security", "GICS Sector"]]
        except Exception as exc:
            raise RepositoryError(
                f"Failed to fetch S&P 500 list from Wikipedia: {exc}"
            ) from exc

        companies = [
            Company(
                symbol=str(row["Symbol"]).strip(),
                name=str(row["Security"]).strip(),
                sector=str(row["GICS Sector"]).strip(),
                current_price=0.0,
                price_change_pct=0.0,
            )
            for _, row in df.iterrows()
        ]

        self._static_cache = companies
        return self._static_cache

    def get_by_symbol(self, symbol: str) -> Optional[Company]:
        """Return a single company with live market data from yfinance.

        Always performs a fresh yfinance request — no caching.

        Args:
            symbol: The ticker symbol (e.g. 'AAPL').

        Returns:
            A Company with live price data, or None if symbol is unknown.
        """
        base = self._find_static(symbol.upper())
        if base is None:
            return None
        return self._enrich_with_live_data(base)

    # ------------------------------------------------------------------ #
    # Private helpers                                                      #
    # ------------------------------------------------------------------ #

    def _find_static(self, symbol: str) -> Optional[Company]:
        """Look up a company in the cached static list."""
        return next(
            (c for c in self.get_all() if c.symbol == symbol),
            None,
        )

    def _enrich_with_live_data(self, base: Company) -> Optional[Company]:
        """Replace price placeholders with live yfinance data."""
        try:
            info = yf.Ticker(base.symbol).info
            price = float(info.get("currentPrice") or info.get("regularMarketPrice", 0.0))
            change_pct = float(info.get("regularMarketChangePercent", 0.0))
            market_cap = info.get("marketCap")
            return Company(
                symbol=base.symbol,
                name=base.name,
                sector=base.sector,
                current_price=price,
                price_change_pct=change_pct,
                market_cap=float(market_cap) if market_cap else None,
            )
        except Exception:
            # Return base company with placeholder prices rather than failing hard
            return base
