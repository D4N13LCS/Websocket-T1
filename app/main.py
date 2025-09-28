from __future__ import annotations

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

import app.database as bd
import app.ws_manager as manager_ws
import app.routes.messages as ms
import app.routes.rooms as rooms
from app.config import settings


app = FastAPI(title="FastAPI Chat + MongoDB Atlas (fix datetime)")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Static client ---
app.mount("/static", StaticFiles(directory=settings.BASE_DIR / "static"), name="static")

@app.get("/", include_in_schema=False)
async def index():
    return FileResponse(settings.BASE_DIR / "static" / "index.html")

# --- REST ---

app.include_router(ms.router, prefix="/messages", tags=["messages"])

# --- WS ---

app.include_router(rooms.router, prefix="", tags=["rooms"])