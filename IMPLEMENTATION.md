# Project Implementation Details

This document records the full architecture, unique features, structure, requirements, and use cases for the Insta Reels Blog project. It is meant to provide later developers (or yourself) with a clear roadmap of how the system works and why certain design decisions were made.

---

## Overview

The system consists of two main components:

1. **Streamlit prototype (main.py)** – an initial demo application that downloads audio from Instagram reels, transcribes it with Gemini, and generates a blog post. Used for experimentation and development.
2. **FastAPI backend (`backend/app`)** – a production-ready service exposing an HTTP API and a Telegram bot interface. Handles downloading, transcription, blog generation, storage, and user interaction.

Both components share core logic (via `services.py`) and depend on external services: `yt-dlp` for media, and Google Gemini API for AI transcription/content.

---

## Folder Structure

```
insta/                   # project root
  main.py                # original Streamlit demo
  README.md              # high-level instructions
  IMPLEMENTATION.md      # this document
  requirements.txt       # Python dependencies
  backend/               # FastAPI backend
    app/
      __init__.py
      main.py            # FastAPI entrypoint
      config.py          # pydantic settings
      database.py        # SQLAlchemy setup
      models.py          # ORM models
      schemas.py         # Pydantic schemas
      crud.py            # DB helper functions
      services.py        # core processing logic (download/transcribe/generate)
      deps.py            # dependency utilities (db session)
      telegram.py        # Telegram bot implementation
      routers/
        reels.py         # API router for processing and listing blogs
```

---

## Requirements

Listed in `requirements.txt`:

- `fastapi`, `uvicorn[standard]` – web framework
- `sqlalchemy` – ORM
- `pydantic` – data validation
- `python-dotenv` – environment variable loader
- `yt-dlp` – media downloader
- `google-genai` – Gemini API client
- `python-telegram-bot` – Telegram integration

The Streamlit frontend required `streamlit` and additional libraries; those are installed in the demo environment.

Environment variables (via `.env` file):

```
DATABASE_URL=sqlite:///./app.db
GEMINI_API_KEY=<your key>
TELEGRAM_TOKEN=<bot token>
CORS_ORIGINS=http://localhost:3000
```

---

## Data Model

`Blog` model (SQLAlchemy) contains:

- `id` (PK)
- `title` (string)
- `content` (text)
- `tags` (JSON array)
- `category` (string)
- `url` (string, unique) – source reel URL
- `created_at` (timestamp)

Pydantic schemas mirror the model (`BlogBase`, `BlogCreate`, `BlogResponse`).

---

## Core Services and Workflow

All processing logic lives in `backend/app/services.py`:

1. `download_audio(url, output_path)`: uses yt-dlp to fetch audio.
2. `extract_metadata(url)`: retrieves basic metadata (uploader, description, etc.). Placeholder stub.
3. `transcribe_audio(path)`: uploads audio to Gemini for transcription (stub).
4. `generate_blog_post(transcript, metadata)`: calls Gemini to create blog text (stub).
5. `process_url(url)`: orchestrates the above and returns a blog dict.

The Streamlit app originally implemented similar functions; they were adapted for reuse.

---

## API Endpoints (`routers/reels.py`)

- `POST /api/process` – accepts form/query parameter `url`, calls `services.process_url`, stores result in DB using `crud.create_blog`, returns saved blog.
- `GET /api/blogs` – returns array of saved blogs with pagination parameters `skip` and `limit`.

Dependencies: database session injected via `deps.get_db`.

---

## Telegram Bot (`telegram.py`)

Features:

- `/start` command message.
- Message handler for plain text containing URL triggers `handle_link`.
- After processing, bot sends a markdown preview of the blog truncated to 1000 characters with inline keyboard:
  - **Approve**: saves blog to DB
  - **Edit**: enters conversation state allowing the user to send corrected JSON; after editing user can approve.
- Uses `python-telegram-bot`'s `ApplicationBuilder` and `ConversationHandler` states.

Settings read from config; token placed into `.env`.

---

## Streamlit Demo (`main.py`)

This file remains as a quick proof-of-concept. It offers a UI with:

- URL input
- Metadata extraction (via yt-dlp)
- Audio download and playback
- Transcription and blog generation using Gemini with deterministic prompt
- Display of generated blog

Key functions reused by backend services.

---

## Production Considerations

- **Database migrations**: Use Alembic for evolving schema.
- **Deployment**: run with uvicorn/gunicorn behind a reverse proxy; enable HTTPS.
- **Background tasks**: consider Celery/RQ for heavy audio processing.
- **Security**: sanitize URLs, rate limit, secure tokens, restrict CORS.
- **Logging & Monitoring**: structured logs, Sentry/Prometheus.
- **Scaling**: switch to PostgreSQL/MySQL and use connection pooling.
- **Frontend**: React app calling the API endpoints, handling CORS.

---

## Unique Features and Use Cases

- **Consistent Gemini output**: deterministic prompting with validation and retry logic ensures reliable JSON responses.
- **Metadata extraction**: enrich the user interface with reel/Uploader data.
- **Telegram integration**: allows users to submit Instagram URLs via chat, preview output, edit and approve before storage.
- **Configurable**: environment-driven settings make the system portable.

---

## How to Extend

- Implement full transcription/generation logic in `services.py` using the code from `main.py`.
- Add authentication/authorization in API and bot.
- Build a React frontend under `frontend/` to consume the backend.
- Add tests for each module and CI pipeline.


---

This document should serve as a single reference point for understanding and maintaining the project going forward.