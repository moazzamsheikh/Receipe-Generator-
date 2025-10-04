# Recipe Generator (ai-agent)

A small FastAPI + Pydantic app that calls an AI text model to generate recipes from a list of ingredients. It includes a minimal single-page frontend (served from `/`) that posts ingredient input to the backend and displays the structured recipe.

This repository currently implements Google Gemini support via `google.generativeai` (if available) and a simple frontend under `app/static/`.

## Features

- FastAPI backend with a `POST /get_receipe/` endpoint that accepts:
  - `list_of_ingredients: list[str]`
  - `cuisine: str`
- Simple single-page UI at `/` to enter ingredients and view results.
- Optional `.env` loading for API keys (`GOOGLE_API_KEY`) via `python-dotenv` (if installed).

## Quickstart (local)

Prerequisites:
- Python 3.10+
- (Optional) `git` to clone and push to GitHub

1. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install runtime packages (recommended)

```bash
pip install fastapi uvicorn pydantic
# Optional (for Google Gemini calls):
pip install "google-generative-ai" python-dotenv
```

3. Configure environment

- Copy the example `.env` and set your API key(s):

```bash
cp .env.example .env
# then edit .env and add your GOOGLE_API_KEY
```

Note: `.env` is gitignored. You can also export `GOOGLE_API_KEY` in your shell instead.

4. Run the app

From the `app/` directory:

```bash
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/ to use the frontend.

## Demo runner

A small demo script `app/demo_gemini.py` exists to run a simple generate call from the command line. It will fail with a helpful message if no `GOOGLE_API_KEY` is configured.

## How the frontend works

- The UI sends a JSON POST to `/get_receipe/` in the shape `{ "list_of_ingredients": ["..."], "cuisine": "..." }`.
- The backend responds with:
  - `recipe` (string name),
  - `time` (string estimate),
  - `procedure` (string with steps).
