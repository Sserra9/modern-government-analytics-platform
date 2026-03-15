# API Ingestion

## APIs
This project utilizes the USASpending website (https://www.usaspending.gov/) and API (https://api.usaspending.gov/) for data regarding the Department of Health and Human Services spending.

**The following API endpoints are utilized in this project:**

|  API Endpoint                     | Method | Description                               | Documentation | 
|:--------------------------------- |:------ |:----------------------------------------- |:------------- |
| /api/v2/search/spending_by_award/ | POST   | Returns the fields of the filtered awards | [link](https://github.com/fedspendingtransparency/usaspending-api/blob/master/usaspending_api/api_contracts/contracts/v2/search/spending_by_award.md)|


## Payloads


## File Stucture
| File                 | Purpose                                                                                   |
| -------------------- | ------------------------------------------------------------------------------------------|
| `config.py`          | Configuration of constants used throughout the project.                                   |
|  `utils.py`          | Generic helpers like `get_current_timestamp()` and `generate_batch_id()`                  |
| `api_client.py`      | Hold all API call logic for calls to the source API.                                      |
| `bigquery_loader.py` | Load data to BigQuery and functions focused on DB operations.                             |
| `payload.py`         | Build all payloads dynamically.                                                           |
| `runner.py`          | Orchestrates the ingestion workflow.                                                      |
| `validation.py`      | Light validation of the response data structure before sending to BigQuery or other sinks.|
