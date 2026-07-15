"""FastAPI application entrypoint for AI Sheet Platform."""

from __future__ import annotations

import logging
import os
import sys

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes.chat import router as chat_router
from api.routes.config import router as config_router
from api.routes.sheets import router as sheets_router
from api.middleware import setup_error_handling

# Load environment variables
load_dotenv()

# ── Logging configuration ──────────────────────────────────────────────
LOG_DIR = os.getenv("DATA_DIR", os.path.join(os.path.dirname(__file__), "..", "data"))
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(os.path.join(LOG_DIR, "api.log"), encoding="utf-8"),
    ],
)

app = FastAPI(
    title="AI Sheet Platform API",
    description="Backend API for the AI-powered Google Sheets platform.",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ──────────────────────────────────────────────────────────────────
# En producción, configurar CORS_ORIGINS con la URL del frontend en Railway
# Ej: CORS_ORIGINS=https://mi-frontend.railway.app
origins_str = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:3001,http://localhost:3002")
origins = [o.strip() for o in origins_str.split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"], allow_headers=["Content-Type", "X-API-Key", "Authorization"])

# ── Error handling + logging middleware ─────────────────────────────────
setup_error_handling(app)

# ── Routers ───────────────────────────────────────────────────────────────
app.include_router(chat_router)
app.include_router(config_router)
app.include_router(sheets_router)


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
