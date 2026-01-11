# Headless Sportsman Tests

"""Unit tests for the headless sportsman app."""

import pytest
from headless_sportsman.discovery import Discovery, StreamInfo


class TestDiscovery:
    """Tests for stream discovery."""

    @pytest.mark.asyncio
    async def test_probe_stream(self):
        discovery = Discovery()
        # Mock or use a test URL - this will fail if no real stream, but tests structure
        info = await discovery.probe_stream("rtmp://example.com/test")
        assert isinstance(info, StreamInfo)
        assert info.url == "rtmp://example.com/test"


class TestStreamInfo:
    """Tests for StreamInfo."""

    def test_to_dict(self):
        info = StreamInfo("http://test.com")
        info.codec = "h264"
        d = info.to_dict()
        assert d["codec"] == "h264"
