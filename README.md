# Insta Reels Blog Backend

This repository contains a minimal FastAPI backend project for processing Instagram/Reels (or other video) URLs, extracting audio, generating blog content with Gemini AI, and storing entries in a SQLite database. The structure follows a simple MVC pattern.

## Project Structure
```
backend/
  app/
    __init__.py
    main.py
    config.py
    database.py
    models.py
    schemas.py
    crud.py
    services.py
    deps.py
    routers/
      reels.py
requirements.txt
README.md
```

## Getting Started
1. **Install dependencies**
   ```bash
   python -m pip install -r requirements.txt
   ```

2. **Configure environment variables**
   Create a `.env` file at project root with:
   ```env
   DATABASE_URL=sqlite:///./app.db
   GEMINI_API_KEY=your_gemini_api_key
   CORS_ORIGINS=http://localhost:3000
   ```

3. **Run the application**
   ```bash
   uvicorn backend.app.main:app --reload
   ```

   The API will be available at `http://127.0.0.1:8000`.

4. **Endpoints**
   - `GET /api/` - health check message
   - `POST /api/process` - process a URL, generate blog, and save
   - `GET /api/blogs` - list saved blogs

## Connecting a React Frontend
- Configure CORS origin(s) in `.env` to match your frontend (e.g., `http://localhost:3000`).
- Make fetch/axios requests to the API endpoints above.

## Production Tips
- Use environment variables for configuration (`DATABASE_URL`, `GEMINI_API_KEY`, etc.).
- Run with a production server such as `uvicorn` behind `gunicorn` or `nginx`.
- Add structured logging and error handling.
- For migrations, integrate [Alembic](https://alembic.sqlalchemy.org/) instead of calling `Base.metadata.create_all`.
- Store API keys securely (e.g., vaults, managed secret stores), do not commit to source.
- Restrict CORS to your frontend domains only.
- Use a real database (PostgreSQL, MySQL) in non-development environments.

## Notes
This scaffolding provides minimal working logic. You'll likely extend `services.py` with actual transcription and blog generation logic, and add authentication/authorization as required.
