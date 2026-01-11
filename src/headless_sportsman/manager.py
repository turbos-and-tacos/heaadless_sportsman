# Headless Sportsman - Stream Manager

"""Handles stream monitoring and failover."""

import asyncio
import yaml
import subprocess
import re
from typing import Dict, List, Optional
from .discovery import Discovery


class StreamManager:
    """Manages stream selection, monitoring, and failover."""

    def __init__(self, config_path: str = "config.yml"):
        with open(config_path, "r") as f:
            self.config = yaml.safe_load(f)
        self.discovery = Discovery()
        self.current_index = 0
        self.streams: List[Dict] = []
        self.failover_mode = self.config.get("failover", {}).get("mode", "round-robin")
        self.bitrate_min = self.config.get("failover", {}).get("bitrate_min", 500000)
        self.loss_max = self.config.get("failover", {}).get("loss_max", 5.0)

    async def load_streams(self):
        """Load and discover streams from config."""
        urls = [s["url"] for s in self.config.get("streams", [])]
        self.streams = await self.discovery.discover_streams(urls)

    def get_current_stream(self) -> Optional[Dict]:
        """Get the currently active stream."""
        if not self.streams:
            return None
        return self.streams[self.current_index]

    async def check_health(self, stream: Dict) -> bool:
        """Check if a stream is healthy by monitoring bitrate and packet loss."""
        url = stream["url"]
        try:
            # Run ffmpeg to get stats for 5 seconds
            cmd = ["ffmpeg", "-i", url, "-f", "null", "-", "-t", "5"]
            proc = await asyncio.create_subprocess_exec(
                *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            _, stderr = await proc.communicate()
            output = stderr.decode()

            # Extract bitrate (look for "bitrate=" in output)
            bitrate_match = re.search(r"bitrate=\s*(\d+)", output)
            current_bitrate = int(bitrate_match.group(1)) if bitrate_match else 0

            # For packet loss, check for errors in output (simplified)
            packet_loss = 0.0
            if "lost" in output.lower():
                # Parse lost packets if possible
                loss_match = re.search(r"(\d+)% packet loss", output)
                if loss_match:
                    packet_loss = float(loss_match.group(1))

            # Check thresholds
            if current_bitrate < self.bitrate_min or packet_loss > self.loss_max:
                return False
            return True
        except Exception as e:
            print(f"Health check failed for {url}: {e}")
            return False

    async def failover(self):
        """Switch to next stream in failover mode."""
        if self.failover_mode == "round-robin":
            self.current_index = (self.current_index + 1) % len(self.streams)
        elif self.failover_mode == "priority":
            # Implement priority logic if needed
            pass

    async def monitor_and_switch(self):
        """Main monitoring loop."""
        consecutive_failures = 0
        while True:
            current = self.get_current_stream()
            if current:
                healthy = await self.check_health(current)
                if not healthy:
                    consecutive_failures += 1
                    if consecutive_failures >= 3:  # Switch after 3 failures
                        print(f"Switching from {current['url']} due to health issues")
                        await self.failover()
                        consecutive_failures = 0
                else:
                    consecutive_failures = 0
            await asyncio.sleep(10)  # Check every 10s
