# Journey / Dev Log
- **2026-02-06**: I made the switch from Snowflake to BigQuery before I started building my RAW schema. I wanted to gain more experience using a cloud data service, however, dedicated resources cost money. BigQuery has a better "free tier" package than Snowflake's 30-day trial. For the longevity of the project I made the switch. 

- **2026-02-10**: I made the decision to use an ingestion batch log in my raw schema in order to keep the contracts table as clean as possible while still tracking the metadata related to each api call.

- **2026-02-11**: Updating the folder structure and naming conventions for JSON payloads for more naming standardization between payloads for different API endpooints, more dynamization, and to limit redundancy. It will be cleaner than parsing a name such as "HHS_Contracts_FY2016.json".

- **2026-02-15**: While writing some of the ingestion logic I have decided to use a library called "Tenacity" for advanced retry logic within my POST and GET requests. I am not sure if this will be overkill but it does make the code a bit more DRY and allow me to be more flexible with retry logic if I need it in the future.

- **2026-02-17**: Updating the folder structure of the project files to more closely resemble a true production environment. Classifying ingestion by domain rather than by endpoint or by the type of data. Getting rid of the individual payload folders/files as I have realized that is not scalable at all and generally goes against DRY. In general that would just be bad practice. Replacing with payload.py which will build the JSON request payload dynamically with the help of config.py.

- **2026-03-01**: Updated the raw DDL and runner.py and added a dead letter table to hold any raw JSON that fails being inserted normally because it is structured improperly. This ensures we don't just error out or have to skip the record. We can retain it and debug it later. Added award id back into contract awards raw table to act as a primary key and help prevent duplicate records from being loaded. If for some reason award id cant be found, the entire json is hashed then that is used as a backup award id.

- **2026-03-13**: Small update to add a maximum pages limit for testing without running a full ingestion of hundreds of pages. Removed old HHS Contract pre-built JSON payloads.

- **2026-03-14**: Ran into an issue during ingestion where the USAspending API server kept closing before the ingestion was complete. I am implementing fixes to help mitigate the issue. This includes:
    - Adding **Persistent requests.Session()** for connection reuse.
    - Updating tenacity @retry to only retry on network-related errors instead of all exceptions.
    - Exponential backoff with jitter (reduces thundering herd).
    - Adding retry for specific http codes 429 - Too Many Requests, 500 - Internal Server Error, 502 - Bad Gateway, 503 - Service Unavailable, 504 - Gateway Timeout
    - Adding a short sleep **time.sleep(0.25)** between calls to help reduce failure rates.
    - Adding handling for connection reset errors.
    - Adding better retry logging.
    - Adding checkpointing so that if the ingestion fails we have a savepoint to return to when the ingestion restarts.
I also made several changes to optimize pipeline performance:
- Introducing multi-threading with **ThreadPoolExecutor** to run ingestion fiscal years in parallel. Planning to stay within 3-6 threads running at a time.
- Introducing a batch buffer to ingest rows across multiple pages at a single time rather than one page at a time. Adding ingestion_checkpoint table.


