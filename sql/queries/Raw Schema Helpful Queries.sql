--*********GET COUNTS****************
SELECT COUNT(*) as contract_awards_raw_record_count FROM hhs_spending_raw.contract_awards_raw;
SELECT COUNT(*) as dead_letter_raw_record_count FROM hhs_spending_raw.dead_letter_raw;
SELECT COUNT(*) as ingestion_batch_log_record_count FROM hhs_spending_raw.ingestion_batch_log;
SELECT COUNT(*) as ingestion_checkpoint_record_count FROM hhs_spending_raw.ingestion_checkpoint; 

--********GET DATA*******************
SELECT  * FROM hhs_spending_raw.contract_awards_raw LIMIT 10;
SELECT  * FROM hhs_spending_raw.dead_letter_raw LIMIT 10;
SELECT  * FROM hhs_spending_raw.ingestion_batch_log LIMIT 10;
SELECT  * FROM hhs_spending_raw.ingestion_checkpoint LIMIT 10;

--************TRUNCATION***********
-- TRUNCATE TABLE hhs_spending_raw.contract_awards_raw;
-- TRUNCATE TABLE hhs_spending_raw.ingestion_batch_log;
-- TRUNCATE TABLE hhs_spending_raw.ingestion_checkpoint;