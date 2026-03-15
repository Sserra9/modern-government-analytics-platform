import requests
import logging
import time
from typing import Dict, Any, Optional
from ingestion.awards.config import MAX_RETRIES, REQUEST_TIMEOUT
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential_jitter,
    before_log,
    retry_if_exception_type,
)
from requests.exceptions import ConnectionError, Timeout, HTTPError

logger = logging.getLogger(__name__)

# Persistent session improves performance and prevents frequent reconnects
session = requests.Session()


@retry(
    stop=stop_after_attempt(MAX_RETRIES),
    wait=wait_exponential_jitter(initial=1, max=30),
    retry=retry_if_exception_type((ConnectionError, Timeout, HTTPError)),
    before=before_log(logger, logging.WARNING),
)
def make_request_with_retries(
    method: str,
    url: str,
    headers: Dict[str, str],
    payload: Optional[Dict[str, Any]] = None,
) -> requests.Response:
    """
    Makes an HTTP request with retries and exponential backoff.

    Retries on network failures, timeouts, and HTTP errors.
    Uses a persistent requests session to reduce connection overhead.
    """

    kwargs = {
        "headers": headers,
        "timeout": REQUEST_TIMEOUT,
    }

    if payload:
        kwargs["json"] = payload

    try:
        response = session.request(method, url, **kwargs)
        
        # Retry server-side failures
        if response.status_code in [429, 500, 502, 503, 504]:
            logger.warning(f"Retryable HTTP error {response.status_code}")
            raise HTTPError(f"Retryable HTTP error {response.status_code}")

        # Raise for HTTP errors (triggers retry)
        response.raise_for_status()

        # Optional small delay to avoid API throttling
        time.sleep(0.25)

        return response

    except Exception as e:
        logger.warning(f"Request failed: {e}")
        raise