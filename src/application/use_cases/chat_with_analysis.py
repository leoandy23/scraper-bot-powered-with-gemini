from src.application.services.chat_service import ChatService
from src.domain.entities.analysis_result import AnalysisResult


class ChatWithAnalysisUseCase:
    """Handles a single user message within the current analysis context.

    Delegates to ``ChatService`` for LLM communication and memory management.
    The presentation layer should call ``set_context()`` whenever a new
    analysis is available before starting a conversation.
    """

    def __init__(self, chat_service: ChatService) -> None:
        self._chat = chat_service

    def set_context(self, result: AnalysisResult) -> None:
        """Initialize (or reset) the chat with a new analysis as context.

        Args:
            result: The latest AnalysisResult to anchor the conversation to.
        """
        self._chat.initialize_with_analysis(result)

    def execute(self, message: str) -> str:
        """Process a user message and return the assistant's reply.

        Args:
            message: The user's question or statement.

        Returns:
            The assistant's response as a plain string.

        Raises:
            RuntimeError: If ``set_context()`` has not been called yet.
        """
        return self._chat.send_message(message)

    def reset(self) -> None:
        """Clear the conversation history."""
        self._chat.reset()

    @property
    def is_ready(self) -> bool:
        """True if the chat has been initialized with an analysis context."""
        return self._chat.is_initialized
