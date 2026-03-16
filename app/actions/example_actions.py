from datetime import datetime


def get_current_time_tool() -> dict:
    """
    Narzędzie ADK: zwraca aktualny czas serwera w ISO 8601.
    """
    return {"now": datetime.utcnow().isoformat() + "Z"}


def echo_text_tool(text: str) -> dict:
    """
    Narzędzie ADK: zwraca przekazany tekst.
    """
    return {"echo": text}

