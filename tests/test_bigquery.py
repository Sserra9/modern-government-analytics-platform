import pytest
from ingestion.awards import bigquery_loader

def test_get_client_returns_client_instance(monkeypatch):
    """
    Test that _get_client() returns a BigQuery Client instance.
    """

    class DummyClient:
        def insert_rows_json(self, table, rows):
            # just store them somewhere or return no errors
            self.loaded = getattr(self, "loaded", [])
            self.loaded.append((table, rows))
            return []  # no errors

    # patch bigquery.Client in the module to return DummyClient instead
    monkeypatch.setattr(bigquery_loader.bigquery, "Client", lambda project: DummyClient())

    # Clear cached client so test starts fresh
    bigquery_loader._bq_client = None

    # Call the function under test
    client = bigquery_loader._get_client()

    # Verify that the returned object is our dummy client
    assert isinstance(client, DummyClient)

    # Verify that the cached client is set
    assert bigquery_loader._bq_client is client