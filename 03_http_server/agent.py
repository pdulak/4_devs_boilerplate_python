import json
import sys
import os
from typing import Any

_here = os.path.dirname(os.path.abspath(__file__))
_root = os.path.dirname(_here)
sys.path.insert(0, _root)
sys.path.insert(1, _here)

from shared.llm_client import openai_client, DEFAULT_MODEL
from shared.logger import logger
from tools import TOOLS
from tool_handlers import execute_tool


def run_agent(messages: list[dict[str, Any]], model: str = DEFAULT_MODEL, max_iterations: int = 5) -> str:
    for iteration in range(1, max_iterations + 1):
        logger.debug(f"Agent iteration {iteration}/{max_iterations}")

        response = openai_client.chat.completions.create(
            model=model,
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
            return content

        if finish_reason == "tool_calls":
            tool_calls = assistant_message.tool_calls or []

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
        else:
            logger.warn(f"Unexpected finish_reason: {finish_reason}")
            break

    return "I was unable to complete the request. Please try again."
