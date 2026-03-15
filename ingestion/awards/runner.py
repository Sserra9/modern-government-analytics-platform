import logging
import json, hashlib
from datetime import datetime
from typing import Dict, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
from ingestion.awards.config import LOG_LEVEL, MAX_PAGES, MAX_CONCURRENT_YEARS, PROJECT_ID, BIGQUERY_BATCH_SIZE, FISCAL_YEARS, PAGE_LIMIT, DATASET_RAW, TABLE_RAW_CONTRACTS, TABLE_DEAD_LETTER, FULL_URL
from ingestion.awards.utils import setup_logger, generate_batch_id, get_current_timestamp
from ingestion.awards.payload import build_awards_payload as build
from ingestion.awards.api_client import make_request_with_retries
from ingestion.awards.validation import validate_api_response, valid_record_structure
from ingestion.awards.bigquery_loader import create_checkpoint, get_checkpoint, update_checkpoint, load_awards, start_batch, complete_batch


"""
Main ingestion driver for USAspending contract award data.

This module:
    • Loads a dynamically built API payload for each fiscal year
    • Loops through paginated API responses
    • Lightly validates API responses and individual records
    • Adds metadata including batch ID and ingestion timestamp
    • Loads data into BigQuery
    • Logs progress and errors for each batch
"""

# Initialize logging and bigquery client
logger = logging.getLogger(__name__)

def ingest_fiscal_year(fiscal_year: int) -> None:
    """
    Ingest contract award datat for a specific fiscal year.
    Fetches datat from the USAspending API, validates it, adds metadata, and writes to BigQuery.
    """
    logger.info(f"Starting ingestion for fiscal year {fiscal_year}")
    
    # Generate a unique batch ID for this ingestion run, which will be used to track all records ingested in this batch through the use of a batch log in BigQuery. 
    batch_id = generate_batch_id()
    logger.info(f"Generated batch ID: {batch_id}")
    
    # Initialize pagination parameters and checkpoint and build initial payload
    checkpoint_page = get_checkpoint(batch_id)
    page_number = checkpoint_page + 1 if checkpoint_page else 1
    payload = build(fiscal_year, page=page_number)
    if checkpoint_page:
        logger.info(f"Resuming batch {batch_id} from page {page_number}")
    else:
        logger.info(f"Starting new batch {batch_id} for fiscal year {fiscal_year}")
        create_checkpoint(batch_id, fiscal_year)

    
    # Keep track of total records ingested for batch logging purposes
    total_records = 0
    
    # Buffers to hold rows of data across multiple pages before writing to BigQuery. This allows us to batch writes for better performance, while also ensuring we don't lose data if a single page has issues. 
    # We can adjust the buffer size or flush more frequently if needed based on memory constraints and API response sizes.
    valid_buffer = []
    dead_letter_buffer = []
        
    #* Start Batch Log in BigQuery
    start_batch(batch_id, payload)

    
    # Loop through paginated API responses until no more records are returned or Max Pages limit is reached
    while True:
        if MAX_PAGES and page_number > MAX_PAGES:
            logger.info(f"Reached MAX_PAGES ({MAX_PAGES}) for fiscal year {fiscal_year}. Stopping pagination.")
            break    
        
        logger.info(f"Making API request for fiscal year {fiscal_year}, page {page_number}")
        
        response = make_request_with_retries(
            method="POST",
            url=FULL_URL,
            headers={"Content-Type": "application/json"},
            payload=payload
        )
        
        # Lists to hold valid records and dead records
        valid_records = []
        dead_letter_records = []

        # Validate API response
        response_data = response.json()
        validate_api_response(response_data)

        records = response_data.get("results", [])
        if not records:
            logger.info(f"No more records found for fiscal year {fiscal_year} at page {page_number}. Ending pagination.")
            break

        for record in records:
            try:
                # Ensure record is a dict
                if not valid_record_structure(record):
                    logger.warning(f"Record not a dict. Attempting to parse JSON string: {record}")
                    record = json.loads(record)

                # Extract award_id if it exists, fallback to hash of the payload
                award_id = record.get("Award ID")
                if not award_id:
                    # Generate deterministic hash based on JSON string
                    payload_str = json.dumps(record, sort_keys=True)
                    award_id = hashlib.md5(payload_str.encode("utf-8")).hexdigest()
                    logger.info(f"No Award ID found, generated hash as fallback: {award_id}")

                # Format ingestion timestamp for BigQuery. BigQuery expects timestamps in the format "YYYY-MM-DD HH:MM:SS". 
                ingestion_ts = get_current_timestamp()

                # Append valid record for BigQuery
                valid_records.append({
                    "batch_id": batch_id,
                    "award_id": award_id,
                    "response_payload": json.dumps(record),
                    "fiscal_year": fiscal_year,
                    "page_number": page_number,
                    "ingestion_timestamp": ingestion_ts 
                })

            except Exception as e:
                # Record goes to dead letter table instead of skipping it or erroring.
                logger.error(f"Failed to process record: {record}. Error: {e}")
                dead_letter_records.append({
                    "batch_id": batch_id,
                    "raw_payload": json.dumps(record) if valid_record_structure(record) else str(record),
                    "error_type": type(e).__name__,
                    "error_message": str(e),
                    "fiscal_year": fiscal_year,
                    "page_number": page_number,
                    "ingestion_timestamp": ingestion_ts, 
                })

        total_records += len(valid_records)
        logger.info(f"Ingested {len(valid_records)} valid records, {len(dead_letter_records)} dead letter records for fiscal year {fiscal_year}, page {page_number}. Total so far: {total_records}")

        # Add page results to buffers
        valid_buffer.extend(valid_records)
        dead_letter_buffer.extend(dead_letter_records)
        
        # Flush valid buffer if threshold reached
        if len(valid_buffer) >= BIGQUERY_BATCH_SIZE:
            try:
                load_awards(
                    f"{PROJECT_ID}.{DATASET_RAW}.{TABLE_RAW_CONTRACTS}",
                    valid_buffer
                )
                valid_buffer = []  # Clear buffer after successful load
            except Exception as e:
                logger.error(
                    f"Failed to load valid records into BigQuery for fiscal year {fiscal_year}, page {page_number}: {e}"
                )
                complete_batch(batch_id, total_records, "FAILED")
                raise
            
        # Flush dead letter buffer if threshold reached
        if len(dead_letter_buffer) >= BIGQUERY_BATCH_SIZE:
            try:
                load_awards(
                    f"{PROJECT_ID}.{DATASET_RAW}.{TABLE_DEAD_LETTER}",
                    dead_letter_buffer
                )
                dead_letter_buffer = []  # Clear buffer after successful load
            except Exception as e:
                logger.error(
                    f"Failed to load dead letter records into BigQuery for fiscal year {fiscal_year}, page {page_number}: {e}"
                )
                complete_batch(batch_id, total_records, "FAILED")
                # we generally don't want dead-letter failures to crash the whole
                # pipeline, but we fold it into the overall exception handling
                raise


        # # Write valid records to BigQuery (skip if nothing to send)
        # if valid_records:
        #     try:
        #         load_awards(
        #             f"{PROJECT_ID}.{DATASET_RAW}.{TABLE_RAW_CONTRACTS}",
        #             valid_records
        #         )
        #     except Exception as e:
        #         logger.error(
        #             f"Failed to load valid records into BigQuery for fiscal year {fiscal_year}, page {page_number}: {e}"
        #         )
        #         complete_batch(batch_id, total_records, "FAILED")
        #         raise

        # # Write dead letter records to BigQuery
        # if dead_letter_records:
        #     try:
        #         load_awards(
        #             f"{PROJECT_ID}.{DATASET_RAW}.{TABLE_DEAD_LETTER}",
        #             dead_letter_records
        #         )
        #     except Exception as e:
        #         logger.error(
        #             f"Failed to load dead letter records into BigQuery for fiscal year {fiscal_year}, page {page_number}: {e}"
        #         )
        #         complete_batch(batch_id, total_records, "FAILED")
        #         # we generally don't want dead-letter failures to crash the whole
        #         # pipeline, but we fold it into the overall exception handling
        #         raise
            
        update_checkpoint(batch_id, page_number)  #Checkpoint after each page to allow resuming from last successful page in case of failure      
            
        # Check if we have reached the last page based on the API's pagination logic
        if len(records) < PAGE_LIMIT:
            logger.info(f"Reached last page of results for fiscal year {fiscal_year}. Ending pagination.")
            break
        
        # Prepare payload for next page and increment the counter
        page_number += 1
        payload["page"] = page_number
    
    # Final flush for remaining rows
    if valid_buffer:
        load_awards(
            f"{PROJECT_ID}.{DATASET_RAW}.{TABLE_RAW_CONTRACTS}",
            valid_buffer
        )

    if dead_letter_buffer:
        load_awards(
            f"{PROJECT_ID}.{DATASET_RAW}.{TABLE_DEAD_LETTER}",
            dead_letter_buffer
        )

    #* Complete batch log in BigQuery with final record count and status
    complete_batch(batch_id, total_records, "SUCCESS")


    
# def run_ingestion(years: list[int]):
#     for fy in years:
#         logger.info(f"Processing fiscal year: {fy}")
#         ingest_fiscal_year(fy)

def run_ingestion(years: list[int], max_workers: int = MAX_CONCURRENT_YEARS):

    logger.info(f"Starting parallel ingestion with {max_workers} workers")

    with ThreadPoolExecutor(max_workers=max_workers) as executor:

        futures = {
            executor.submit(ingest_fiscal_year, fy): fy
            for fy in years
        }

        for future in as_completed(futures):

            fiscal_year = futures[future]

            try:
                future.result()
                logger.info(f"Fiscal year {fiscal_year} completed successfully")

            except Exception as e:
                logger.error(f"Fiscal year {fiscal_year} failed: {e}")



def main(): 
    setup_logger(LOG_LEVEL)   
    logger.info("Starting raw data ingestion pipeline.")
    run_ingestion(FISCAL_YEARS)
    logger.info("Completed raw data ingestion pipeline.")


# Prevents accidental execution of the main function when this module is imported elsewhere, ensuring that the ingestion process only runs when explicitly intended.
if __name__ == "__main__":
    main()
