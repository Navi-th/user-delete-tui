"""
tests/test_db.py — unit tests for the db module using mocks.
Run with: pytest tests/
"""

from unittest.mock import MagicMock, patch
from src.db import lookup_user, delete_rows_by_ids, delete_whole_table_for_user


def _mock_client(rows: list) -> MagicMock:
    """Build a minimal Supabase client mock that returns `rows`."""
    client = MagicMock()
    chain  = client.table.return_value.select.return_value.eq.return_value
    chain.limit.return_value.execute.return_value.data = rows
    client.table.return_value.delete.return_value.eq.return_value.execute.return_value.data = rows
    return client


def test_lookup_user_returns_rows():
    rows   = [{"id": "1", "driver_id": "42", "name": "Lewis"}]
    client = _mock_client(rows)
    result = lookup_user(client, "42")
    assert isinstance(result, dict)
    for table, meta in result.items():
        assert "col"     in meta
        assert "rows"    in meta
        assert "columns" in meta


def test_lookup_user_empty():
    client = _mock_client([])
    result = lookup_user(client, "999")
    for table, meta in result.items():
        assert meta["rows"] == []


def test_delete_rows_by_ids():
    client  = _mock_client([{"id": "1"}])
    deleted = delete_rows_by_ids(client, "results", "id", ["1", "2"])
    assert deleted == 2


def test_delete_whole_table():
    rows   = [{"id": "1"}, {"id": "2"}, {"id": "3"}]
    client = _mock_client(rows)
    count  = delete_whole_table_for_user(client, "results", "driver_id", "42")
    assert count == 3
