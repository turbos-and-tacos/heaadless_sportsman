# Headless Sportsman - Buffer Handler

"""Handles buffering and transcoding."""

import asyncio
import tempfile
import os
from typing import Optional


class BufferHandler:
    """Manages stream buffering and transcoding."""

    def __init__(self, config: dict):
        self.buffer_duration = 20  # seconds
        self.hw_accel = config.get("transcoding", {}).get("hw_accel", "auto")
        self.temp_dir = tempfile.mkdtemp()

    async def transcode_stream(self, input_url: str, target_codec: str = "h264") -> str:
        """Transcode stream to target format and return output path."""
        output_path = os.path.join(
            self.temp_dir, f"transcoded_{os.urandom(8).hex()}.ts"
        )
        cmd = ["ffmpeg", "-i", input_url, "-t", str(self.buffer_duration)]

        if self.hw_accel == "vaapi":
            cmd.extend(
                [
                    "-hwaccel",
                    "vaapi",
                    "-hwaccel_device",
                    "/dev/dri/renderD128",
                    "-c:v",
                    "h264_vaapi",
                    "-c:a",
                    "aac",
                ]
            )
        elif self.hw_accel == "cuda":
            cmd.extend(["-hwaccel", "cuda", "-c:v", "h264_nvenc", "-c:a", "aac"])
        else:
            cmd.extend(["-c:v", target_codec, "-c:a", "aac"])

        cmd.extend(["-f", "mpegts", output_path])

        proc = await asyncio.create_subprocess_exec(*cmd)
        await proc.wait()
        if proc.returncode == 0:
            return output_path
        else:
            raise Exception(f"Transcoding failed for {input_url}")

    async def buffer_stream(self, input_url: str) -> str:
        """Buffer the stream by capturing a segment."""
        # For simplicity, transcode a short segment
        buffered_path = await self.transcode_stream(input_url)
        return buffered_path
