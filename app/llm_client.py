from typing import Any, Dict

from google import genai
from google.genai.types import HttpOptions

from .config import LOCATION, MODEL_NAME, PROJECT_ID, validate_config


class LlmClient:
    """
    Wrapper na Gemini z użyciem nowego SDK `google-genai`,
    kierowanego na backend Vertex AI (project + location).
    """

    def __init__(self) -> None:
        validate_config()
        self._client = genai.Client(
            vertexai=True,
            project=PROJECT_ID,
            location=LOCATION,
            http_options=HttpOptions(api_version="v1"),
        )

    def generate_text(self, prompt: str, **kwargs: Any) -> str:
        response = self._client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            **kwargs,
        )
        return response.text or ""

    def structured_call(self, prompt: str, tools: Dict[str, Any] | None = None) -> str:
        """
        Miejsce na późniejsze rozszerzenie o tool-calling z google-genai.
        """
        extra: Dict[str, Any] = {}
        if tools is not None:
            extra["config"] = {"tools": tools}
        return self.generate_text(prompt, **extra)

