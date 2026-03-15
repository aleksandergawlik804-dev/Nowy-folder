import os

from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from google.cloud import aiplatform


load_dotenv()  # wczytanie zmiennych z pliku .env (jeśli istnieje)

PROJECT_ID = os.getenv("PROJECT_ID")
LOCATION = os.getenv("LOCATION", "europe-central2")
MODEL_NAME = os.getenv("MODEL_NAME", "gemini-1.5-flash-001")

app = FastAPI(title="LLM API na GCP (Vertex AI Gemini)")


class ChatRequest(BaseModel):
    prompt: str


def get_model() -> aiplatform.GenerativeModel:
    """
    Tworzy obiekt modelu Gemini w Vertex AI.
    Zakłada, że uwierzytelnianie odbywa się przez GOOGLE_APPLICATION_CREDENTIALS lub konto lokalne gcloud.
    """
    aiplatform.init(project=PROJECT_ID, location=LOCATION)
    return aiplatform.GenerativeModel(MODEL_NAME)


@app.post("/chat")
async def chat(req: ChatRequest):
    """
    Endpoint przyjmujący prompt i zwracający odpowiedź modelu LLM.
    """
    model = get_model()
    response = model.generate_content(req.prompt)

    text = ""
    if getattr(response, "candidates", None):
        parts = response.candidates[0].content.parts or []
        text = "".join(
            getattr(p, "text", "") for p in parts if hasattr(p, "text")
        )

    return {"answer": text}


@app.get("/health")
async def health():
    """
    Prosty endpoint zdrowotny do sprawdzenia, czy serwer działa.
    """
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
