/*
Creates the contracts_awards_stg table in the hhs_spending_stg dataset. 
This table will be used to store stg data on contract awards from the USASpending API. 
The table includes fields for award details, recipient information, agency information, and financial data, as well as metadata for tracking ingestion.

Clustering and Partitioning Rationale:
- Partitioning by base_obligation_date allows for efficient querying since most of the analytics will likely be time-based, such as analyzing awards by fiscal year or month.
- Clustering by recipient_id and cfda_number allow for sorting the partitions and will help when analyzing top recipient concentration and distribution by CFDA.

*/

CREATE TABLE IF NOT EXISTS `hhs_spending_stg.contract_awards_stg` (
    award_id STRING OPTIONS(description="A unique identifier for each contract award, typically provided by the source system (e.g., USASpending). This could be a combination of fields such as PIID, FAIN, or a generated UUID to ensure uniqueness across all records."),
    contract_award_type STRING OPTIONS(description="The type of contract award, such as 'IDV' (Indefinite Delivery Vehicle), 'Definitive Contract', 'Grant', etc. This field helps categorize the nature of the award."),
    recipient_id STRING OPTIONS(description="A unique identifier for the recipient organization or individual that received the contract award."),
    recipient_name STRING OPTIONS(description="The name of the recipient organization or individual that received the contract award."),
    recipient_DUNS STRING OPTIONS(description="Data Universal Numbering System (DUNS) is a unique nine-digit identifier for businesses, assigned by Dun & Bradstreet. It is used to track and identify business entities in federal procurement and financial systems."),
    awarding_agency STRING OPTIONS(description="The name of the federal agency that awarded the contract, such as 'Department of Health and Human Services', 'Department of Defense', etc."),
    awarding_agency_code STRING OPTIONS(description="The unique code assigned to the awarding agency, such as the Federal Agency Code (FAC) or a similar identifier used in the source data."),
    awarding_sub_agency STRING OPTIONS(description="The name of the sub-agency or bureau within the awarding agency that is responsible for the contract award, such as 'National Institutes of Health' within the Department of Health and Human Services."),
    awarding_sub_agency_code STRING OPTIONS(description="The unique code assigned to the awarding sub-agency, such as a specific identifier used in the source data to distinguish between different sub-agencies or bureaus within the awarding agency."),
    funding_agency STRING OPTIONS(description="The name of the federal agency that provided the funding for the contract award, which may be different from the awarding agency. For example, a contract may be awarded by the Department of Health and Human Services but funded by the National Science Foundation."),
    funding_agency_code STRING OPTIONS(description="The unique code assigned to the funding agency, such as the Federal Agency Code (FAC) or a similar identifier used in the source data."),
    funding_sub_agency STRING OPTIONS(description="The name of the sub-agency or bureau within the funding agency that is responsible for providing funds for the contract award."),
    start_date DATE OPTIONS(description="The date that the parties agree will be the starting date for the contract's requirements. This is the period of performance start date for the entire contract period, this date does not reflect period of performance per modification, but rather the start of the entire contract period of performance."),
    end_date DATE OPTIONS(description="The contract completion date based on the schedule in the contract. For an initial award, this is the scheduled completion date for the base contract and for any options exercised at time of award. For modifications that exercise options or that shorten (such as termination) or extend the contract period of performance, this is the revised scheduled completion date for the base contract including exercised options. If the award is solely for the purchase of supplies to be delivered, the completion date should correspond to the latest delivery date on the base contract and any exercised options. The completion date does not change to reflect a closeout date."),
    base_obligation_date DATE OPTIONS(description="The date on which the initial obligation of funds for the contract award was made. For an initial award, this is the date on which the first obligation of funds for the base contract and any options exercised at time of award was made. For modifications that exercise options or that shorten (such as termination) or extend the contract period of performance, this is the date on which the first obligation of funds for the modification was made. If the award is solely for the purchase of supplies to be delivered, this is the date on which the first obligation of funds for the base contract and any exercised options was made."),
    award_amount NUMERIC OPTIONS(description="The total dollar amount of the contract award, including the base amount and any exercised options at the time of award. This field represents the total value of the contract at the time it was awarded, not including any subsequent modifications or adjustments."),
    total_outlays NUMERIC OPTIONS(description="The total amount of money that has been spent (outlays) on the contract award to date. This field reflects the cumulative amount of funds that have been disbursed for the contract, which may be less than or equal to the award amount depending on the stage of the contract performance."),
    CFDA_number STRING OPTIONS(description="Catalog of Federal Domestic Assistance (CFDA) Number, is a five-digit number assigned in the awarding document for all federal assistance award mechanisms, including federal grants and cooperative agreements."),
    PSC STRING OPTIONS (description="A four-character alphanumeric code used by the U.S. federal government to classify products, services, and research/development (R&D) purchased in contracts."),
    NAICS STRING OPTIONS (description="A six-digit code used by the U.S. federal government to classify business establishments for the purpose of collecting, analyzing, and publishing statistical data related to the U.S. economy."),
    description STRING OPTIONS(description="A brief description of the contract award, which may include details about the purpose, scope, or nature of the work being performed under the contract."),
    
    -- *Metadata fields*
    -- fiscal_year INT64 OPTIONS(description="The fiscal year in which the contract award was made, typically derived from the base_obligation_date. The U.S. federal government's fiscal year runs from October 1 to September 30 of the following calendar year."),
    -- page_number INT64 OPTIONS(description="The page number from the source API response where this record was found, useful for tracing back to the original data source for debugging and validation purposes."),
    -- batch_id STRING NOT NULL OPTIONS(description="A unique identifier for the batch of data ingested from the source API, which can be used to link this record back to the ingestion_batch_log table for tracking and auditing purposes."),
    -- ingestion_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP() NOT NULL OPTIONS(description="The timestamp when this record was ingested into the stg table, which can be used for tracking data freshness and for debugging purposes.")
)
PARTITION BY base_obligation_date
CLUSTER BY recipient_id, cfda_number
OPTIONS (
    description = "Staging table for contract awards data from USASpending API. Contains award details, recipient info, agency info, financial data, and metadata for tracking ingestion."
);
