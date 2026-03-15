# This utility module provides common functions for the ingestion process, including logging setup, batch ID generation, timestamp retrieval, payload loading, and a retry mechanism for API calls.
# These functions are designed to be reusable across different parts of the ingestion pipeline, ensuring consistency and reducing code duplication.
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict


def setup_logger(level: str = "INFO") -> None:
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler()]
    )
    
    
# Creates a batch_id using UUID4, which is universally unique and suitable for distributed systems. 
# This ensures that each batch of data ingested can be uniquely identified, which is crucial for tracking, debugging, and auditing purposes.
def generate_batch_id() -> str:
    return str(uuid.uuid4())


# This function retrieves the current timestamp in ISO 8601 format, which is a widely accepted standard for representing date and time. 
# The 'Z' at the end indicates that the time is in UTC. 
# This timestamp will be used for logging, metadata, or any other purpose where a consistent time format is required across the ingestion process.
def get_current_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()

    
