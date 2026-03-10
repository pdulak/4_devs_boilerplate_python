import sys
import os
import json

_here = os.path.dirname(os.path.abspath(__file__))
_root = os.path.dirname(_here)
sys.path.insert(0, _root)
sys.path.insert(1, _here)

from dotenv import load_dotenv
load_dotenv(os.path.join(_root, ".env"))

from typing import Any

from shared.llm_client import openai_client, DEFAULT_MODEL
from shared.logger import logger
from shared.session_logger import Session, create_session
from tools import TOOLS
from tool_handlers import execute_tool

MAX_ITERATIONS = 10
USER_QUERY = "What time is it now, and what's the weather like in Warsaw? Also, what is 2 to the power of 10?"


def load_prompt(template_path: str) -> str:
    with open(template_path, "r", encoding="utf-8") as f:
        return f.read()


def run_agent(messages: list[dict[str, Any]], session: Session) -> str:
    for iteration in range(1, MAX_ITERATIONS + 1):
        logger.info(f"Agent iteration {iteration}/{MAX_ITERATIONS}")

        response = openai_client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )

        choice = response.choices[0]
        finish_reason = choice.finish_reason
        assistant_message = choice.message

        logger.llm(f"finish_reason={finish_reason}")

        if finish_reason == "stop":
            content = assistant_message.content or ""
            logger.llm(f"Response: {content}")
            session.add_message({"role": "assistant", "content": content})
            return content

        if finish_reason == "tool_calls":
            tool_calls = assistant_message.tool_calls or []

            # Append assistant message with tool calls to history
            messages.append({
                "role": "assistant",
                "content": assistant_message.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": tc.type,
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                    }
                    for tc in tool_calls
                ],
            })

            for tc in tool_calls:
                name = tc.function.name
                args = json.loads(tc.function.arguments or "{}")
                logger.tool(f"Calling {name}({args})")

                result = execute_tool(name, args)
                logger.tool(f"Result: {result}")

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result,
                })
                session.add_message({"role": "tool", "content": f"{name}: {result}"})

        else:
            logger.warn(f"Unexpected finish_reason: {finish_reason}")
            break

    return "Agent reached maximum iterations without a final answer."


def main() -> None:
    session = create_session("02_function_calling", DEFAULT_MODEL)

    prompts_dir = os.path.join(_here, "prompts")
    system_prompt = load_prompt(os.path.join(prompts_dir, "system.txt"))

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": USER_QUERY},
    ]

    session.add_message({"role": "system", "content": system_prompt})
    session.add_message({"role": "user", "content": USER_QUERY})

    logger.info(f"User: {USER_QUERY}")

    answer = run_agent(messages, session)

    logger.success("Agent finished")
    logger.info(f"Answer: {answer}")


if __name__ == "__main__":
    main()
