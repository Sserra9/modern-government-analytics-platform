CREATE TABLE IF NOT EXISTS `hhs_spending_raw.ingestion_checkpoint`(
    batch_id STRING,
    fiscal_year INT64,
    last_page INT64,
    last_updated TIMESTAMP
)
PARTITION BY DATE(last_updated)
CLUSTER BY batch_id, fiscal_year;