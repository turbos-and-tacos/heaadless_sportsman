# Headless Sportsman - Self-hosted Video Streaming App

A Python-based application for handling video streams from multiple sources, with automatic failover, transcoding, and serving to local networks and smart devices.

## Features

- Automatic stream format detection
- Health monitoring with configurable failover (round-robin/priority)
- Hardware-accelerated transcoding
- Buffering for smooth playback
- Web UI for discovery and monitoring
- Docker-based self-hosting
- HLS output for Android TV compatibility

## Installation

1. Clone the repository
2. Install dependencies: `pip install -e .[dev]`
3. Run: `uvicorn src.headless_sportsman.ui:app --reload`

## Configuration

Edit `config.yml` to add stream URLs and thresholds.

## Usage

See PLAN.md for detailed implementation plan.