# Todo API - Project Rules

## Stack

- Python 3.10+
- FastAPI for the web framework
- Uvicorn as the ASGI server
- Pydantic for data validation (comes with FastAPI)

## Code Style

- All functions must have type hints on inputs AND return types
- Keep route handlers thin — business logic goes in separate functions if it grows
- Use Pydantic models for request/response shapes, not raw dicts
- HTTP status codes must be explicit (don't rely on defaults)
- All API endpoints must validate input using Pydantic models — never accept raw dicts

## Response Format

Every endpoint must return a consistent JSON envelope:

- Success: `{"success": true, "data": <payload>}`
- Error: `{"success": false, "error": "<description>"}`

No exceptions. Do not use FastAPI's default `HTTPException` detail format.

## Project Structure

```text
cloudeTest/
├── CLAUDE.md
├── requirements.txt
├── main.py
└── app/
    ├── __init__.py
    ├── models.py      # Pydantic schemas
    └── routes.py      # API route handlers
```

## Conventions

- IDs are integers, auto-incremented
- All endpoints return JSON
- No database — in-memory list only
