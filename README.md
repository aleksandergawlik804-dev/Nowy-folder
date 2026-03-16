## gcp_llm – backoffice agent z Vertex AI (Google Gen AI SDK + Google ADK)

Prosty backend w Pythonie do obsługi LLM (Gemini) na **Vertex AI**, z możliwością wykonywania **akcji agentowych** (backoffice – bez frontendu), zbudowany na **Google Gen AI SDK (`google-genai`)** oraz **Agent Development Kit (Google ADK, `google-adk`)**.

---

## Architektura (wysoki poziom)

Reprezentacja tekstowa:

```text
               +-------------------------+
               |      Klient HTTP       |
               | (curl, worker, cron)   |
               +-----------+-------------+
                           |
                           v
                 +---------+----------+
                 |      FastAPI      |
                 |   app/api.py      |
                 +---------+---------+
                           |
                           v
                 +---------+----------+
                 |   Agent (ADK)     |
                 |    app/agent.py   |
                 +----+---------+----+
                      |         |
          chat()      |         | run_action()
                      |         |
                      v         v
          +----------------+   +-------------------------+
          |  LlmClient     |   |  ADK Tools (funkcje)    |
          | app/llm_       |   | app/actions/example_*.py|
          | client.py      |   |  - get_current_time_tool|
          +--------+-------+   |  - echo_text_tool       |
                   |           +-----------+-------------+
        google-genai (Vertex AI)          |
                   |                      v
                   |          +-----------------------------+
                   v          |  Vertex AI (Gemini)        |
        +----------------+    |  PROJECT_ID / LOCATION     |
        | Google Gen AI  |    +-----------------------------+
        | SDK (google-   |
        | genai)         |
        +----------------+
```

Schemat w Mermaid:

```mermaid
flowchart TD
    subgraph Client["Backoffice / Klient HTTP"]
        CURL["curl / worker / cron"]
    end

    subgraph API["FastAPI (app/api.py)"]
        Health["GET /health"]
        ChatEP["POST /chat"]
        ActionsList["GET /actions"]
        ActionsRun["POST /actions/run"]
    end

    subgraph AgentLayer["Agent (app/agent.py)"]
        ADKAgent["ADK LlmAgent\n(gcp_llm_backoffice_agent)"]
        Adapter["Adapter do FastAPI\n(chat / run_action / list_actions)"]
    end

    subgraph Tools["ADK Tools (app/actions/example_actions.py)"]
        GetTime["get_current_time_tool()"]
        EchoText["echo_text_tool(text)"]
    end

    subgraph LLM["LLM Client (app/llm_client.py)"]
        GenaiClient["genai.Client(vertexai=True,\nproject, location, api_version=v1)"]
    end

    subgraph Vertex["Vertex AI (Gemini)"]
        Gemini["Model: MODEL_NAME\nnp. gemini-2.5-flash"]
    end

    CURL --> API
    ChatEP --> Adapter
    ActionsList --> Adapter
    ActionsRun --> Adapter

    Adapter --> ADKAgent
    ADKAgent -->|używa tools| Tools
    ADKAgent -->|zapytania LLM| GenaiClient
    GenaiClient --> Gemini
```

---

## Kluczowe moduły

- **`app/api.py`**: definicja API (FastAPI)
  - `GET /health` – healthcheck
  - `POST /chat` – rozmowa z modelem (LLM)
  - `GET /actions` – lista zarejestrowanych akcji
  - `POST /actions/run` – wykonanie akcji z parametrami
- **`app/agent.py`**: adapter agenta ADK (`LlmAgent`) do istniejącego API FastAPI.
- **`app/llm_client.py`**: klient LLM z użyciem **`google-genai`** skonfigurowanym pod **Vertex AI** (możesz go dalej używać w innych miejscach):
  - `genai.Client(vertexai=True, project=PROJECT_ID, location=LOCATION, ...)`
- **`app/actions/*`**:
  - `example_actions.py` – narzędzia ADK (`get_current_time_tool`, `echo_text_tool`) – podpinane jako `tools` do agenta ADK.
- **`app/config.py`**: odczyt i walidacja konfiguracji z `.env`.
- **`main.py`**: punkt wejścia – uruchamia `uvicorn` z `app.api:app`.

---

## Konfiguracja (Vertex AI + Google Gen AI SDK)

1. Skopiuj `.env.example` do `.env` i uzupełnij:

```text
PROJECT_ID=<id-projektu-gcp>
LOCATION=europe-central2         # albo inny region z Vertex AI
MODEL_NAME=gemini-2.5-flash      # lub inny wspierany model
```

2. Skonfiguruj uwierzytelnianie GCP:
   - utwórz Service Account z uprawnieniami do Vertex AI,
   - pobierz klucz JSON i ustaw zmienną środowiskową (PowerShell):

```powershell
$env:GOOGLE_APPLICATION_CREDENTIALS="C:\sciezka\do\klucza.json"
```

3. Zainstaluj i używaj **Google Gen AI SDK** (następca generative modułów w `google-cloud-aiplatform`, zgodnie z [Vertex AI SDK migration guide](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/deprecations/genai-vertexai-sdk)):
   - zależność jest już dodana w `requirements.txt` jako `google-genai`,
   - w kodzie wykorzystywany jest klient:

   ```python
   from google import genai
   from google.genai.types import HttpOptions

   client = genai.Client(
       vertexai=True,
       project=PROJECT_ID,
       location=LOCATION,
       http_options=HttpOptions(api_version="v1"),
   )
   ```

---

## Uruchomienie serwera

Instalacja zależności:

```powershell
pip install -r requirements.txt
```

Start backendu:

```powershell
python main.py
```

Serwer będzie dostępny pod `http://127.0.0.1:8000`.

---

## Przykładowe wywołania

- **Healthcheck**

```powershell
curl http://127.0.0.1:8000/health
```

- **Chat z LLM**

```powershell
curl -X POST "http://127.0.0.1:8000/chat" `
  -H "Content-Type: application/json" `
  -d "{""prompt"": ""Napisz krótkie podsumowanie projektu gcp_llm""}"
```

- **Lista akcji**

```powershell
curl http://127.0.0.1:8000/actions
```

- **Wykonanie akcji `get_current_time`**

```powershell
curl -X POST "http://127.0.0.1:8000/actions/run" `
  -H "Content-Type: application/json" `
  -d "{""action_name"": ""get_current_time"", ""params"": {}}"
```

---

## Rozszerzanie – własne akcje agentowe

1. Dodaj nową klasę w `app/actions/<twoj_plik>.py`, dziedzicząc po `Action`.
2. Zarejestruj ją w funkcji `register_all_actions()` w tym samym module.
3. Po restarcie serwera pojawi się w `GET /actions` i będzie możliwa do wywołania przez `POST /actions/run`.

