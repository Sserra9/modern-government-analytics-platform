# Modern Government Analytics Platform
## Project Overview
This project demonstrates an <uu>end-to-end cloud-based data analytics pipeline</uu> using BigQuery, dbt, and Python to explore U.S. federal spending data. The platform focuses on the  <strong>Department of Health and Human Services (HHS)</strong>  to analyze grants, contracts, and other award spending. The goal is to provide insights into federal program funding, top recipients, and trends over time.

The project is structured to mimic professional data engineering workflows, including RAW data ingestion, staging transformations, analytics models, and optional orchestration. It emphasizes best practices for data ingestion, transformation, and analytics while working with real-world data from USAspending.gov.

## Theme and Scope
<strong>Exploring Agency Spending Oversight & Program Transparency</strong>

This project analyzes how the Department of Health and Human Services obligates funds over time, across programs, vendors, and organizational units using official Treasury data from USASpending APIs (https://www.usaspending.gov).

<p>Guiding Question:<br>
<em>How does the HHS allocate federal funds across programs and recipients, and what trends or patterns can be observed in federal spending over time?</em></p>

## Architecture
1. <strong>RAW Layer</strong> – Stores data exactly as pulled from the USAspending API
    - Awards summary
    - Federal accounts
    - Program activities
    - Recipient and CFDA references

2. <strong>STAGING Layer</strong> – Cleans and flattens RAW data for analysis
    - stg_awards
    - stg_recipients
    - stg_program_activities
    - stg_cfda

3. <strong>ANALYTICS Layer</strong> – Aggregates data for reporting and dashboards
    - Spend over time
    - Spend by program activity
    - Spend by state or recipient type
    - Top recipients by award amount


4. <strong>Orchestration</strong>
    - Apache Airflow DAG schedules API pulls → RAW load → dbt STAGING → dbt ANALYTICS
    - Docker ensures consistent environment across runs

## Tech Stack
- <strong>BigQuery (Cloud Data Warehouse)</strong> – Stores RAW, STAGING, and ANALYTICS tables
- <strong>dbt (Data Build Tool)</strong> – Manages transformations, staging, and analytics models
- <strong>Python</strong> – Pulls data from USAspending.gov APIs and loads into BigQuery
- <strong>Docker</strong> – Standardizes environment for reproducible pipeline execution
- <strong>Apache Airflow</strong> – Orchestrates API pulls, dbt runs, and analytics updates
- <strong>Visualization Tools</strong> – Looker Studio, Tableau, or Power BI 

### Author
Sean Serra
