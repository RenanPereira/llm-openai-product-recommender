from openai.types.chat import ChatCompletionMessageParam, ChatCompletionToolParam
from openai.types.chat.chat_completion_message_tool_call import Function as ToolFunction
import json

from database.mongo_queries import *


# Define tools interface that the OpenAI agent can call
tools: list[ChatCompletionToolParam] = [
    ChatCompletionToolParam(
        type="function",
        function={
            "name": "recommend_bought_with",
            "description": "Get products commonly or rarely bought with a given product.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {"type": "string"},
                    "number_of_items": {"type": "integer"},
                    "frequency": {
                        "type": "string",
                        "enum": ["commonly", "rarely"]
                    }
                },
                "required": ["product_name", "number_of_items", "frequency"]
            }
        }
    ),
    ChatCompletionToolParam(
        type="function",
        function={
            "name": "recommend_products_by_category_rank",
            "description": "Get best- or worst-selling products from a given category.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Category keyword to match products against"
                    },
                    "top_n": {
                        "type": "integer",
                        "description": "Maximum number of products to return"
                    },
                    "sort_order": {
                        "type": "string",
                        "enum": ["best", "worst"],
                        "description": "'best' for most-sold products, 'worst' for least-sold"
                    }
                },
                "required": ["category", "top_n", "sort_order"]
            }
        }
    ),
    ChatCompletionToolParam(
        type="function",
        function={
            "name": "get_top_sellers",
            "description": "Get top-selling products overall.",
            "parameters": {
                "type": "object",
                "properties": {
                    "limit": {"type": "integer"}
                },
                "required": ["limit"]
            }
        }
    ),
    ChatCompletionToolParam(
        type="function",
        function={
            "name": "get_top_games_for_age",
            "description": "Get top-selling games appropriate above or below a given age.",
            "parameters": {
                "type": "object",
                "properties": {
                    "direction": {
                        "type": "string",
                        "enum": ["above", "below"]
                    },
                    "age": {"type": "integer"},
                    "top_n": {"type": "integer"}
                },
                "required": ["direction", "age", "top_n"]
            }
        }
    ),
    ChatCompletionToolParam(
        type="function",
        function={
            "name": "get_most_common_copurchases_with_any_product",
            "description": "Get most commonly co-purchased products across the catalog.",
            "parameters": {
                "type": "object",
                "properties": {
                    "top_n": {"type": "integer"}
                },
                "required": ["top_n"]
            }
        }
    ),
    ChatCompletionToolParam(
        type="function",
        function={
            "name": "find_product_by_name",
            "description": "Find details about a specific product by name.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {"type": "string"}
                },
                "required": ["product_name"]
            }
        }
    ),
    ChatCompletionToolParam(
        type="function",
        function={
            "name": "get_solo_sales",
            "description": "Get number of times a product was sold alone.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {"type": "string"}
                },
                "required": ["product_name"]
            }
        }
    ),
    ChatCompletionToolParam(
        type="function",
        function={
            "name": "get_game_type_by_name",
            "description": "Find the type (e.g. genre) of a game given its product name. Only applies if the product is a game.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {"type": "string"}
                },
                "required": ["product_name"]
            }
        }
    ),
    ChatCompletionToolParam(
        type="function",
        function={
            "name": "get_top_games_by_type",
            "description": "Get the best-selling games of a given type (e.g. Adventure, Puzzle, RPG).",
            "parameters": {
                "type": "object",
                "properties": {
                    "game_type": {"type": "string"},
                    "top_n": {"type": "integer"}
                },
                "required": ["game_type", "top_n"]
            }
        }
    ),
]


# Dispatch the call to the correct Python function
def invoke_tool_handler(tool_call: ToolFunction):
    name = tool_call.name
    arguments = json.loads(tool_call.arguments)

    if name == "recommend_bought_with":
        return get_products_bought_with(
            product_name=arguments["product_name"],
            number_of_items=arguments["number_of_items"],
            frequency=arguments["frequency"]
        )

    elif name == "recommend_products_by_category_rank":
        return get_products_by_category_sorted(
            category=arguments["category"],
            top_n=arguments["top_n"],
            sort_order=arguments["sort_order"]
        )

    elif name == "get_top_sellers":
        return get_top_sellers(arguments["limit"])

    elif name == "get_top_games_for_age":
        return get_top_games_for_age(
            direction=arguments["direction"],
            age=arguments["age"],
            top_n=arguments["top_n"]
        )

    elif name == "get_most_common_copurchases_with_any_product":
        return get_most_common_copurchases_with_any_product(arguments["top_n"])

    elif name == "find_product_by_name":
        return find_product_by_name(arguments["product_name"])

    elif name == "get_solo_sales":
        return get_solo_sales(arguments["product_name"])
    
    elif name == "get_game_type_by_name":
        return get_game_type_by_name(arguments["product_name"])
    
    elif name == "get_top_games_by_type":
        return get_top_games_by_type(
            game_type=arguments["game_type"],
            top_n=arguments["top_n"]
        )

    else:
        raise ValueError(f"Unknown tool called: {name}")
