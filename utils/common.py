import json
import pandas as pd
from typing import Any, Optional


def read_json_from_file(filename: str):
    """Reads JSON data from a file and returns it as a Python object."""
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON: {e}")
    return None


def read_jsonl_from_file(filename: str):
    """Reads a JSONL file and returns a list of JSON objects."""
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            docs = []
            for line in file:
                if line.strip():  # Skip empty lines
                    obj = json.loads(line)
                    docs.append(obj)
            return docs
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
    except json.JSONDecodeError as e:
        print(f"Error decoding JSONL: {e}")
    return []


def read_excel_from_file(filepath: str) -> Optional[pd.DataFrame]:
    """Reads an Excel file into a Pandas DataFrame and strips whitespace from row and column labels."""
    try:
        df = pd.read_excel(filepath, index_col=0)
        df.index = df.index.str.strip()
        df.columns = df.columns.str.strip()
        return df
    except FileNotFoundError:
        print(f"Error: File '{filepath}' not found.")
    except Exception as e:
        print(f"Error reading Excel file: {e}")
    return None


def safe_int(value: Any) -> int:
    try:
        return int(value)
    except (ValueError, TypeError):
        return 0


def normalize_name(name: str) -> str:
    return name.strip().lower()
