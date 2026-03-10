import os
import instructor
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "openai/gpt-4o-mini")

_api_key = os.getenv("OPENROUTER_API_KEY", "")

openai_client = OpenAI(
    api_key=_api_key,
    base_url="https://openrouter.ai/api/v1",
    default_headers={
        "HTTP-Referer": "https://github.com/aidevs4",
        "X-Title": "AI Devs 4 Python Boilerplate",
    },
)

instructor_client = instructor.from_openai(openai_client)
