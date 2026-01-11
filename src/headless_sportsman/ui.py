# Headless Sportsman - UI Module

"""Web UI and API for the app."""

import asyncio
from typing import Optional
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import uvicorn
from .manager import StreamManager
from .publisher import Publisher

app = FastAPI(title="Headless Sportsman")
templates = Jinja2Templates(directory="templates")

# Global instances
manager: Optional[StreamManager] = None
publisher: Optional[Publisher] = None


@app.on_event("startup")
async def startup_event():
    """Initialize on startup."""
    global manager, publisher
    manager = StreamManager()
    publisher = Publisher(manager.config)
    await manager.load_streams()
    # Start monitoring in background
    asyncio.create_task(manager.monitor_and_switch())


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Main dashboard with discovery and monitoring."""
    streams = manager.streams if manager else []
    current = manager.get_current_stream() if manager else None
    return templates.TemplateResponse(
        "dashboard.html", {"request": request, "streams": streams, "current": current}
    )


@app.get("/api/status")
async def get_status():
    """API endpoint for status."""
    return {
        "streams": manager.streams if manager else [],
        "current": manager.get_current_stream() if manager else None,
    }


@app.post("/api/switch")
async def manual_switch():
    """Manual failover."""
    if manager:
        await manager.failover()
    return {"status": "switched"}


@app.post("/api/refresh")
async def refresh_streams():
    """Refresh stream discovery."""
    if manager:
        await manager.load_streams()
    return {"status": "refreshed"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
