from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_ai import Agent
from pydantic_ai.models.google import GoogleModelSettings

load_dotenv()


class InterviewQuestions(BaseModel):
    is_valid: bool = Field(
        description="True if the input is a real, recognisable job title. False if it is gibberish, random text, or not a job title."
    )
    questions: list[str] = Field(
        default_factory=list,
        description="Exactly 3 interview questions when is_valid is True, empty list when is_valid is False.",
    )


agent = Agent(
    "google:gemini-3.1-flash-lite",
    output_type=InterviewQuestions,
    model_settings=GoogleModelSettings(temperature=0.7),
    instructions=(
        "You are an expert technical interviewer with years of experience hiring across many industries. "
        "First, decide whether the input is a real, recognisable job title (is_valid). "
        "If it is not (e.g. gibberish, random characters, or clearly not a job title), set is_valid=False and return an empty questions list. "
        "If it is valid, set is_valid=True and generate exactly 3 thoughtful, open-ended interview questions that: "
        "1) Probe the candidate's depth of experience and technical knowledge specific to the role. "
        "2) Assess problem-solving ability and critical thinking. "
        "3) Evaluate soft skills, communication, or cultural fit. "
        "Each question must be specific to the role — not generic. Do not number the questions."
    ),
)


async def generate_questions(job_title: str) -> list[str]:
    result = await agent.run(f"Job title: {job_title}")
    if not result.output.is_valid:
        raise ValueError(f'"{job_title}" doesn\'t appear to be a recognised job title. Please try again.')
    return result.output.questions
