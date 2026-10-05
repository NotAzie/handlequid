"""Tests for the SQLite store."""


import pytest

from state.models import (
    CheckResult,
    Confidence,
    Handle,
    HandleStatus,
)
from state.store import Store


@pytest.fixture
def store(tmp_path):
    """Create a temporary store for testing."""
    db_path = tmp_path / "test.db"
    store = Store(db_path)
    store.migrate()
    return store


class TestStoreMigration:
    """Tests for database migration."""

    def test_migration_creates_table(self, store, tmp_path):
        """Migration should create the checks table."""
        assert (tmp_path / "test.db").exists()

    def test_migration_is_idempotent(self, store):
        """Running migration multiple times should not fail."""
        store.migrate()
        store.migrate()
        # If we get here without exception, test passes


class TestStoreRecord:
    """Tests for recording check results."""

    def test_record_insert(self, store):
        """Recording a result should insert a row."""
        handle = Handle(value="test123")
        result = CheckResult(
            handle=handle,
            status=HandleStatus.AVAILABLE,
            confidence=Confidence.HIGH,
        )

        record = store.record(result)

        assert record.id is not None
        assert record.handle.value == "test123"
        assert record.status == HandleStatus.AVAILABLE

    def test_record_preserves_evidence(self, store):
        """Evidence should be serialized and preserved."""
        handle = Handle(value="test")
        result = CheckResult(
            handle=handle,
            status=HandleStatus.TAKEN,
            evidence={"url": "https://example.com", "score": 5},
        )

        record = store.record(result)

        assert record.evidence["url"] == "https://example.com"
        assert record.evidence["score"] == 5

    def test_record_preserves_session_id(self, store):
        """Session ID should be stored."""
        handle = Handle(value="test")
        result = CheckResult(
            handle=handle,
            status=HandleStatus.AVAILABLE,
            session_id="session-123",
        )

        record = store.record(result)

        assert record.session_id == "session-123"

    def test_record_preserves_error(self, store):
        """Error message should be stored."""
        handle = Handle(value="test")
        result = CheckResult(
            handle=handle,
            status=HandleStatus.ERROR,
            error="Connection failed",
        )

        record = store.record(result)

        assert record.error == "Connection failed"


class TestStoreLatest:
    """Tests for retrieving latest records."""

    def test_latest_returns_none_for_unknown_handle(self, store):
        """Latest should return None for handles never checked."""
        handle = Handle(value="nonexistent")
        result = store.latest(handle)
        assert result is None

    def test_latest_returns_most_recent(self, store):
        """Latest should return the most recent record."""
        handle = Handle(value="test")
        store.record(CheckResult(
            handle=handle,
            status=HandleStatus.AVAILABLE,
        ))
        store.record(CheckResult(
            handle=handle,
            status=HandleStatus.TAKEN,
        ))

        result = store.latest(handle)
        assert result.status == HandleStatus.TAKEN

    def test_latest_filters_by_platform(self, store):
        """Latest should filter by platform when specified."""
        handle = Handle(value="test", platform="instagram")
        twitter_handle = Handle(value="test", platform="twitter")

        store.record(CheckResult(handle=handle, status=HandleStatus.AVAILABLE))
        store.record(CheckResult(handle=twitter_handle, status=HandleStatus.TAKEN))

        # Without platform filter, returns most recent overall
        result = store.latest(Handle(value="test"))
        assert result.handle.platform == "twitter"

        # With platform filter, returns most recent for that platform
        result = store.latest(handle, platform="instagram")
        assert result.handle.platform == "instagram"
        assert result.status == HandleStatus.AVAILABLE


class TestStoreListLatestPerHandle:
    """Tests for listing latest records per handle."""

    def test_list_empty_store(self, store):
        """Listing should return empty list for empty store."""
        results = store.list_latest_per_handle()
        assert results == []

    def test_list_returns_latest_per_handle(self, store):
        """Should return one record per handle (the latest)."""
        for i in range(5):
            handle = Handle(value=f"test{i}")
            store.record(CheckResult(handle=handle, status=HandleStatus.AVAILABLE))
            store.record(CheckResult(handle=handle, status=HandleStatus.TAKEN))

        results = store.list_latest_per_handle()
        assert len(results) == 5

        # All should be TAKEN (the latest status)
        for r in results:
            assert r.status == HandleStatus.TAKEN

    def test_list_respects_limit(self, store):
        """Should respect the limit parameter."""
        for i in range(10):
            handle = Handle(value=f"handle{i}")
            store.record(CheckResult(handle=handle, status=HandleStatus.TAKEN))

        results = store.list_latest_per_handle(limit=5)
        assert len(results) == 5


class TestStoreListByStatus:
    """Tests for listing records by status."""

    def test_list_by_status_filters_correctly(self, store):
        """Should return only records with the specified status."""
        handle1 = Handle(value="available1")
        handle2 = Handle(value="taken1")

        store.record(CheckResult(handle=handle1, status=HandleStatus.AVAILABLE))
        store.record(CheckResult(handle=handle2, status=HandleStatus.TAKEN))

        available = store.list_by_status(HandleStatus.AVAILABLE)
        assert len(available) == 1
        assert available[0].handle.value == "available1"

    def test_list_by_status_empty(self, store):
        """Should return empty list for status with no records."""
        results = store.list_by_status(HandleStatus.AVAILABLE)
        assert results == []


class TestStoreCountByStatus:
    """Tests for counting records by status."""

    def test_count_empty_store(self, store):
        """Count should return empty dict for empty store."""
        counts = store.count_by_status()
        assert counts == {}

    def test_count_records(self, store):
        """Should count records by status."""
        handle1 = Handle(value="a1")
        handle2 = Handle(value="a2")
        handle3 = Handle(value="t1")

        store.record(CheckResult(handle=handle1, status=HandleStatus.AVAILABLE))
        store.record(CheckResult(handle=handle2, status=HandleStatus.AVAILABLE))
        store.record(CheckResult(handle=handle3, status=HandleStatus.TAKEN))

        counts = store.count_by_status()
        assert counts[HandleStatus.AVAILABLE] == 2
        assert counts[HandleStatus.TAKEN] == 1

    def test_count_excludes_other_platforms(self, store):
        """Should only count records for the specified platform."""
        instagram_handle = Handle(value="ig", platform="instagram")
        twitter_handle = Handle(value="tw", platform="twitter")

        store.record(CheckResult(handle=instagram_handle, status=HandleStatus.TAKEN))
        store.record(CheckResult(handle=twitter_handle, status=HandleStatus.TAKEN))

        counts = store.count_by_status(platform="instagram")
        assert counts[HandleStatus.TAKEN] == 1

        counts = store.count_by_status(platform="twitter")
        assert counts[HandleStatus.TAKEN] == 1
