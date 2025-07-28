import json
import uuid
import pandas as pd
import argparse
from typing import List, Dict, Any, Tuple

from utils.common import (
    normalize_name, 
    read_json_from_file, 
    read_excel_from_file, 
    safe_int
    )


def transform_product_data(data: Dict[str, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    all_products = []

    for group, items in data.items():
        for item in items:
            # Create unique ID
            product_id = str(uuid.uuid4())
            
            # Dynamically extract store sales
            store_sales = {}
            base_item = {}
            for key, value in item.items():
                if key.startswith("Store"):
                    store_sales[key] = safe_int(value)
                else:
                    base_item[key] = value

            # Create structured item
            structured_item = {
                "product_id": product_id,
                **base_item,
                "store_sales": store_sales,
                "category_group": group,  # original category key ('Console', 'Games', 'Accessories')
                "normalized_name": normalize_name(item["name"])
            }
            all_products.append(structured_item)

    return all_products


def parse_cooccurrence_matrix(df: pd.DataFrame) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """
    Reads and parses an Excel-based co-occurrence matrix with normalized product names.
    
    Returns:
        co_purchase_pairs: List of dicts with co-purchase relationships.
        solo_sales: Dict with normalized product names as keys and solo sale counts as values.
    """
    # Normalize headers
    df.index = df.index.map(normalize_name)
    df.columns = df.columns.map(normalize_name)

    co_purchase_pairs = []
    solo_sales = {}

    for i, row_product in enumerate(df.index):
        for j, col_product in enumerate(df.columns):
            count = df.iloc[i, j]

            if pd.isna(count) or count == 0:
                continue

            if i == j:
                solo_sales[row_product] = safe_int(count)
            elif i < j:
                co_purchase_pairs.append({
                    "product_1": row_product,
                    "product_2": col_product,
                    "times_bought_together": safe_int(count)
                })

    return co_purchase_pairs, solo_sales


def enrich_product_data(products: List[Dict[str, Any]], co_purchase_pairs: List[Dict[str, Any]], solo_sales:Dict[str, int]) -> List[Dict[str, Any]]:
    """
    Enrich structured product data with solo sales and 'sold_with' relationships.

    Parameters:
        products (list): List of structured product dictionaries.
        co_purchase_pairs (list): Co-purchase relationship records.
        solo_sales (dict): Mapping of normalized product names to solo sale counts.

    Returns:
        list: Enriched list of product dictionaries.
    """

    # Index products by normalized name
    product_by_name = {
        p["normalized_name"]: p for p in products
    }

    # Initialize 'sold_with' and 'sold_alone' fields
    for product in products:
        product["sold_with"] = []
        product["sold_alone"] = 0  # Default to 0 if no solo sale exists

    # Add solo sale counts
    for normalized_name, count in solo_sales.items():
        if normalized_name in product_by_name:
            product_by_name[normalized_name]["sold_alone"] = count

    # Add 'sold_with' (bi-directional co-purchase links)
    for pair in co_purchase_pairs:
        p1 = product_by_name.get(pair["product_1"])
        p2 = product_by_name.get(pair["product_2"])

        if p1 and p2:
            p1["sold_with"].append({
                "product_id": p2["product_id"],
                "name": p2["name"],
                "times_bought_together": pair["times_bought_together"]
            })
            p2["sold_with"].append({
                "product_id": p1["product_id"],
                "name": p1["name"],
                "times_bought_together": pair["times_bought_together"]
            })

    return products


def export_to_jsonl(products: List[Dict[str, Any]], output_path: str) -> None:
    """
    Exports a list of enriched product dictionaries to a JSONL file.

    Args:
        products (list): List of product dicts.
        output_path (str): Path to output file, e.g. 'enriched_products.jsonl'.
    """
    with open(output_path, 'w', encoding='utf-8') as f:
        for product in products:
            json_line = json.dumps(product, ensure_ascii=False)
            f.write(json_line + '\n')

    print(f"Exported {len(products)} products to {output_path}")


def main(json_input: str, excel_input:str, output_file: str)-> None:
    # Transform the data
    data_from_json = read_json_from_file(json_input)
    if data_from_json is not None:
        structured_products = transform_product_data(data_from_json)
    else:
        print("Failed to load data. Skipping transforming the product data.")
        return

    # Parse the Excel to co-occurrence matrix
    df = read_excel_from_file(excel_input)
    if df is not None:
        co_purchase_pairs, solo_sales = parse_cooccurrence_matrix(df)
    else:
        print("Failed to load data. Skipping parsing the cooccurrence matrix.")
        return

    # Join the co-purchase and solo sale info back into each product
    if data_from_json is not None and df is not None:
        enriched_products = enrich_product_data(structured_products, co_purchase_pairs, solo_sales)

        # Store enriched_products to .jsonl file
        export_to_jsonl(enriched_products, output_file)
        return


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Enrich product data with co-occurrence info")
    parser.add_argument("--json_input", required=True, help="Path to the input JSON dataset")
    parser.add_argument("--excel_input", required=True, help="Path to the Excel co-occurrence matrix")
    parser.add_argument("--output", required=True, help="Path to output JSONL file")
    args = parser.parse_args()

    main(args.json_input, args.excel_input, args.output)
