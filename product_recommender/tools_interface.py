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
            "description": "Get a list of products that are either commonly or rarely bought together with a specified product.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "The name of the main product for which to find associated products bought together."
                        },
                    "number_of_items": {
                        "type": "integer",
                        "description": "The number of products to retrieve that are bought together with the given product."
                        },
                    "frequency": {
                        "type": "string",
                        "enum": ["commonly", "rarely"],
                        "description": "Determines whether to retrieve products commonly or rarely bought together with the specified product."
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
            "description": "Retrieve a list of the best- or worst-selling products within a specified category.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "A keyword used to match against product categories (case-insensitive)."
                    },
                    "top_n": {
                        "type": "integer",
                        "description": "The number of top results to return based on sales performance."
                    },
                    "sort_order": {
                        "type": "string",
                        "enum": ["best", "worst"],
                        "description": "'best' returns the most-sold products, while 'worst' returns the least-sold products in the category."
                    }
                },
                "required": ["category", "top_n", "sort_order"]
            }
        }
    ),
    ChatCompletionToolParam(
        type="function",
        function={
            "name": "get_best_or_worst_sellers",
            "description": "Retrieve the best- or worst-selling products across all categories.",
            "parameters": {
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "The number of products to return, sorted by total units sold."
                    },
                    "sort_order": {
                        "type": "string",
                        "enum": ["best", "worst"],
                        "description": "'best' returns the highest-selling products; 'worst' returns the lowest-selling products."
                    }
                },
                "required": ["limit", "sort_order"]
            }
        }
    ),
    ChatCompletionToolParam(
        type="function",
        function={
            "name": "get_games_for_age_sorted",
            "description": "Retrieve the best- or worst-selling games that are appropriate for users either above or below a specified age.",
            "parameters": {
                "type": "object",
                "properties": {
                    "direction": {
                        "type": "string",
                        "enum": ["above", "below"],
                        "description": "'above' returns games suitable for users at or older than the given age; 'below' returns games suitable for users at or younger than the age."
                    },
                    "age": {
                        "type": "integer",
                        "description": "The reference age to use for filtering game appropriateness based on minimum age requirements."
                    },
                    "top_n": {
                        "type": "integer",
                        "description": "The number of games to return that meet the age criteria."
                    },
                    "sort_order": {
                        "type": "string",
                        "enum": ["best", "worst"],
                        "description": "'best' returns the highest-selling games; 'worst' returns the lowest-selling games."
                    }
                },
                "required": ["direction", "age", "top_n", "sort_order"]
            }
        }
    ),
    ChatCompletionToolParam(
        type="function",
        function={
            "name": "get_most_common_copurchases_with_any_product",
            "description": "Retrieve the most commonly co-purchased products across the entire catalog, based on purchase frequency alongside other items.",
            "parameters": {
                "type": "object",
                "properties": {
                    "top_n": {
                        "type": "integer",
                        "description": "The number of top co-purchased products to return, ranked by how frequently they appear in 'bought together' data."
                    }
                },
                "required": ["top_n"]
            }
        }
    ),
    ChatCompletionToolParam(
        type="function",
        function={
            "name": "get_product_by_name",
            "description": "Retrieve detailed information about a specific product by its name.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "The name of the product to search for. Matching is case-insensitive and normalized internally."
                    }
                },
                "required": ["product_name"]
            }
        }
    ),
    ChatCompletionToolParam(
        type="function",
        function={
            "name": "get_solo_sales",
            "description": "Retrieve the number of times a specific product was sold by itself, without any other items in the transaction.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "The name of the product to query. Matching is normalized and case-insensitive."
                    }
                },
                "required": ["product_name"]
            }
        }
    ),
    ChatCompletionToolParam(
        type="function",
        function={
            "name": "get_game_type_by_name",
            "description": "Retrieve the type or genre of a product, if it is a game. Returns an error if the product is not a game or not found.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "The name of the product to look up. The name is matched case-insensitively and normalized internally."
                    }
                },
                "required": ["product_name"]
            }
        }
    ),
    ChatCompletionToolParam(
        type="function",
        function={
            "name": "get_games_by_type_sorted",
            "description": "Retrieve the best- or worst-selling games of a specified type or genre.",
            "parameters": {
                "type": "object",
                "properties": {
                    "game_type": {
                        "type": "string",
                        "description": "The genre or type of game to filter by (e.g., Adventure, Puzzle, RPG). Matching is case-insensitive."
                    },
                    "top_n": {
                        "type": "integer",
                        "description": "The number of games to return for the specified game type."
                    },
                    "sort_order": {
                        "type": "string",
                        "enum": ["best", "worst"],
                        "description": "'best' returns the highest-selling games; 'worst' returns the lowest-selling games."
                    }
                },
                "required": ["game_type", "top_n", "sort_order"]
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

    elif name == "get_best_or_worst_sellers":
        return get_best_or_worst_sellers(
            limit=arguments["limit"],
            sort_order=arguments["sort_order"]
        )

    elif name == "get_games_for_age_sorted":
        return get_games_for_age_sorted(
            direction=arguments["direction"],
            age=arguments["age"],
            top_n=arguments["top_n"],
            sort_order=arguments["sort_order"]
        )

    elif name == "get_most_common_copurchases_with_any_product":
        return get_most_common_copurchases_with_any_product(arguments["top_n"])

    elif name == "get_product_by_name":
        return get_product_by_name(arguments["product_name"])

    elif name == "get_solo_sales":
        return get_solo_sales(arguments["product_name"])
    
    elif name == "get_game_type_by_name":
        return get_game_type_by_name(arguments["product_name"])
    
    elif name == "get_games_by_type_sorted":
        return get_games_by_type_sorted(
            game_type=arguments["game_type"],
            top_n=arguments["top_n"],
            sort_order=arguments["sort_order"]
        )

    else:
        raise ValueError(f"Unknown tool called: {name}")
