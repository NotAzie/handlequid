"""Tests for state models."""


from state.models import (
    CheckRecord,
    CheckResult,
    Confidence,
    Handle,
    HandleStatus,
)


class TestHandle:
    """Tests for the Handle model."""

    def test_handle_creation(self):
        """Handle should be created with a value."""
        handle = Handle(value="test123")
        assert handle.value == "test123"
        assert handle.platform == "instagram"
        assert handle.length == 7

    def test_handle_platform(self):
        """Handle should support custom platforms."""
        handle = Handle(value="test", platform="twitter")
        assert handle.platform == "twitter"

    def test_handle_str(self):
        """String representation should return the value."""
        handle = Handle(value="abc123")
        assert str(handle) == "abc123"

    def test_handle_lowercase_normalization(self):
        """Handle value should be stored as-is (caller normalizes)."""
        handle = Handle(value="ABC")
        assert handle.value == "ABC"


class TestHandleStatus:
    """Tests for HandleStatus enum."""

    def test_status_values(self):
        """All expected status values should exist."""
        assert HandleStatus.UNKNOWN.value == "unknown"
        assert HandleStatus.AVAILABLE.value == "available"
        assert HandleStatus.TAKEN.value == "taken"
        assert HandleStatus.ERROR.value == "error"
        assert HandleStatus.RATE_LIMITED.value == "rate_limited"
        assert HandleStatus.LOGIN_REQUIRED.value == "login_required"
        assert HandleStatus.BLOCKED.value == "blocked"
        assert HandleStatus.UNVERIFIED.value == "unverified"


class TestConfidence:
    """Tests for Confidence enum."""

    def test_confidence_values(self):
        """All expected confidence levels should exist."""
        assert Confidence.LOW.value == "low"
        assert Confidence.MEDIUM.value == "medium"
        assert Confidence.HIGH.value == "high"


class TestCheckResult:
    """Tests for CheckResult model."""

    def test_check_result_creation(self):
        """CheckResult should be creatable with required fields."""
        handle = Handle(value="test")
        result = CheckResult(
            handle=handle,
            status=HandleStatus.AVAILABLE,
            confidence=Confidence.HIGH,
        )
        assert result.handle == handle
        assert result.status == HandleStatus.AVAILABLE
        assert result.confidence == Confidence.HIGH

    def test_is_positive_available(self):
        """Available status should be considered positive."""
        handle = Handle(value="test")
        result = CheckResult(
            handle=handle,
            status=HandleStatus.AVAILABLE,
        )
        assert result.is_positive is True
        assert result.is_negative is False

    def test_is_positive_unverified(self):
        """Unverified status should be considered positive (needs verification)."""
        handle = Handle(value="test")
        result = CheckResult(
            handle=handle,
            status=HandleStatus.UNVERIFIED,
        )
        assert result.is_positive is True
        assert result.is_negative is False

    def test_is_negative_taken(self):
        """Taken status should be considered negative."""
        handle = Handle(value="test")
        result = CheckResult(
            handle=handle,
            status=HandleStatus.TAKEN,
        )
        assert result.is_positive is False
        assert result.is_negative is True

    def test_is_negative_blocked(self):
        """Blocked status should be considered negative."""
        handle = Handle(value="test")
        result = CheckResult(
            handle=handle,
            status=HandleStatus.BLOCKED,
        )
        assert result.is_positive is False
        assert result.is_negative is True

    def test_is_negative_rate_limited(self):
        """Rate limited should be considered negative."""
        handle = Handle(value="test")
        result = CheckResult(
            handle=handle,
            status=HandleStatus.RATE_LIMITED,
        )
        assert result.is_positive is False
        assert result.is_negative is True

    def test_is_negative_login_required(self):
        """Login required should be considered negative."""
        handle = Handle(value="test")
        result = CheckResult(
            handle=handle,
            status=HandleStatus.LOGIN_REQUIRED,
        )
        assert result.is_positive is False
        assert result.is_negative is True

    def test_is_not_unknown(self):
        """Unknown status should not be positive or negative."""
        handle = Handle(value="test")
        result = CheckResult(
            handle=handle,
            status=HandleStatus.UNKNOWN,
        )
        assert result.is_positive is False
        assert result.is_negative is False

    def test_check_result_with_evidence(self):
        """CheckResult should store evidence."""
        handle = Handle(value="test")
        result = CheckResult(
            handle=handle,
            status=HandleStatus.AVAILABLE,
            evidence={"url": "https://example.com", "snippet": "test"},
        )
        assert result.evidence["url"] == "https://example.com"
        assert result.evidence["snippet"] == "test"

    def test_check_result_with_error(self):
        """CheckResult should store error messages."""
        handle = Handle(value="test")
        result = CheckResult(
            handle=handle,
            status=HandleStatus.ERROR,
            error="Something went wrong",
        )
        assert result.error == "Something went wrong"


class TestCheckRecord:
    """Tests for CheckRecord model."""

    def test_check_record_creation(self):
        """CheckRecord should be creatable with an ID."""
        handle = Handle(value="test")
        record = CheckRecord(
            id=1,
            handle=handle,
            status=HandleStatus.TAKEN,
        )
        assert record.id == 1
        assert record.handle == handle
        assert record.status == HandleStatus.TAKEN

    def test_check_record_defaults(self):
        """CheckRecord should have sensible defaults."""
        handle = Handle(value="test")
        record = CheckRecord(
            id=1,
            handle=handle,
            status=HandleStatus.TAKEN,
        )
        assert record.session_id is None
        assert record.error is None
        assert record.notes == ""
