import os
import json

from openai import OpenAI
from openai.types.chat.chat_completion_message_tool_call import Function as ToolFunction
from openai.types.chat import (
    ChatCompletionUserMessageParam,
    ChatCompletionAssistantMessageParam,
    ChatCompletionSystemMessageParam,
    ChatCompletionMessageParam
)

from product_recommender.tools_interface import tools, invoke_tool_handler


# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
openai_model = "gpt-4-0613"


# Ask the agent a question and optionally use tools
def process_user_request(user_input: str):
    messages: list[ChatCompletionMessageParam] = [
        {"role": "system", "content": "You are a helpful product recommendation assistant."},
        {"role": "user", "content": user_input}
    ]

    # Step 1: Ask the model what function (tool) to call
    response = client.chat.completions.create(
        model=openai_model,
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    message = response.choices[0].message

    if message.tool_calls:
        results = []
        try:
            for tool_call in message.tool_calls:
                tool_func = tool_call.function
                tool_args = json.loads(tool_func.arguments)
                result = invoke_tool_handler(ToolFunction(name=tool_func.name, arguments=json.dumps(tool_args)))
                results.append(result)
        except Exception as e:
            return {
                "error": f"Tool execution failed: {str(e)}"
            }

        # Step 2: Summarize results with LLM
        summary_prompt: list[
            ChatCompletionSystemMessageParam |
            ChatCompletionUserMessageParam |
            ChatCompletionAssistantMessageParam
        ] = [
            {"role": "system", "content": "You are a helpful assistant summarizing product recommendation results in natural language."},
            {"role": "user", "content": f"The user asked: {user_input}"},
            {
                "role": "assistant",
                "content": f"Raw results:\n```json\n{json.dumps(results, indent=2)}\n```"
            },
            {"role": "user", "content": "Can you summarize this in a helpful way for the user?"}
        ]

        try:
            summary_response = client.chat.completions.create(
                model=openai_model,
                messages=summary_prompt
            )
            summary_text = summary_response.choices[0].message.content
        except Exception as e:
            summary_text = f"Summary failed: {str(e)}"

        return {
            "summary": summary_text,
            "raw_results": results
        }

    # If no tool was called, just return the assistant's message
    return {
        "summary": message.content,
        "raw_results": None
    }


if __name__ == "__main__":
    response = process_user_request("What the 5 worst selling games?")
    #response = process_user_request("I want to buy a game for my nephew, at Store A, who is 5 years old. We loved Super Mario Odyssey, but I cannot buy a game from this family as he already has all Super Mario games.")
    print(json.dumps(response, indent=2))
    print("\nSummary:\n")
    print(response["summary"])

    print("\nRaw Results:\n")
    print(json.dumps(response["raw_results"], indent=2))
