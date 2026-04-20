#!/usr/bin/env python3
"""
PokerAI Windows Screenshot Server
Runs on Windows, provides screenshots via HTTP for WSL backend

Installation:
pip install pillow fastapi uvicorn
"""

import asyncio
import io
import logging
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from PIL import ImageGrab
from fastapi.middleware.cors import CORSMiddleware

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="PokerAI Screenshot Server")

# Enable CORS for WSL
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/screenshot")
async def screenshot():
    """
    Capture desktop screenshot and return as PNG
    WSL can call this over localhost:9000
    """
    try:
        # Capture primary monitor
        img = ImageGrab.grab()
        
        # Convert to PNG in memory
        img_io = io.BytesIO()
        img.save(img_io, format="PNG", optimize=True)
        img_io.seek(0)
        
        return StreamingResponse(
            io.BytesIO(img_io.getvalue()),
            media_type="image/png",
            headers={"Cache-Control": "no-cache"}
        )
    
    except Exception as e:
        logger.error(f"Screenshot error: {e}")
        return {"error": str(e)}, 500

@app.get("/health")
async def health():
    """Health check"""
    return {"status": "ok", "service": "screenshot_server"}

if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting PokerAI Screenshot Server on http://0.0.0.0:9000")
    logger.info("Accessible from WSL via http://host.docker.internal:9000")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=9000,
        log_level="info",
    )
