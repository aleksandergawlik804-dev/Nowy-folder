from datetime import datetime
from typing import Any, Dict

from .base import Action
from .registry import registry


class GetCurrentTime(Action):
    name = "get_current_time"
    description = "Zwraca aktualny czas serwera w ISO 8601."

    def run(self, params: Dict[str, Any]) -> Any:
        return {"now": datetime.utcnow().isoformat() + "Z"}


class EchoText(Action):
    name = "echo_text"
    description = "Zwraca przekazany tekst bez zmian."

    def run(self, params: Dict[str, Any]) -> Any:
        text = params.get("text", "")
        return {"echo": text}


def register_all_actions() -> None:
    registry.register(GetCurrentTime)
    registry.register(EchoText)


# Automatyczna rejestracja przy imporcie modułu.
register_all_actions()

