import pytest
from ingestion.awards import runner


class DummyResponse:
    def json(self):
        return {
            "results": [
                {"Award ID": "A123"},
                {"Award ID": "B456"}
            ]
        }


def test_ingest_fiscal_year_happy_path(monkeypatch):
    # Mock batch id
    monkeypatch.setattr(runner, "generate_batch_id", lambda: "test-batch")

    # Mock checkpoint — new logic returns 0 for no previous page
    monkeypatch.setattr(runner, "get_checkpoint", lambda batch_id: 0)

    # Mock payload builder
    monkeypatch.setattr(runner, "build", lambda fy, page: {"page": page})

    # Mock API request
    monkeypatch.setattr(
        runner,
        "make_request_with_retries",
        lambda **kwargs: DummyResponse()
    )

    # Mock validation
    monkeypatch.setattr(runner, "validate_api_response", lambda x: None)

    # Mock record validation
    monkeypatch.setattr(runner, "valid_record_structure", lambda x: True)

    # Mock timestamp
    monkeypatch.setattr(runner, "get_current_timestamp", lambda: "2026-01-01 00:00:00")

    # Track BigQuery inserts
    inserted_rows = []

    def mock_load_awards(table, rows):
        inserted_rows.extend(rows)

    monkeypatch.setattr(runner, "load_awards", mock_load_awards)

    # Mock batch lifecycle functions
    monkeypatch.setattr(runner, "start_batch", lambda batch_id, payload: None)
    monkeypatch.setattr(runner, "complete_batch", lambda batch_id, count, status: None)

    # Track checkpoint updates
    checkpoint_calls = []

    def mock_update_checkpoint(batch_id, page):
        checkpoint_calls.append(page)

    monkeypatch.setattr(runner, "update_checkpoint", mock_update_checkpoint)

    # Mock create_checkpoint (now uses MERGE, just track call)
    checkpoint_created = []

    def mock_create_checkpoint(batch_id, fiscal_year):
        checkpoint_created.append((batch_id, fiscal_year))

    monkeypatch.setattr(runner, "create_checkpoint", mock_create_checkpoint)

    # Ensure pagination stops
    monkeypatch.setattr(runner, "PAGE_LIMIT", 100)

    # Run ingestion
    runner.ingest_fiscal_year(2024)

    # Assertions
    # There should be a create_checkpoint call
    assert checkpoint_created == [("test-batch", 2024)]
    # The first page processed is 1
    assert checkpoint_calls == [1]
    # All records should be inserted
    assert len(inserted_rows) == 2
    
    
def test_buffer_flush(monkeypatch):

    monkeypatch.setattr(runner, "BIGQUERY_BATCH_SIZE", 2)
    
    
    
def test_run_ingestion_parallel(monkeypatch):

    calls = []

    def fake_ingest(year):
        calls.append(year)

    monkeypatch.setattr(runner, "ingest_fiscal_year", fake_ingest)

    runner.run_ingestion([2020, 2021, 2022], max_workers=2)

    assert set(calls) == {2020, 2021, 2022}