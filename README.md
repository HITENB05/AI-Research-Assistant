# AI Research Assistant

A beginner-friendly sequential multi-agent research assistant built with Python, FastAPI, Pydantic and SQLite. It starts in **offline mock mode**, so the application can be explored without a hosted AI API key. An optional Gemini provider is kept behind a separate configuration path for users who are eligible to use that service.

The pipeline has four specialist roles:

1. **Researcher** — collects research notes. In mock mode, it returns clearly labelled demonstration notes; a configured live provider can perform real search-grounded research.
2. **Analyst** — extracts findings, relationships and caveats.
3. **Writer** — creates an audience-aware Markdown report.
4. **Reviewer** — checks the draft and improves clarity.

> **Important:** The default mock provider does not browse the web, call an LLM or verify facts. Its output is sample content for learning the software architecture. Do not present mock reports as real research.

## Requirements

- macOS, Windows or Linux
- Python 3.11 or newer (Python 3.12 is recommended)
- VS Code or another editor

No Gemini API key is needed for the default offline mode.

## Setup on macOS

Open Terminal and move into the folder you extracted:

```bash
cd ai-research-assistant
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e ".[dev]"
```

Create the local environment file:

```bash
cp .env.example .env
```

The default setting is:

```dotenv
AI_PROVIDER=mock
```

You can run the project without adding any API key.

## Run the application

Start the browser app:

```bash
uvicorn research_assistant.api:app --app-dir src --reload
```

Open <http://127.0.0.1:8000>.

Enter a research topic, audience and depth. The four agent stages run sequentially and create a demonstration report. The report is saved as a Markdown file in `reports/` and as a row in `data/research.db`.

The interactive API documentation is available at <http://127.0.0.1:8000/docs>.

## Run tests

```bash
pytest -q
```

Tests use temporary local databases and the mock provider. They do not require an API key or make external network requests.

## Switches and configuration

- `AI_PROVIDER=mock` — default, local demonstration mode.
- `AI_PROVIDER=gemini` — optional hosted provider. This requires eligibility to use the service, a valid API key, a model available to that account, and installation of the optional SDK.

The optional Gemini package can be installed with:

```bash
pip install -e ".[gemini]"
```

Do not try to bypass age or account eligibility restrictions. Keep API keys private and never commit `.env`.

## Project structure

```text
ai-research-assistant/
├── src/research_assistant/
│   ├── agents/
│   │   ├── researcher.py
│   │   ├── analyst.py
│   │   ├── writer.py
│   │   └── reviewer.py
│   ├── api.py              # FastAPI routes
│   ├── cli.py              # Terminal interface
│   ├── config.py           # Environment configuration
│   ├── models.py           # Pydantic request/report models
│   ├── pipeline.py         # Runs the agents in order
│   ├── providers.py        # Offline mock and optional Gemini providers
│   └── storage.py          # SQLite persistence
├── static/index.html       # Browser UI
├── tests/                  # Automated tests
├── reports/                # Generated Markdown reports (local)
├── .env.example
├── .gitignore
├── pyproject.toml
└── requirements.txt
```

## How the agents work

This is a **sequential pipeline**, not five autonomous agents freely chatting:

```text
Topic
  ↓
Researcher
  ↓ research notes
Analyst
  ↓ structured insights and caveats
Writer
  ↓ Markdown draft
Reviewer
  ↓ corrected report
SQLite + reports/*.md
```

In offline mode, the mock provider returns sample text for each role so you can learn the data flow, API routes, validation, persistence and tests. The mock output is deliberately labelled and has no live citations.

## Suggested learning tasks

1. Read `models.py` and understand Pydantic validation.
2. Trace how `api.py` passes a request into `pipeline.py`.
3. Read each agent class and modify its prompt.
4. Add a `FactCheckerAgent` and tests for it.
5. Add a `language` field to `ResearchRequest`.
6. Add a download route for Markdown reports.
7. Add report filtering and pagination to the SQLite history endpoint.
8. Add PDF text extraction as an optional source input.
9. Add a new provider interface and test it with a fake implementation.

## Security and quality notes

- `.env`, database files and generated reports are excluded by `.gitignore`.
- Never commit API keys or confidential documents.
- Treat AI output as a draft, not verified truth.
- Verify real sources independently before relying on any research.
- This learning MVP does not include authentication, multi-user access or production deployment hardening.

## Learning references

- [Python tutorial](https://docs.python.org/3/tutorial/)
- [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/)
- [Pydantic documentation](https://docs.pydantic.dev/latest/)
- [Python sqlite3 documentation](https://docs.python.org/3/library/sqlite3.html)
- [pytest documentation](https://docs.pytest.org/en/stable/)
