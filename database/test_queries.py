from database.mongo_queries import *


if __name__ == "__main__":
    # Commonly bought with
    print("\nCommonly bought with 'Nintendo Switch':")
    for item in get_products_bought_with("Nintendo Switch", 5, 'commonly'):
        print(f"- {item['name']} (times bought together: {item['times_bought_together']})")

    # Rarely bought with
    print("\nRarely bought with 'Nintendo Switch':")
    for item in get_products_bought_with("Nintendo Switch", 5, 'rarely'):
        print(f"- {item['name']} (times bought together: {item['times_bought_together']})")

    # Top 3 best-selling games
    print("\nTop 3 best-selling Games:")
    for p in get_products_by_category_sorted("Games", 3, "best"):
        print(f"- {p['name']} ({p['times_sold']} sold)")

    # Bottom 2 worst-selling games
    print("\nBottom 2 worst-selling Games:")
    for p in get_products_by_category_sorted("Games", 2, "worst"):
        print(f"- {p['name']} ({p['times_sold']} sold)")

    # Find product by name
    print("\nProduct lookup for 'Mario Kart 8 Deluxe':")
    product = get_product_by_name("Mario Kart 8 Deluxe")
    if product:
        print(f"- Found: {product['name']} (category: {product['category_group']})")
    else:
        print("- Product not found.")

    # Solo sales count
    print("\nSolo sales for 'Nintendo Switch':")
    solo_count = get_solo_sales("Nintendo Switch")
    print(f"- Sold alone: {solo_count}")

    # Test: top best-selling games for users above age 7
    print("\nTop 5 best-selling games suitable for users above age 7:")
    best_above_7 = get_games_for_age_sorted("above", 7, 5, "best")
    for i, game in enumerate(best_above_7, start=1):
        print(f"{i}. {game['name']} (times sold: {game['times_sold']})")

    # Test: top worst-selling games for users above age 7
    print("\nTop 5 worst-selling games suitable for users above age 7:")
    worst_above_7 = get_games_for_age_sorted("above", 7, 5, "worst")
    for i, game in enumerate(worst_above_7, start=1):
        print(f"{i}. {game['name']} (times sold: {game['times_sold']})")

    # Test: top best-selling games for users below age 7
    print("\nTop 5 best-selling games suitable for users below age 7:")
    best_below_7 = get_games_for_age_sorted("below", 7, 5, "best")
    for i, game in enumerate(best_below_7, start=1):
        print(f"{i}. {game['name']} (times sold: {game['times_sold']})")

    # Test: top worst-selling games for users below age 7
    print("\nTop 5 worst-selling games suitable for users below age 7:")
    worst_below_7 = get_games_for_age_sorted("below", 7, 5, "worst")
    for i, game in enumerate(worst_below_7, start=1):
        print(f"{i}. {game['name']} (times sold: {game['times_sold']})")

    # Most Commonly Co-Purchased Products
    print("\nMost commonly co-purchased products with any other product:")
    for product in get_most_common_copurchases_with_any_product(10):
        print(f"- {product['name']} (product_id: {product['product_id']})")

    # Game Type Lookup
    print("\nGetting game type for 'Zelda: Tears of the Kingdom':")
    result = get_game_type_by_name("Zelda: Tears of the Kingdom")
    print(f"'{result['name']}' is a '{result['type']}' game.")

    # Test for best-selling games
    print("\nTop 3 best-selling Adventure games:")
    top_adventure_games = get_games_by_type_sorted("Adventure", 3, "best")
    for index, game in enumerate(top_adventure_games, start=1):
        print(f"{index}. {game['name']} — {game['times_sold']} copies sold")

    # Test for worst-selling games
    print("\nTop 3 worst-selling Puzzle games:")
    worst_puzzle_games = get_games_by_type_sorted("Adventure", 3, "worst")
    for index, game in enumerate(worst_puzzle_games, start=1):
        print(f"{index}. {game['name']} — {game['times_sold']} copies sold")

    # Test: Best-selling products
    print("\nTop 5 best-selling products:")
    top_products = get_best_or_worst_sellers(5, "best")
    for i, product in enumerate(top_products, start=1):
        print(f"{i}. {product['name']} — {product['times_sold']} sold")

    # Test: Worst-selling products
    print("\nTop 5 worst-selling products:")
    worst_products = get_best_or_worst_sellers(5, "worst")
    for i, product in enumerate(worst_products, start=1):
        print(f"{i}. {product['name']} — {product['times_sold']} sold")
