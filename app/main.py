import os

from dotenv import load_dotenv
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic_ai import UnexpectedModelBehavior
from starlette.middleware.sessions import SessionMiddleware

from app.ai import generate_questions

load_dotenv()

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key=os.environ["SESSION_SECRET"])

templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    history = request.session.get("history", [])
    return templates.TemplateResponse(
        request, "index.html", {"history": history}
    )


@app.post("/generate", response_class=HTMLResponse)
async def generate(request: Request, job_title: str = Form(...)):
    try:
        stripped = job_title.strip()
        questions = await generate_questions(stripped)

        history = request.session.get("history", [])
        history = [h for h in history if h["job_title"].lower() != stripped.lower()]
        history.insert(0, {"job_title": stripped, "questions": questions})
        request.session["history"] = history[:10]

        return templates.TemplateResponse(
            request,
            "partials/results.html",
            {
                "job_title": stripped,
                "questions": questions,
                "history": history,
            },
        )
    except ValueError as e:
        return templates.TemplateResponse(
            request,
            "partials/error.html",
            {"error": str(e)},
        )
    except UnexpectedModelBehavior as e:
        print (f"Model did not return expected output for job title '{job_title}': {e}")
        return templates.TemplateResponse(
            request,
            "partials/error.html",
            {"error": str(e)},
        )
    except Exception as e:
        print (f"Error generating questions for job title '{job_title}': {e}")
        return templates.TemplateResponse(
            request,
            "partials/error.html",
            {"error": "Something went wrong. Please try again."},
        )
