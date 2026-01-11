# Headless Sportsman - Discovery Module

"""Handles stream discovery and format detection."""

import asyncio
import subprocess
import json
from typing import Dict, List, Optional


class StreamInfo:
    """Represents information about a stream."""

    def __init__(self, url: str):
        self.url = url
        self.protocol: Optional[str] = None
        self.codec: Optional[str] = None
        self.bitrate: Optional[int] = None
        self.resolution: Optional[str] = None
        self.status: str = "unknown"

    def to_dict(self) -> Dict:
        return {
            "url": self.url,
            "protocol": self.protocol,
            "codec": self.codec,
            "bitrate": self.bitrate,
            "resolution": self.resolution,
            "status": self.status,
        }


class Discovery:
    """Tool for discovering and probing streams."""

    def __init__(self):
        self.streams: List[StreamInfo] = []

    async def probe_stream(self, url: str) -> StreamInfo:
        """Probe a stream URL to detect format using ffprobe."""
        info = StreamInfo(url)
        try:
            # Run ffprobe with timeout
            cmd = [
                "ffprobe",
                "-v",
                "quiet",
                "-print_format",
                "json",
                "-show_format",
                "-show_streams",
                url,
            ]
            result = await asyncio.create_subprocess_exec(
                *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await result.communicate()
            if result.returncode == 0:
                data = json.loads(stdout.decode())
                streams = data.get("streams", [])
                if streams:
                    video_stream = next(
                        (s for s in streams if s.get("codec_type") == "video"), None
                    )
                    if video_stream:
                        info.codec = video_stream.get("codec_name")
                        bit_rate = video_stream.get("bit_rate")
                        if bit_rate:
                            info.bitrate = int(bit_rate)
                        width = video_stream.get("width")
                        height = video_stream.get("height")
                        if width and height:
                            info.resolution = f"{width}x{height}"
                # Determine protocol from URL
                if url.startswith("rtmp://"):
                    info.protocol = "rtmp"
                elif url.startswith("http://") or url.startswith("https://"):
                    if ".m3u8" in url or "m3u8" in url:
                        info.protocol = "hls"
                    else:
                        info.protocol = "http"
                elif url.startswith("rtsp://"):
                    info.protocol = "rtsp"
                else:
                    info.protocol = "unknown"
                info.status = "available"
            else:
                info.status = f"error: ffprobe failed - {stderr.decode()}"
        except Exception as e:
            info.status = f"error: {str(e)}"
        return info

    async def discover_streams(self, urls: List[str]) -> List[Dict]:
        """Discover multiple streams concurrently."""
        tasks = [self.probe_stream(url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        # Filter out exceptions, log them
        valid_results = []
        for res in results:
            if isinstance(res, Exception):
                print(f"Discovery error: {res}")
            else:
                valid_results.append(res)
        self.streams = valid_results
        return [info.to_dict() for info in valid_results]
