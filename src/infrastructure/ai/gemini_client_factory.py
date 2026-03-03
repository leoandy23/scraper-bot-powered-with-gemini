from google import genai

_DEFAULT_MODEL = "gemini-2.0-flash"


class GeminiClientFactory:
    """Factory that creates and holds a configured ``google.genai.Client``.

    Centralizes API key configuration and model selection.
    The API key is injected at construction time, keeping infrastructure
    decoupled from environment-loading concerns (SOLID-D).

    Example::

        factory = GeminiClientFactory(api_key="...", model_name="gemini-2.0-flash")
        client = factory.client
        response = client.models.generate_content(model=factory.model_name, contents="Hello")
    """

    def __init__(self, api_key: str, model_name: str = _DEFAULT_MODEL) -> None:
        self._model_name = model_name
        self._client = genai.Client(api_key=api_key)

    @property
    def client(self) -> genai.Client:
        """The configured Gemini client."""
        return self._client

    @property
    def model_name(self) -> str:
        """The model identifier to use for generation calls."""
        return self._model_name
