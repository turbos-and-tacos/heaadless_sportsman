# Headless Sportsman - Publisher

"""Handles publishing to MediaMTX."""

import asyncio
import subprocess
from .buffer import BufferHandler


class Publisher:
    """Publishes streams to MediaMTX RTMP."""

    def __init__(
        self, config: dict, mediamtx_host: str = "localhost", mediamtx_port: int = 1935
    ):
        self.rtmp_url = f"rtmp://{mediamtx_host}:{mediamtx_port}/live/stream"
        self.buffer_handler = BufferHandler(config)

    async def publish_stream(self, input_url: str):
        """Publish buffered stream to MediaMTX."""
        try:
            buffered_path = await self.buffer_handler.buffer_stream(input_url)
            # Use ffmpeg to push to RTMP
            cmd = [
                "ffmpeg",
                "-re",
                "-i",
                buffered_path,
                "-c",
                "copy",
                "-f",
                "flv",
                self.rtmp_url,
            ]
            proc = await asyncio.create_subprocess_exec(*cmd)
            await proc.wait()
            if proc.returncode != 0:
                print(f"Publishing failed for {input_url}")
        except Exception as e:
            print(f"Error publishing {input_url}: {e}")
