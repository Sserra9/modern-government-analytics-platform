# ingestion/validation.py

from typing import Dict, Any


def validate_api_response(response: Dict[str, Any]) -> None:
    """
    Ensures API response contains expected top-level structure.
    Raises Exception if invalid.
    """
    if "results" not in response:
        raise ValueError("API response missing 'results' key.")

    if not isinstance(response["results"], list):
        raise ValueError("'results' must be a list.")


def valid_record_structure(record: Any) -> bool:
    """
    Ensure the record is a dict and not empty.
    """
    if not isinstance(record, dict):
        return False
    if not record:  # empty dict
        return False
    return True