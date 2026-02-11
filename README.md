# Modern Government Analytics Platform
## Project Overview
This project demonstrates an <uu>end-to-end cloud-based data analytics pipeline</uu> using BigQuery, dbt, and Python to explore U.S. federal spending data. The platform focuses on the  <strong>Department of Health and Human Services (HHS)</strong>  to analyze contracts spending. The goal is to provide insights into federal program funding, top recipients, and trends over time.

The project is structured to mimic professional data engineering workflows, including RAW data ingestion, staging transformations, analytics models, and optional orchestration. It emphasizes best practices for data ingestion, transformation, and analytics while working with real-world data from USAspending.gov.

## Theme and Scope
<strong>Exploring Agency Spending Oversight & Program Transparency</strong>

This project analyzes how the Department of Health and Human Services obligates contract funds over time and across vendors using official Treasury data from USASpending APIs (https://www.usaspending.gov). Analysis in this project focuses primarily on the last decade of spending (fiscal years 2016-2026).

<p>Guiding Question:<br>
<em>How does the HHS allocate federal funds across its contracts and recipients, and what trends or patterns can be observed in federal spending over time?</em></p>

Questions to explore:
* How consistent are the top HHS contract recipients from fiscal year to fiscal year between FY2016 and FY2026?
* Which HHS programs (by CFDA Number) have the most variable contract obligations across FY2016–FY2026?
* How does the size distribution of HHS contract awards vary by program (CFDA Number) for FY2016–FY2026?
* What percentage of HHS contract obligations is concentrated among the top N recipients each fiscal year between FY2016–FY2026?
* How do HHS contract obligations lag behind or align with the authorized budget for each program during FY2016–FY2026?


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
