from typing import Any, Dict

from .actions.registry import registry
from .llm_client import LlmClient


class Agent:
    """
    Prosty agent backoffice:
    - może wykonywać akcje po nazwie,
    - może generować tekst przez LLM.
    """

    def __init__(self) -> None:
        self._llm = LlmClient()

    def run_action(self, name: str, params: Dict[str, Any]) -> Any:
        return registry.run(name, params)

    def list_actions(self) -> Any:
        return registry.list_actions()

    def chat(self, prompt: str) -> str:
        return self._llm.generate_text(prompt)

