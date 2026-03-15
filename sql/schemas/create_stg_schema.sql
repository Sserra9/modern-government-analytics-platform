-- Create the raw schema/dataset if does not exist
CREATE SCHEMA IF NOT EXISTS hhs_spending_stg;
OPTIONS (
  description = "Staging layer for HHS contract data from USAspending API"
);