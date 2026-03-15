/*
Creates the contracts_awards_raw table in the hhs_spending_raw dataset. 
This table will be used to store raw data on contract awards from the USASpending API. 

Clustering and Partitioning Rationale:
-- Partitioning by ingestion_timestamp allows for efficient querying since most queries will likely specify a date range for when the data was ingested.
-- Clustering by fiscal_year and batch_id allows for sorting the partitions and will speed up queries when tracing records back to specific ingestion batches for debugging and auditing purposes.
*/

CREATE TABLE hhs_spending_raw.contract_awards_raw (
    batch_id STRING NOT NULL OPTIONS(description="A unique identifier for the batch of data ingested from the source API, which can be used to link this record back to the ingestion_batch_log table for tracking and auditing purposes."),
    award_id STRING OPTIONS(description="The unique identifier for the contract award, as provided by the USASpending API. Effecutively serves as the primary key for the award record."),
    response_payload JSON OPTIONS(description="The raw JSON payload recieved from the USASpending API for each contract award."),
    fiscal_year INT64 OPTIONS(description="The fiscal year in which the contract award was made, typically derived from the base_obligation_date. The U.S. federal government's fiscal year runs from October 1 to September 30 of the following calendar year."),
    page_number INT64 OPTIONS(description="The page number from the source API response where this record was found, useful for tracing back to the original data source for debugging and validation purposes."),
    ingestion_timestamp TIMESTAMP NOT NULL OPTIONS(description="The timestamp when this record was ingested into the raw table, which can be used for tracking data freshness and for debugging purposes.")
)
PARTITION BY DATE(ingestion_timestamp)
CLUSTER BY fiscal_year, batch_id
OPTIONS (
    description = "Raw table for ingestion of contract awards data from USASpending API. Contains award details, recipient info, agency info, financial data, and metadata for tracking ingestion."
);
