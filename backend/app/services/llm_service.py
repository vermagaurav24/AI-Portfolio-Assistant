import os
import json

from dotenv import load_dotenv
from groq import Groq

from app.prompts.system_prompt import SYSTEM_PROMPT
from app.models.chat import AIResponse, QuestionAnalysis
from app.prompts.analysis_prompt import ANALYSIS_PROMPT
from app.prompts.tool_schemas import TOOLS
from app.services.portfolio_tools import execute_tool
from app.prompts.system_prompt import STREAM_SYSTEM_PROMPT
from app.services.database import save_conversation_history


load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise RuntimeError("GROQ_API_KEY is missing from .env file")

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

client = Groq(api_key=api_key)


def analyze_question(user_message: str, history: list | None = None) -> QuestionAnalysis:

    messages = [
        {
            "role": "system",
            "content": ANALYSIS_PROMPT
        }
    ]

    if history:
        for message in history:
            messages.append({
                "role": message.role,
                "content": message.content
            })

    messages.append({
        "role": "user",
        "content": user_message
    })

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0,
        response_format={"type": "json_object"}
    )

    raw_response = response.choices[0].message.content

    return QuestionAnalysis.model_validate(
        json.loads(raw_response)
    )


def generate_response(
    user_message: str,
    portfolio_context: str,
    history: list | None = None
) -> AIResponse:

    messages = [
        {
            "role": "system",
            "content": f"""
{SYSTEM_PROMPT}

RELEVANT PORTFOLIO INFORMATION:

{portfolio_context}

Return the response using the required JSON structure.
"""
        }
    ]

    if history:
        for message in history:
            messages.append({
                "role": message.role,
                "content": message.content
            })

    messages.append({
        "role": "user",
        "content": user_message
    })

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.2,
        response_format={
            "type": "json_object"
        }
    )

    raw_response = response.choices[0].message.content

    parsed_response = json.loads(raw_response)

    return AIResponse.model_validate(parsed_response)





def generate_response_with_tools(
    user_message: str,
    portfolio,
    history: list | None = None
) -> AIResponse:

    # Stage 1: Prepare messages for tool calling
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    if history:
        for message in history:
            messages.append({
                "role": (
                    message["role"]
                    if isinstance(message, dict)
                    else message.role
                ),
                "content": (
                    message["content"]
                    if isinstance(message, dict)
                    else message.content
                )
            })

    messages.append({
        "role": "user",
        "content": user_message
    })

    # Store the results returned by portfolio tools
    retrieved_data = []

    # Stage 2: Ask Groq to select and call tools
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
        temperature=0.2
    )

    max_tool_rounds = 3

    for _ in range(max_tool_rounds):

        assistant_message = response.choices[0].message
        tool_calls = assistant_message.tool_calls

        if not tool_calls:
            break

        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        for tool_call in tool_calls:

            tool_name = tool_call.function.name

            try:
                arguments = json.loads(
                    tool_call.function.arguments
                )

                if not isinstance(arguments, dict) or arguments:
                    raise ValueError("Invalid tool arguments")

                tool_result = execute_tool(
                    tool_name,
                    portfolio
                )

                tool_content = json.dumps(
                    tool_result,
                    ensure_ascii=False
                )

                retrieved_data.append({
                    "tool": tool_name,
                    "data": tool_result
                })

            except (ValueError, TypeError) as error:
                tool_content = json.dumps({
                    "error": str(error)
                })

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": tool_name,
                "content": tool_content
            })

        # Continue tool-calling conversation
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0.2
        )

    else:
        if response.choices[0].message.tool_calls:
            raise RuntimeError(
                "Maximum tool-call rounds exceeded"
            )

    # Stage 3: Prepare a completely separate final-answer request
    final_messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT + """

            Now generate the final answer.

            Do not call tools.
            Do not generate tool calls.
            Use only the retrieved portfolio data and conversation
            context to answer.

            Return ONLY valid JSON with these exact fields:
            {
                "answer": "Your answer",
                "suggested_questions": [],
                "category": "skills",
                "found_in_portfolio": true
            }

            Allowed category values:
            profile, skills, projects, experience, education, general

            If the requested information was not found,
            set found_in_portfolio to false.
            """
        }
    ]

    if history:
        for message in history:
            final_messages.append({
                "role": (
                    message["role"]
                    if isinstance(message, dict)
                    else message.role
                ),
                "content": (
                    message["content"]
                    if isinstance(message, dict)
                    else message.content
                )
            })

    final_messages.append({
        "role": "user",
        "content": user_message
    })

    final_messages.append({
        "role": "user",
        "content": "Retrieved portfolio data: " + json.dumps(
            retrieved_data,
            ensure_ascii=False
        )
    })

    # Stage 4: Generate JSON without enabling tools
    final_response = client.chat.completions.create(
        model=MODEL,
        messages=final_messages,
        response_format={"type": "json_object"},
        temperature=0.2
    )

    # Stage 5: Validate the final JSON
    final_answer = final_response.choices[0].message.content

    parsed_answer = json.loads(final_answer)

    return AIResponse.model_validate(parsed_answer)


def stream_response(user_message: str, portfolio, history: list | None = None,
    user_id: str | None = None):
    portfolio_data = portfolio.model_dump_json(indent=2)

    messages = [
        {"role": "system", "content": STREAM_SYSTEM_PROMPT},
        {
            "role": "system",
            "content": f"Portfolio information:\n{portfolio_data}"
        }
    ]

    if history:
        for message in history:
            messages.append({
                "role": (
                    message["role"]
                    if isinstance(message, dict)
                    else message.role
                ),
                "content": (
                    message["content"]
                    if isinstance(message, dict)
                    else message.content
                )
            })

    messages.append({
        "role": "user",
        "content": user_message
    })

    full_response = ""

    try:
        stream = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.2,
            stream=True
        )

        for chunk in stream:
            content = chunk.choices[0].delta.content

            if content:
                full_response += content

                yield f"data: {json.dumps({'token': content}, ensure_ascii=False)}\n\n"

        if user_id:
            updated_history = [
                *[
                    {
                        "role": message["role"],
                        "content": message["content"]
                    }
                    if isinstance(message, dict)
                    else message.model_dump()
                    for message in (history or [])
                ],
                {"role": "user", "content": user_message},
                {"role": "assistant", "content": full_response}
            ]

            save_conversation_history(
                user_id,
                updated_history[-10:]
            )

        yield 'data: {"done": true}\n\n'

    except Exception:
        yield 'data: {"error": "Unable to generate response."}\n\n'




# def generate_response(
#     user_message: str,
#     portfolio_context: str,
#     history: list | None = None
# ) -> AIResponse:

#     messages = [
#         {
#             "role": "system",
#             "content": f"""
# {SYSTEM_PROMPT}

# PORTFOLIO INFORMATION:

# {portfolio_context}
# """
#         }
#     ]

#     if history:
#         for message in history:
#             messages.append({
#                 "role": message.role,
#                 "content": message.content
#             })

#     messages.append({
#         "role": "user",
#         "content": user_message
#     })

#     response = client.chat.completions.create(
#         model=MODEL,
#         messages=messages,
#         temperature=0.2,
#         response_format={
#             "type": "json_object"
#         }
#     )

#     raw_response = response.choices[0].message.content
#     parsed_response = json.loads(raw_response)

#     validated_response = AIResponse.model_validate(
#         parsed_response
#     )

#     return validated_response
