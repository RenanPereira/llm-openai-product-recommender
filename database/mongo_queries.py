from pymongo import MongoClient
from collections import Counter
import os

from utils.common import normalize_name


MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["product_db"]
collection = db["products"]


def get_products_bought_with(product_name: str, number_of_items: int, frequency: str):
    if frequency not in ("commonly", "rarely"):
        raise ValueError("Frequency must be 'commonly' or 'rarely'")
    
    norm_name = normalize_name(product_name)
    product = collection.find_one({"normalized_name": norm_name})
    if not product:
        return []

    sold_with = product.get("sold_with", [])
    if frequency=="commonly":
        sold_with.sort(key=lambda x: x["times_bought_together"], reverse=True)
    else:
        sold_with.sort(key=lambda x: x["times_bought_together"])

    return sold_with[:number_of_items]


def get_products_by_category_sorted(category: str, top_n: int, sort_order: str):
    if sort_order not in ("best", "worst"):
        raise ValueError("sort_order must be 'best' or 'worst'")
    
    if sort_order=="best":
        sort_direction = -1
    else:
        sort_direction = 1

    products = collection.find(
        {"category_group": {"$regex": category, "$options": "i"}}, # case insensitive match
        {"_id": 0}
    ).sort("times_sold", sort_direction).limit(top_n)

    return list(products)


def get_product_by_name(product_name: str):
    norm_name = normalize_name(product_name)
    product = collection.find_one({"normalized_name": norm_name}, {"_id": 0})

    return product


def get_solo_sales(product_name: str):
    norm_name = normalize_name(product_name)
    product = collection.find_one({"normalized_name": norm_name})
    if not product:
        return 0
    
    return product.get("sold_alone", 0)


def get_best_or_worst_sellers(limit: int, sort_order: str):
    if sort_order not in ("best", "worst"):
        raise ValueError("sort_order must be 'best' or 'worst'")
    
    if sort_order=="best":
        sort_direction = -1
    else:
        sort_direction = 1
    
    products = collection.find({}, {"_id": 0}).sort("times_sold", sort_direction).limit(limit)

    return list(products)


def get_games_for_age_sorted(direction: str, age: int, top_n: int, sort_order: str):
    if direction not in ("above", "below"):
        raise ValueError("Direction must be 'above' or 'below'")
    if sort_order not in ("best", "worst"):
        raise ValueError("sort_order must be 'best' or 'worst'")

    if sort_order=="best":
        sort_direction = -1
    else:
        sort_direction = 1
    
    operator = "$gte" if direction == "above" else "$lte"

    query = {
        "category_group": "Games",
        "min_age": {operator: age}
    }

    products = collection.find(query, {"_id": 0}).sort("times_sold", sort_direction).limit(top_n)

    return list(products)


def get_most_common_copurchases_with_any_product(top_n: int):
    cursor = collection.find({"sold_with": {"$exists": True}}, {"sold_with": 1})
    counter = Counter()

    for doc in cursor:
        for pair in doc.get("sold_with", []):
            counter[pair["product_id"]] += pair["times_bought_together"]

    most_common_ids = []
    for product_id, _ in counter.most_common(top_n):
        most_common_ids.append(product_id)

    products = list(collection.find({"product_id": {"$in": most_common_ids}}, {"_id": 0}))
    sorted_products = sorted(products, key=lambda p: counter.get(p["product_id"], 0), reverse=True)

    return sorted_products


def get_game_type_by_name(product_name: str):
    norm_name = normalize_name(product_name)

    product = collection.find_one(
        {"name": {"$regex": norm_name, "$options": "i"}},
        {"_id": 0, "name": 1, "category": 1, "type": 1}
    )
    if not product:
        return {"error": f"Product '{norm_name}' not found."}

    if product.get("category") != "Game":
        return {"error": f"Product '{product_name}' is not a game."}

    game_type = product.get("type")
    if not game_type:
        return {"error": f"Type information not available for '{product_name}'."}

    return {"name": product["name"], "type": game_type}


def get_games_by_type_sorted(game_type: str, top_n: int, sort_order: str):
    if sort_order not in ("best", "worst"):
        raise ValueError("sort_order must be 'best' or 'worst'")
    
    if sort_order=="best":
        sort_direction = -1
    else:
        sort_direction = 1

    query = {
        "category": "Game",
        "type": {"$regex": f"^{game_type}$", "$options": "i"}  # case insensitive match
    }

    products = collection.find(query, {"_id": 0}).sort("times_sold", sort_direction).limit(top_n)
    return list(products)
