import sys
import os

_here = os.path.dirname(os.path.abspath(__file__))
_root = os.path.dirname(_here)
sys.path.insert(0, _root)
sys.path.insert(1, _here)

from dotenv import load_dotenv
load_dotenv(os.path.join(_root, ".env"))

from shared.llm_client import instructor_client, DEFAULT_MODEL
from shared.logger import logger
from shared.session_logger import Session, create_session
from models import Person


SAMPLE_TEXT = (
    "Alice is a 30-year-old software engineer who specializes in Python and machine learning. "
    "She has been working in the industry for 8 years and recently became proficient in Rust. "
    "She also enjoys teaching and has contributed to several open-source projects."
)


def load_prompt(template_path: str, substitutions: dict[str, str]) -> str:
    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()
    for key, value in substitutions.items():
        template = template.replace(f"{{{{{key}}}}}", value)
    return template


def extract_person(prompt: str, session: Session) -> Person:
    messages = [{"role": "user", "content": prompt}]
    session.add_message({"role": "user", "content": prompt})

    logger.llm(f"Extracting person from text using {DEFAULT_MODEL}...")

    person = instructor_client.chat.completions.create(
        model=DEFAULT_MODEL,
        response_model=Person,
        messages=messages,
    )

    logger.llm(f"Response: {person.model_dump_json()}")
    session.add_message({"role": "assistant", "content": person.model_dump_json()})
    return person


def main() -> None:
    session = create_session("01_structured_output", DEFAULT_MODEL)

    prompts_dir = os.path.join(_here, "prompts")
    prompt = load_prompt(
        os.path.join(prompts_dir, "extract.txt"),
        {"TEXT": SAMPLE_TEXT},
    )

    logger.info("Starting structured output example")

    person = extract_person(prompt, session)

    logger.success(f"Extracted person: {person.name}, age {person.age}")
    logger.info(f"Skills: {', '.join(person.skills)}")
    logger.info(f"Summary: {person.summary}")
    logger.debug(f"Full model: {person.model_dump_json(indent=2)}")


if __name__ == "__main__":
    main()
