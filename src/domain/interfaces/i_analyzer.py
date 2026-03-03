from abc import ABC, abstractmethod

from src.domain.entities.analysis_result import AnalysisResult
from src.domain.entities.company import Company
from src.domain.entities.truth_post import TruthPost


class IAnalyzer(ABC):
    """Interface for analyzing the market impact of a social media post.

    Implementations may use any AI backend (Gemini, OpenAI, etc.)
    as long as they conform to this contract.
    """

    @abstractmethod
    def analyze(self, post: TruthPost, companies: list[Company]) -> AnalysisResult:
        """Identify which companies are most impacted by the given post.

        Args:
            post: The social media post to analyze.
            companies: Full list of candidate companies to evaluate.

        Returns:
            An AnalysisResult with the top affected companies and justifications.

        Raises:
            AnalyzerError: If the analysis cannot be completed.
        """
        ...
