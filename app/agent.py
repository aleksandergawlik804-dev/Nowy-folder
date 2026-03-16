from typing import Any, Dict, List

from google.adk.agents.llm_agent import Agent as LlmAgent

from .actions.example_actions import echo_text_tool, get_current_time_tool
from .config import MODEL_NAME
from .llm_client import LlmClient


class Agent:
    """
    Adapter wokół ADK `LlmAgent`, tak aby nadal
    pasował do obecnego API FastAPI.
    """

    def __init__(self) -> None:
        self._llm_client = LlmClient()

        tools: List[Any] = [get_current_time_tool, echo_text_tool]

        # LlmAgent będzie korzystał z Google Gen AI SDK pod spodem
        self._agent = LlmAgent(
            model=MODEL_NAME,
            name="gcp_llm_backoffice_agent",
            description="Backoffice agent wykonujący akcje i obsługujący zapytania LLM.",
            instruction=(
                "Jesteś agentem backoffice. Używaj dostępnych narzędzi do wykonywania akcji "
                "systemowych, a w innych przypadkach odpowiadaj tekstowo."
            ),
            tools=tools,
        )

    def run_action(self, name: str, params: Dict[str, Any]) -> Any:
        """
        Zachowujemy istniejące API /actions/run jako prosty adapter:
        bezpośrednio używamy funkcji narzędziowej zamiast zlecać wybór agentowi.
        """
        if name == "get_current_time":
            return get_current_time_tool(**params)
        if name == "echo_text":
            return echo_text_tool(**params)
        raise ValueError(f"Nieznana akcja: {name}")

    def list_actions(self) -> Any:
        return [
            {
                "name": "get_current_time",
                "description": "Zwraca aktualny czas serwera w ISO 8601.",
            },
            {
                "name": "echo_text",
                "description": "Zwraca przekazany tekst bez zmian.",
            },
        ]

    def chat(self, prompt: str) -> str:
        """
        Wykorzystuje ADK `LlmAgent` do odpowiedzi na zapytanie.
        """
        # ADK używa domyślnego klienta modelu (Gemini / Vertex AI) skonfigurowanego
        # przez zmienne środowiskowe i Google Gen AI SDK.
        response = self._agent.run(prompt)
        return response.text or ""

