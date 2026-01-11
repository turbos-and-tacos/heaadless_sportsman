# Final Comprehensive Plan for Self-Hosted Video Streaming App

Based on requirements, here's the complete plan for the app. It handles unknown input streams by detecting formats, monitors for unreliability (bitrate <500kbps or packet loss >5%, configurable), uses round-robin failover (configurable), supports hardware-accelerated transcoding, serves via HLS for Android TV compatibility, and includes a minimal UI for discovery/playback and monitoring. Targeted for Linux x86 Debian in Docker.

## Core Requirements Addressed
- **Stream Discovery & Selection**: Probes unknown streams for format (protocol, codec, bitrate); UI lists them with play/navigation options.
- **Unreliability & Failover**: Monitors bitrate/packet loss; configurable round-robin switching.
- **Buffering & Transcoding**: 20s buffer; hardware accel for transcoding (VAAPI/NVENC).
- **Serving & Devices**: MediaMTX publishes RTMP, serves HLS/WebRTC to Android TV (universal via web).
- **Self-Hosting**: Debian Docker setup; minimal web UI.
- **Assumptions**: Defaults (500kbps bitrate, 5% loss) configurable in YAML; hardware accel auto-detected; no auth for simplicity.

## High-Level Architecture
- **Ingest & Discover**: FFmpeg probes streams for format; UI lists with embedded player for selection/navigation.
- **Monitor & Switch**: Async health checks; round-robin failover on failure.
- **Buffer & Transcode**: FFmpeg buffers/transcodes with hardware accel.
- **Publish & Serve**: Push to MediaMTX RTMP; MediaMTX outputs HLS for devices.
- **UI**: Web dashboard with discovery tab (list/play) and monitoring tab (stats).
- **Config**: YAML for streams, thresholds, modes.

## Detailed Components
1. **Stream Discovery Tool**:
   - On app start or refresh: Run `ffprobe` on each URL to detect protocol (RTMP/HLS/RTSP), codec (H.264/etc.), bitrate, resolution.
   - Output: JSON with details; store in memory.
   - UI Integration: Display in web dashboard as a table (URL, format, status); "Play" button embeds HLS.js player for preview (auto-stop after 30s to avoid bandwidth).

2. **Stream Manager**:
   - Config: YAML list of URLs, failover mode (round-robin/priority), thresholds (bitrate_min, loss_max).
   - Health: Every 10s, parse FFmpeg stats (bitrate via `ffprobe`, packet loss via stream logs).
   - Failover: Round-robin (cycle list); switch if unreliable for >30s.

3. **Buffer Handler**:
   - Pull active stream into 20s circular buffer.
   - Transcode: If format mismatch, use FFmpeg with `-hwaccel vaapi` (Intel) or `-hwaccel cuda` (NVIDIA); fallback to software.

4. **Publisher**:
   - Push buffered stream to MediaMTX: `ffmpeg -i buffer -f flv rtmp://localhost:1935/live/stream`.

5. **MediaMTX Integration**:
   - Docker sidecar; config enables RTMP publish, HLS/WebRTC read (port 8888).
   - Android TV: Use HLS URL (http://host:8888/live/stream/index.m3u8) natively.

6. **Web UI/API**:
   - FastAPI + Jinja2: /dashboard (HTML tabs for discovery/monitoring), /api/status (JSON), /api/switch (POST for manual failover).
   - Discovery Tab: Stream list with play buttons; minimal nav (sort/filter).
   - Monitoring Tab: Current stream, bitrate/loss graphs (simple plots).

## Tech Stack
- **Python 3.9+**: asyncio for concurrency; ffmpeg-python for FFmpeg.
- **Libraries**: fastapi, uvicorn, jinja2, hls.js (for UI player).
- **External**: MediaMTX (bluenviron/mediamtx Docker image).
- **Hardware**: VAAPI (apt install libva-dev); detect with `vainfo`.
- **Project Structure** (per AGENTS.md):
  ```
  headless_sportsman/
  ├── src/headless_sportsman/
  │   ├── discovery.py  # Format detection & probing
  │   ├── manager.py    # Monitoring/failover
  │   ├── buffer.py     # Buffering/transcoding
  │   ├── publisher.py  # MediaMTX push
  │   └── ui.py         # Web API/templates
  ├── tests/  # Unit/integration tests
  ├── config.yml  # Streams, thresholds
  ├── docker-compose.yml  # App + MediaMTX
  ├── Dockerfile  # Debian base with FFmpeg/VAAPI
  └── pyproject.toml
  ```

## Implementation Steps
1. **Setup**: Init Git; create structure; add deps to pyproject.toml.
2. **Discovery**: Implement FFmpeg probing in discovery.py; integrate with UI.
3. **Manager**: Add async monitoring/switching in manager.py.
4. **Buffer/Publisher**: Build transcoding/push logic.
5. **UI**: Create FastAPI routes/templates with HLS.js player.
6. **Docker**: Build image; compose for full stack.
7. **Test**: Unit tests for detection/monitoring; integration with MediaMTX.
8. **Lint/Build**: Run black/flake8/mypy; `pip install -e .`

## Timeline & Milestones
- **Week 1**: Setup, discovery, manager (core logic).
- **Week 2**: Buffer/publisher, UI.
- **Week 3**: Docker, testing, linting.
- **Total**: 3-4 weeks for MVP; add features iteratively.

## Potential Challenges & Mitigations
- **Hardware Accel**: Detect at runtime; log if unavailable.
- **Unknown Formats**: FFmpeg supports most; add logging for failures.
- **Latency**: Optimize FFmpeg params; test on target hardware.
- **Security**: No external auth; recommend firewall for local network.