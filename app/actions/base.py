from abc import ABC, abstractmethod
from typing import Any, Dict


class Action(ABC):
    """
    Bazowa klasa akcji agentowej.
    Każda akcja dostaje parametry (słownik) i zwraca wynik (dowolny obiekt serializowalny do JSON).
    """

    name: str
    description: str

    @abstractmethod
    def run(self, params: Dict[str, Any]) -> Any:  # pragma: no cover - prosta abstrakcja
        raise NotImplementedError

