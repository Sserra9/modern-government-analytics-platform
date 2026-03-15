from ingestion.awards.payload import build_awards_payload

def test_payload_dates():
    payload = build_awards_payload(2024, 1)
    period = payload["filters"]["time_period"][0]
    assert period["start_date"] == "2023-10-01"
    assert period["end_date"] == "2024-09-30"
