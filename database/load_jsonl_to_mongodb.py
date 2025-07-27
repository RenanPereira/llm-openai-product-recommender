import json
from pymongo import MongoClient, ASCENDING, DESCENDING
import argparse

from utils.common import read_jsonl_from_file, read_json_from_file


def load_jsonl_to_mongodb(mongo_client_uri: str, db_name:str, collection_name: str, jsonl_path: str):
    # Try connecting to MongoDB
    try:
        client = MongoClient(mongo_client_uri)
        db = client[db_name]
        collection = db[collection_name]
    except Exception as e:
        print(f"Error connecting to MongoDB: {e}")
        return

    try:
        collection.delete_many({})
    except Exception as e:
        print(f"Error clearing collection '{collection_name}': {e}")
        return

    # Read from json list provided to list "docs"
    try:
        docs = read_jsonl_from_file(jsonl_path)
    except FileNotFoundError:
        print(f"Error: File '{jsonl_path}' not found.")
        return
    except json.JSONDecodeError as e:
        print(f"Error decoding JSONL: {e}")
        return
    except Exception as e:
        print(f"Unexpected error while reading JSONL: {e}")
        return
    
    if not docs:
        print("No documents to insert.")
        return

    result = collection.insert_many(docs)
    print(f"Inserted {len(result.inserted_ids)} documents into {db_name}.{collection_name}")


def get_order(order_str: str):
    return ASCENDING if order_str.upper() == "ASCENDING" else DESCENDING


def load_indexes_from_config(collection, index_config_path: str):
    # read index configuration file
    index_definitions = read_json_from_file(index_config_path)
    
    if index_definitions is not None:
        for index in index_definitions:
                field = index["field"]
                order = get_order(index.get("order", "ASCENDING"))
                unique = index.get("unique", False)
                collection.create_index([(field, order)], unique=unique)
    else:
        print("Failed to configuration data. Skipping creation of indexes.")
        return


def main(mongo_client_uri: str, db_name:str, collection_name: str, jsonl_path: str, index_config_path: str):
    # Load data into the mongo database
    load_jsonl_to_mongodb(mongo_client_uri, db_name, collection_name, jsonl_path)

    # Create indexes provided configuration
    client = MongoClient(mongo_client_uri)
    db = client[db_name]
    collection = db[collection_name]
    load_indexes_from_config(collection, index_config_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Load data to mongo database")
    parser.add_argument("--mongo_client_uri", required=True, help="Mongo client URI")
    parser.add_argument("--db_name", required=True, help="Name of the database")
    parser.add_argument("--collection_name", required=True, help="Name of the collection")
    parser.add_argument("--jsonl_path", required=True, help="Path to the input JSON list dataset")
    parser.add_argument("--index_config_path", required=True, help="Path to the configuration used to create the indexes")
    args = parser.parse_args()

    main(args.mongo_client_uri, args.db_name, args.collection_name, args.jsonl_path, args.index_config_path)
