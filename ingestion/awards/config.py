# Project
from urllib.parse import urljoin

LOG_LEVEL = "INFO" # DEBUG, INFO, WARNING, ERROR, CRITICAL
MAX_PAGES = 1000  # safety limit to prevent infinite loops in pagination. Can be set low for testing and higher for production runs.
MAX_CONCURRENT_YEARS = 3 # Max number of fiscal years to ingest in parallel. Adjust based on API rate limits and system resources.

# BigQuery Dataset configuration
PROJECT_ID = "modern-gov-analytics-platform"
DATASET_RAW = "hhs_spending_raw"
TABLE_RAW_CONTRACTS = "contract_awards_raw"
TABLE_DEAD_LETTER = "dead_letter_raw"
TABLE_BATCH_LOG = "ingestion_batch_log"
BIGQUERY_BATCH_SIZE = 1000

# API configuration
API_URL = "https://api.usaspending.gov"
API_ENDPOINT = "/api/v2/search/spending_by_award/"
FULL_URL = urljoin(API_URL, API_ENDPOINT) 
REQUEST_TIMEOUT = 30  # seconds
MAX_RETRIES = 3

# Payload configuration
FISCAL_YEARS = list(range(2016, 2027)) # start value is inclusive, end value is exclusive, so this will cover fiscal years 2016-2026
PAGE_LIMIT = 100 #limit per page for API requests, max is 100
AWARD_TYPE_CODES = ["A","B","C","D"]
AGENCY_NAME = "Department of Health and Human Services"
AWARD_FIELDS = [
    "Award ID",
    "Contract Award Type",
    "recipient_id",
    "Recipient Name",
    "Recipient DUNS Number",
    "Awarding Agency",
    "Awarding Agency Code",
    "Awarding Sub Agency",
    "Awarding Sub Agency Code",
    "Funding Agency",
    "Funding Agency Code",
    "Funding Sub Agency",
    "Start Date",
    "End Date",
    "Base Obligation Date",
    "Award Amount",
    "Total Outlays",
    "CFDA Number",
    "PSC",
    "NAICS",    
    "Description"
]



#* EXAMPLE JSON PAYLOAD STRUCTURE
# {
#   "subawards": false,
#   "limit": 100,
#   "page": 1,
#   "filters": {
#     "award_type_codes": ["A","B","C","D"],
#          "time_period": [
#       {
#         "start_date": "2015-10-01",
#         "end_date": "2016-09-30",
#         "date_type": "new_awards_only"
#       }
#          ],
#     "agencies": [
#       {
#         "type": "awarding",
#         "tier": "toptier",
#         "name": "Department of Health and Human Services"
#       }
#     ]
#   },
#   "fields": [
#     "Award ID",
#     "Contract Award Type",
#     "recipient_id",
#     "Recipient Name",
#     "Recipient DUNS Number",
#     "Awarding Agency",
#     "Awarding Agency Code",
#     "Awarding Sub Agency",
#     "Awarding Sub Agency Code",
#     "Funding Agency",
#     "Funding Agency Code",
#     "Funding Sub Agency",
#     "Start Date",
#     "End Date",
#     "Base Obligation Date",
#     "Award Amount",
#     "Total Outlays",
#     "CFDA Number",
#     "PSC",
#     "NAICS",    
#     "Description"
#   ]
# }