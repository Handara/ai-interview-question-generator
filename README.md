# AI Interview Question Generator

A web app that accepts a job title and uses Google Gemini to generate 3 thoughtful, role-specific interview questions.

## Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI + Jinja2 |
| AI | PydanticAI + Google Gemini (`gemini-3.1-flash-lite`) |
| Frontend | HTMX · Tailwind CSS · Alpine.js (all via CDN) |
| Session | Starlette `SessionMiddleware` (cookie-based, no database) |

## Features

- Generates 3 tailored interview questions per job title
- Validates input — rejects gibberish and unrecognised titles
- Cards animate in sequentially on arrival
- Recent searches saved in session and shown as clickable pills
- History updates via HTMX out-of-band swap (no page reload)
- Loading spinner on the Generate button for both form submissions and history pill clicks

## Project Structure

```
app/
  ai.py                  # PydanticAI agent and generate_questions()
  main.py                # FastAPI routes (GET / and POST /generate)
  templates/
    index.html           # Main page
    partials/
      results.html       # Question cards + OOB history update
      error.html         # Error card
.env.example             # Environment variable template
pyproject.toml
```

## Setup

**Requirements:** Python 3.14+, [Poetry](https://python-poetry.org/)

### 1. Install dependencies

```bash
poetry install
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in:

```env
GOOGLE_API_KEY=your-google-api-key-here
SESSION_SECRET=a-long-random-secret-string
```

Get a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

Generate a secure session secret:
```bash
openssl rand -hex 32
```

### 3. Run the development server

```bash
fastapi dev app/main.py
```

Open [http://localhost:8000](http://localhost:8000).

## How It Works

1. User submits a job title via the form
2. HTMX POSTs to `/generate` and shows a loading spinner
3. FastAPI calls the PydanticAI agent, which returns a structured `InterviewQuestions` object
4. The agent first validates whether the input is a real job title (`is_valid` flag) — invalid input returns an error card
5. On success, 3 question cards are swapped into the page with a staggered fade-up animation
6. The history pill list is updated simultaneously via HTMX out-of-band swap
