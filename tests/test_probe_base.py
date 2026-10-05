"""Tests for probe base classes."""

import pytest

from probes.base import (
    PageClassifier,
    PlatformProbe,
    ProbeConfig,
)


class TestProbeConfig:
    """Tests for ProbeConfig dataclass."""

    def test_default_config(self):
        """Default config should have sensible values."""
        config = ProbeConfig()
        assert config.platform == "instagram"
        assert config.headless is False
        assert config.max_concurrent == 1
        assert config.delay_between_requests_s == 1.0
        assert config.timeout_ms == 25000
        assert config.retries == 1
        assert config.verify_ssl is True

    def test_custom_config(self):
        """Should accept custom values."""
        config = ProbeConfig(
            platform="twitter",
            headless=True,
            delay_between_requests_s=2.5,
            timeout_ms=30000,
            retries=3,
        )
        assert config.platform == "twitter"
        assert config.headless is True
        assert config.delay_between_requests_s == 2.5
        assert config.timeout_ms == 30000
        assert config.retries == 3

    def test_session_profile_dir(self):
        """Should accept session profile directory."""
        config = ProbeConfig(session_profile_dir="/path/to/profile")
        assert config.session_profile_dir == "/path/to/profile"


class TestPlatformProbeAbstract:
    """Tests for PlatformProbe abstract base class."""

    def test_cannot_instantiate_abstract(self):
        """Should not be able to instantiate abstract class directly."""
        with pytest.raises(TypeError):
            PlatformProbe(ProbeConfig())


class TestPageClassifierProtocol:
    """Tests for PageClassifier protocol."""

    def test_protocol_exists(self):
        """PageClassifier protocol should be defined."""
        # Just verifying the protocol exists and is importable
        assert PageClassifier is not None
