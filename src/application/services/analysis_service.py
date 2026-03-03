from dataclasses import replace

from src.domain.entities.analysis_result import AnalysisResult, CompanyAnalysis
from src.domain.interfaces.i_analyzer import IAnalyzer
from src.domain.interfaces.i_company_repository import ICompanyRepository
from src.domain.interfaces.i_post_scraper import IPostScraper


class AnalysisService:
    """Orchestrates the full analysis pipeline.

    Steps:
    1. Fetch the latest Trump post via the scraper.
    2. Load the S&P 500 company list (static data, no live prices).
    3. Send post + companies to the AI analyzer to identify top impacted companies.
    4. Enrich only the 6 identified companies with live market data from yfinance.

    All dependencies are injected (SOLID-D), making this service testable
    and independent of concrete infrastructure implementations.
    """

    def __init__(
        self,
        scraper: IPostScraper,
        company_repo: ICompanyRepository,
        analyzer: IAnalyzer,
    ) -> None:
        self._scraper = scraper
        self._company_repo = company_repo
        self._analyzer = analyzer

    def run(self) -> AnalysisResult:
        """Execute the full pipeline and return an enriched AnalysisResult."""
        post = self._scraper.get_latest_post()
        companies = self._company_repo.get_all()
        result = self._analyzer.analyze(post, companies)
        return self._enrich_with_live_prices(result)

    # ------------------------------------------------------------------ #
    # Private helpers                                                      #
    # ------------------------------------------------------------------ #

    def _enrich_with_live_prices(self, result: AnalysisResult) -> AnalysisResult:
        """Replace price placeholders on the 6 identified companies with live data."""
        enriched_positive = tuple(
            self._enrich_company_analysis(ca) for ca in result.positively_affected
        )
        enriched_negative = tuple(
            self._enrich_company_analysis(ca) for ca in result.negatively_affected
        )
        return replace(
            result,
            positively_affected=enriched_positive,
            negatively_affected=enriched_negative,
        )

    def _enrich_company_analysis(self, ca: CompanyAnalysis) -> CompanyAnalysis:
        """Fetch live market data for a single company and return an updated DTO."""
        enriched_company = self._company_repo.get_by_symbol(ca.company.symbol)
        if enriched_company is None:
            return ca
        return replace(ca, company=enriched_company)
