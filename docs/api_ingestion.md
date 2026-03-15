# API Ingestion

## APIs
This project utilizes the USASpending website (https://www.usaspending.gov/) and API (https://api.usaspending.gov/) for data regarding the Department of Health and Human Services spending.

**The following API endpoints are utilized in this project:**

|  API Endpoint                     | Method | Description                               | Documentation | 
|:--------------------------------- |:------ |:----------------------------------------- |:------------- |
| /api/v2/search/spending_by_award/ | POST   | Returns the fields of the filtered awards | [link](https://github.com/fedspendingtransparency/usaspending-api/blob/master/usaspending_api/api_contracts/contracts/v2/search/spending_by_award.md)|


## Payloads


## File Stucture
| File                 | Purpose                                                                      |
| -------------------- | ---------------------------------------------------------------------------- |
| `utils.py`           | Generic helpers like `get_current_timestamp()` and `generate_batch_id()`     |
| `api_client.py`      | `make_request_with_retries()`, `log_retry_error()`, any other API call logic |
| `bigquery_loader.py` | Load data to BigQuery; keep functions here focused on DB operations          |
| `payload.py`         | Build all payloads dynamically; one function per endpoint/payload type       |
| `runner.py`          | Orchestrates the ingestion workflow                                          |
| `validation.py`      | Validate the data before sending to BigQuery or other sinks                  |
