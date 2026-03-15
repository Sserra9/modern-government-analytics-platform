/*
Creates the dead_letter_raw table in the hhs_spending_raw dataset. 
This table will be used to store records that failed validation during the ingestion process, allowing for later debugging and analysis of data quality issues.
*/

CREATE TABLE hhs_spending_raw.dead_letter_raw (
    batch_id STRING NOT NULL OPTIONS(description="A unique identifier for the batch of data ingested from the source API, which can be used to link this record back to the ingestion_batch_log table for tracking and auditing purposes."),
    raw_response_payload JSON OPTIONS(description="The raw response payload that failed validation during the ingestion process."),
    error_type STRING OPTIONS(description="The type of validation error that occurred, e.g., 'MissingField', 'InvalidDataType', 'SchemaMismatch', etc."),
    error_message STRING OPTIONS(description="A detailed error message describing the validation failure."),
    fiscal_year INT64 OPTIONS(description="The fiscal year in which the contract award was made, typically derived from the base_obligation_date. The U.S. federal government's fiscal year runs from October 1 to September 30 of the following calendar year."),
    page_number INT64 OPTIONS(description="The page number from the source API response where this record was found, useful for tracing back to the original data source for debugging and validation purposes."),
    ingestion_timestamp TIMESTAMP NOT NULL OPTIONS(description="The timestamp when this record was ingested into the raw table, which can be used for tracking data freshness and for debugging purposes.")
)
PARTITION BY DATE(ingestion_timestamp)
CLUSTER BY fiscal_year, batch_id
OPTIONS (
    description = "Raw table for storing records that failed validation during the ingestion process."
);
