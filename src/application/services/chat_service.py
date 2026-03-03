from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from src.domain.entities.analysis_result import AnalysisResult

_SYSTEM_INSTRUCTION = (
    "You are a financial analyst assistant with real-time access to a market impact "
    "analysis of Donald Trump's latest TRUTH Social post. "
    "Answer questions about the analysis clearly, concisely, and in the same language "
    "the user writes in. Base your answers strictly on the provided analysis context."
)

_DEFAULT_MODEL = "gemini-1.5-flash"


class ChatService:
    """Manages a stateful multi-turn chat session about the latest analysis.

    Uses LangChain's ``ChatGoogleGenerativeAI`` with an in-memory message
    history. Each time ``initialize_with_analysis()`` is called, the history
    is reset and primed with the new analysis context.

    Conversation history is kept in-process (suitable for local deployment).
    """

    def __init__(self, api_key: str, model_name: str = _DEFAULT_MODEL) -> None:
        self._llm = ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=api_key,
        )
        self._history: list[SystemMessage | HumanMessage | AIMessage] = []

    def initialize_with_analysis(self, result: AnalysisResult) -> None:
        """Reset the conversation and inject the analysis as initial context.

        The history is seeded with a system prompt, an initial user message
        containing the full analysis, and a short AI acknowledgment.
        This ensures the model stays grounded in the current analysis.
        """
        context = self._build_context_message(result)
        self._history = [
            SystemMessage(content=_SYSTEM_INSTRUCTION),
            HumanMessage(content=context),
            AIMessage(
                content=(
                    "I have reviewed the analysis. I'm ready to answer your questions "
                    "about the market impact of this Trump post."
                )
            ),
        ]

    def send_message(self, message: str) -> str:
        """Append a user message, invoke the model, and return the reply.

        Raises:
            RuntimeError: If the chat has not been initialized with an analysis.
        """
        if not self._history:
            raise RuntimeError(
                "Chat session not initialized. "
                "Call initialize_with_analysis() before sending messages."
            )
        self._history.append(HumanMessage(content=message))
        response = self._llm.invoke(self._history)
        reply = str(response.content)
        self._history.append(AIMessage(content=reply))
        return reply

    def reset(self) -> None:
        """Clear all conversation history."""
        self._history = []

    @property
    def is_initialized(self) -> bool:
        """True if the chat has been seeded with an analysis context."""
        return len(self._history) > 0

    # ------------------------------------------------------------------ #
    # Private helpers                                                      #
    # ------------------------------------------------------------------ #

    def _build_context_message(self, result: AnalysisResult) -> str:
        positive_lines = "\n".join(
            f"  • {ca.company.symbol} — {ca.company.name} ({ca.company.sector})\n"
            f"    Price: ${ca.company.current_price:.2f} "
            f"({ca.company.price_change_pct:+.2f}%)\n"
            f"    Reason: {ca.justification}\n"
            f"    Impact score: {ca.impact_score:.2f}"
            for ca in result.positively_affected
        )
        negative_lines = "\n".join(
            f"  • {ca.company.symbol} — {ca.company.name} ({ca.company.sector})\n"
            f"    Price: ${ca.company.current_price:.2f} "
            f"({ca.company.price_change_pct:+.2f}%)\n"
            f"    Reason: {ca.justification}\n"
            f"    Impact score: {ca.impact_score:.2f}"
            for ca in result.negatively_affected
        )
        return (
            f"TRUMP POST — {result.post.created_at:%Y-%m-%d %H:%M UTC}\n"
            f'"{result.post.content}"\n\n'
            f"MARKET SUMMARY:\n{result.summary}\n\n"
            f"POSITIVELY AFFECTED COMPANIES:\n{positive_lines}\n\n"
            f"NEGATIVELY AFFECTED COMPANIES:\n{negative_lines}"
        )
