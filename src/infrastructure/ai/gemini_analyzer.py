import json
import re
from dataclasses import replace
from datetime import datetime, timezone

from src.domain.entities.analysis_result import AnalysisResult, CompanyAnalysis, Sentiment
from src.domain.entities.company import Company
from src.domain.entities.truth_post import TruthPost
from src.domain.exceptions import AnalyzerError
from src.domain.interfaces.i_analyzer import IAnalyzer
from src.infrastructure.ai.gemini_client_factory import GeminiClientFactory

_PROMPT_TEMPLATE = """\
You are a financial analyst specializing in US equities and political risk.

Trump's latest TRUTH Social post:
\"\"\"
{post_content}
\"\"\"
Posted on: {post_date}

Below is the list of S&P 500 companies (SYMBOL | Name | Sector):
{companies_list}

Task:
1. Identify the TOP 3 companies most POSITIVELY affected by this post.
   (e.g. companies praised, industries promoted, sectors benefiting from the stance)
2. Identify the TOP 3 companies most NEGATIVELY affected by this post.
   (e.g. companies criticized, sectors under threat, industries targeted by policy)

Respond ONLY with a valid JSON object in this exact format — no markdown, no extra text:
{{
  "summary": "One paragraph summarizing the market implications of this post.",
  "positively_affected": [
    {{"symbol": "TICKER", "justification": "1-2 sentence reason.", "impact_score": 0.85}},
    {{"symbol": "TICKER", "justification": "1-2 sentence reason.", "impact_score": 0.72}},
    {{"symbol": "TICKER", "justification": "1-2 sentence reason.", "impact_score": 0.61}}
  ],
  "negatively_affected": [
    {{"symbol": "TICKER", "justification": "1-2 sentence reason.", "impact_score": 0.90}},
    {{"symbol": "TICKER", "justification": "1-2 sentence reason.", "impact_score": 0.75}},
    {{"symbol": "TICKER", "justification": "1-2 sentence reason.", "impact_score": 0.60}}
  ]
}}

Rules:
- Use only symbols from the provided list.
- impact_score must be a float between 0.0 and 1.0.
- Justifications must be specific to the post content, not generic.
- If the post has no clear market implications, return your best educated assessment.
"""


class GeminiAnalyzer(IAnalyzer):
    """Analyzes market impact of a social post using Google Gemini.

    Sends a structured prompt to Gemini and parses the JSON response
    to build an ``AnalysisResult`` with the top affected S&P 500 companies.
    """

    def __init__(self, factory: GeminiClientFactory) -> None:
        self._factory = factory

    def analyze(self, post: TruthPost, companies: list[Company]) -> AnalysisResult:
        """Identify which S&P 500 companies are most impacted by the post.

        Args:
            post: The TRUTH Social post to analyze.
            companies: Full S&P 500 list (static data — prices not required here).

        Returns:
            An ``AnalysisResult`` with top 3 positive and top 3 negative companies.

        Raises:
            AnalyzerError: If Gemini returns invalid JSON or an unexpected symbol.
        """
        client = self._factory.client
        model_name = self._factory.model_name
        prompt = self._build_prompt(post, companies)

        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
            )
            raw_text = response.text
        except Exception as exc:
            raise AnalyzerError(f"Gemini request failed: {exc}") from exc

        data = self._parse_json_response(raw_text)
        company_map = {c.symbol: c for c in companies}

        positively_affected = tuple(
            self._build_company_analysis(item, company_map, Sentiment.POSITIVE)
            for item in data.get("positively_affected", [])
        )
        negatively_affected = tuple(
            self._build_company_analysis(item, company_map, Sentiment.NEGATIVE)
            for item in data.get("negatively_affected", [])
        )

        return AnalysisResult(
            post=post,
            positively_affected=positively_affected,
            negatively_affected=negatively_affected,
            summary=data.get("summary", ""),
            analyzed_at=datetime.now(timezone.utc),
        )

    # ------------------------------------------------------------------ #
    # Private helpers                                                      #
    # ------------------------------------------------------------------ #

    def _build_prompt(self, post: TruthPost, companies: list[Company]) -> str:
        companies_list = "\n".join(
            f"{c.symbol} | {c.name} | {c.sector}" for c in companies
        )
        return _PROMPT_TEMPLATE.format(
            post_content=post.content,
            post_date=post.created_at.strftime("%Y-%m-%d %H:%M UTC"),
            companies_list=companies_list,
        )

    def _parse_json_response(self, text: str) -> dict:
        """Strip optional markdown fences and parse JSON from Gemini's response."""
        cleaned = re.sub(r"```(?:json)?\s*|\s*```", "", text).strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise AnalyzerError(
                f"Gemini returned non-JSON response: {exc}\nRaw: {text[:300]}"
            ) from exc

    def _build_company_analysis(
        self,
        item: dict,
        company_map: dict[str, Company],
        sentiment: Sentiment,
    ) -> CompanyAnalysis:
        symbol = item.get("symbol", "").strip().upper()
        company = company_map.get(symbol)
        if company is None:
            raise AnalyzerError(
                f"Gemini returned an unknown S&P 500 symbol: '{symbol}'"
            )
        return CompanyAnalysis(
            company=company,
            sentiment=sentiment,
            justification=item.get("justification", ""),
            impact_score=float(item.get("impact_score", 0.5)),
        )
