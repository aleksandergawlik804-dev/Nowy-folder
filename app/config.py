import os

from dotenv import load_dotenv


load_dotenv()


PROJECT_ID = os.getenv("PROJECT_ID")
LOCATION = os.getenv("LOCATION", "europe-central2")
MODEL_NAME = os.getenv("MODEL_NAME", "gemini-1.5-flash-001")


def validate_config() -> None:
    if not PROJECT_ID:
        raise RuntimeError("Brak PROJECT_ID w .env / zmiennych środowiskowych.")

