import logging

from src.application.services.analysis_service import AnalysisService
from src.domain.entities.analysis_result import AnalysisResult
from src.domain.exceptions import AnalyzerError, RepositoryError, ScraperError

logger = logging.getLogger(__name__)


class AnalyzeLatestPostUseCase:
    """Triggers a full analysis cycle and stores the latest result in memory.

    Acts as the single entry point for the analysis pipeline, whether called
    manually from a Flask route or automatically by the scheduler.

    The latest successful result is held in ``latest_result`` and is replaced
    on every successful execution. Failures are logged but do not overwrite
    the last valid result.
    """

    def __init__(self, analysis_service: AnalysisService) -> None:
        self._service = analysis_service
        self._latest_result: AnalysisResult | None = None

    def execute(self) -> AnalysisResult:
        """Run the pipeline and return the new AnalysisResult.

        Raises:
            ScraperError: If the TRUTH Social post cannot be fetched.
            RepositoryError: If S&P 500 data cannot be retrieved.
            AnalyzerError: If the AI analysis fails.
        """
        logger.info("AnalyzeLatestPostUseCase: starting pipeline.")
        try:
            result = self._service.run()
            self._latest_result = result
            logger.info("AnalyzeLatestPostUseCase: pipeline completed. %s", result)
            return result
        except (ScraperError, RepositoryError, AnalyzerError) as exc:
            logger.error("AnalyzeLatestPostUseCase: pipeline failed — %s", exc)
            raise

    @property
    def latest_result(self) -> AnalysisResult | None:
        """The last successfully computed AnalysisResult, or None if not yet run."""
        return self._latest_result
