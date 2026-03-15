import logging
import json
from typing import Dict, Any, List, Optional
from ingestion.awards.config import PROJECT_ID, DATASET_RAW, TABLE_BATCH_LOG, API_URL, API_ENDPOINT
from ingestion.awards.utils import get_current_timestamp

logger = logging.getLogger(__name__)

# Delay the import of google.cloud.bigquery until runtime so the module can be
# imported even if the dependency isn't installed (e.g., during unit tests).
try:
    from google.cloud import bigquery  # type: ignore
except ImportError:  # pragma: no cover - environment dependent
    bigquery = None  # type: ignore

_bq_client: Optional[Any] = None


def _get_client() -> Any:
    global _bq_client
    if _bq_client is None:
        if bigquery is None:
            raise RuntimeError(
                "BigQuery client library not available. "
                "Install google-cloud-bigquery to use this module."
            )
        _bq_client = bigquery.Client(project=PROJECT_ID)
    return _bq_client


from google.cloud import bigquery

def start_batch(batch_id: str, request_payload: dict) -> None:
    """
    Safely insert a new batch record when ingestion starts using MERGE.
    This avoids streaming buffer issues and handles JSON payloads correctly.
    """
    client = _get_client()
    table = f"{PROJECT_ID}.{DATASET_RAW}.{TABLE_BATCH_LOG}"

    # MERGE query: insert only if batch_id does not already exist
    query = f"""
    MERGE `{table}` T
    USING (
        SELECT @batch_id AS batch_id,
               @request_payload AS request_payload,
               CURRENT_TIMESTAMP() AS load_started_at
    ) S
    ON T.batch_id = S.batch_id
    WHEN NOT MATCHED THEN
      INSERT (
          batch_id,
          source_api,
          api_base_url,
          api_endpoint,
          request_payload,
          load_started_at,
          status,
          created_by
      )
      VALUES (
          S.batch_id,
          'USASpending',
          '{API_URL}',
          '{API_ENDPOINT}',
          S.request_payload,
          S.load_started_at,
          'RUNNING',
          'modern-gov-analytics-pipelineV1'
      )
    """

    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("batch_id", "STRING", batch_id),
            bigquery.ScalarQueryParameter("request_payload", "JSON", request_payload),
        ]
    )

    # Execute the query and wait for it to finish
    client.query(query, job_config=job_config).result()

    logger.info(f"Batch {batch_id} started safely with JSON payload")
    

def create_checkpoint(batch_id: str, fiscal_year: int) -> None:
    """
    Create initial checkpoint row for a batch (last_page = 0) without streaming inserts.
    Uses MERGE to avoid conflicts with update_checkpoint.
    """
    client = _get_client()
    table = f"{PROJECT_ID}.{DATASET_RAW}.ingestion_checkpoint"

    query = f"""
    MERGE `{table}` T
    USING (SELECT '{batch_id}' AS batch_id, {fiscal_year} AS fiscal_year, 0 AS last_page, CURRENT_TIMESTAMP() AS last_updated) S
    ON T.batch_id = S.batch_id
    WHEN NOT MATCHED THEN
      INSERT (batch_id, fiscal_year, last_page, last_updated)
      VALUES (S.batch_id, S.fiscal_year, S.last_page, S.last_updated)
    """
    client.query(query).result()
    logger.info(f"Created checkpoint for batch {batch_id} (fiscal year {fiscal_year})")


def update_checkpoint(batch_id: str, page_number: int) -> None:
    """
    Update the checkpoint row to the last successfully ingested page.
    """
    client = _get_client()
    table = f"{PROJECT_ID}.{DATASET_RAW}.ingestion_checkpoint"

    # Use a MERGE query to safely update even if streaming inserts exist
    query = f"""
    MERGE `{table}` T
    USING (SELECT '{batch_id}' AS batch_id, {page_number} AS last_page, CURRENT_TIMESTAMP() AS last_updated) S
    ON T.batch_id = S.batch_id
    WHEN MATCHED THEN UPDATE SET last_page = S.last_page, last_updated = S.last_updated
    WHEN NOT MATCHED THEN INSERT (batch_id, last_page, last_updated) VALUES(S.batch_id, S.last_page, S.last_updated)
    """
    job = client.query(query)
    job.result()  # Wait for query to finish
    logger.info(f"Updated checkpoint for batch {batch_id} to page {page_number}")


def get_checkpoint(batch_id: str) -> int:
    """
    Retrieve the last successfully ingested page for a batch.
    Returns 0 if no checkpoint exists.
    """
    client = _get_client()
    table = f"{PROJECT_ID}.{DATASET_RAW}.ingestion_checkpoint"
    query = f"""
    SELECT last_page
    FROM `{table}`
    WHERE batch_id = '{batch_id}'
    LIMIT 1
    """
    result = client.query(query).result()
    rows = list(result)
    return rows[0].last_page if rows else 0
    
    

def complete_batch(
    batch_id: str,
    total_records: int,
    status: str
) -> None:
    """
    Update batch log when ingestion finishes.
    """

    client = _get_client()

    query = f"""
        UPDATE `{PROJECT_ID}.{DATASET_RAW}.{TABLE_BATCH_LOG}`
        SET
            load_completed_at = CURRENT_TIMESTAMP(),
            record_count = @record_count,
            status = @status
        WHERE batch_id = @batch_id
    """

    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("record_count", "INT64", total_records),
            bigquery.ScalarQueryParameter("status", "STRING", status),
            bigquery.ScalarQueryParameter("batch_id", "STRING", batch_id),
        ]
    )

    client.query(query, job_config=job_config).result()

    logger.info(f"Batch {batch_id} completed with status {status}")
    
# def log_batch_metadata(
#     batch_id: str,
#     fiscal_year: int,
#     total_records: int,
#     status: str,
#     request_payload: Dict[str, Any]
# ) -> None:
#     """
#     Log batch ingestion metadata to the ingestion_batch_log table in BigQuery.
#     """
#     batch_log_table = f"{PROJECT_ID}.{DATASET_RAW}.{TABLE_BATCH_LOG}"

#     batch_record = {
#         "batch_id": batch_id,
#         "source_api": "USASpending",
#         "api_base_url": API_URL,
#         "api_endpoint": API_ENDPOINT,
#         "request_payload": json.dumps(request_payload),
#         "load_started_at": get_current_timestamp(),
#         "load_completed_at": None,
#         "record_count": total_records,
#         "status": status,
#         "created_by": "modern-gov-analytics-pipelineV1"
#     }

#     client = _get_client()
#     errors = client.insert_rows_json(batch_log_table, [batch_record])
#     if errors:
#         logger.error(f"Failed to log batch {batch_id} to ingestion_batch_log: {errors}")
#     else:
#         logger.info(f"Successfully logged batch {batch_id} to ingestion_batch_log with {total_records} records")


def load_awards(table_id: str, rows: List[Dict[str, Any]]) -> None:
    """
    Load a list of award records into BigQuery.

    Parameters
    ----------
    table_id : str
        Fully qualified BigQuery table name (project.dataset.table).
    rows : List[Dict[str, Any]]
        List of JSON-serializable records to insert.
    """
    client = _get_client()
    errors = client.insert_rows_json(table_id, rows)
    if errors:
        logger.error(f"BigQuery insert errors: {errors}")
        raise Exception("BigQuery load failed")
    logger.info(f"Successfully loaded {len(rows)} records into {table_id}")