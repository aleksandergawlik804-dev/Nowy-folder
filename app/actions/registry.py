from typing import Any, Dict, List, Type

from .base import Action


class ActionRegistry:
    """
    Prosty rejestr akcji agentowych.
    """

    def __init__(self) -> None:
        self._actions: Dict[str, Action] = {}

    def register(self, action_cls: Type[Action]) -> None:
        action = action_cls()
        self._actions[action.name] = action

    def list_actions(self) -> List[Dict[str, str]]:
        return [
            {"name": a.name, "description": a.description}
            for a in self._actions.values()
        ]

    def run(self, name: str, params: Dict[str, Any]) -> Any:
        if name not in self._actions:
            raise ValueError(f"Nieznana akcja: {name}")
        return self._actions[name].run(params)


registry = ActionRegistry()

