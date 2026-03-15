/*
Creates the ingestion_batch_log table in the hhs_spending_raw dataset. 
This table will be used to log each batch of data ingested from any HHS Spending API used in this project. 
The table includes details about the source, payload, timing, record count, and status of each batch. 
*/

CREATE TABLE IF NOT EXISTS `hhs_spending_raw.ingestion_batch_log`
(
  batch_id STRING NOT NULL OPTIONS(description="A unique identifier for each batch of data ingested, can be a UUID or a combination of timestamp and source."),
  source_api STRING NOT NULL OPTIONS(description="The name of the API from which the data was ingested, e.g., 'USASpending', 'FPDS', etc."),
  api_base_url STRING NOT NULL OPTIONS(description="The base URL of the API that was called for this batch, e.g., 'https://api.usaspending.gov'."),
  api_endpoint STRING NOT NULL OPTIONS(description="The specific API endpoint that was called for this batch, e.g., '/api/v2/awards/' for USASpending."),
  request_payload JSON OPTIONS(description="The raw JSON payload that was sent to the API as a request for this batch."),
  load_started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP() NOT NULL OPTIONS(description="The timestamp when the batch ingestion process started."),
  load_completed_at TIMESTAMP OPTIONS(description="The timestamp when the batch ingestion process completed. This will be populated once the ingestion is finished."),
  record_count INT64 OPTIONS(description="The number of records ingested in this batch."),
  checkpoint_fiscal_year INT64 OPTIONS(description="The fiscal year for which the batch ingestion is checkpointed."),
  checkpoint_page_number INT64 OPTIONS(description="The page number for which the batch ingestion is checkpointed."),
  status STRING OPTIONS(description="The status of the batch ingestion: RUNNING | SUCCESS | FAILED"),
  created_by STRING OPTIONS(description="The identifier of the user or process that initiated the batch ingestion, e.g., 'data_pipeline_v1', 'admin_user', etc.")
)
PARTITION BY DATE(load_started_at)
OPTIONS (
  description = "Tracks each ingestion batch from APIs, including source, payload, timing, record count, and status."
);
