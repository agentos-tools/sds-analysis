"""
SDS-Analysis - Stock Analysis Web Service
Main application entry point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os

from app.api import positions, watchlist, stocks, charts, analysis
from app.models.database import init_db

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    yield
    # Shutdown


app = FastAPI(
    title="SDS-Analysis",
    description="Stock Analysis & Simulation Trading System",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "static")
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Include routers
app.include_router(positions.router, prefix="/api", tags=["Positions"])
app.include_router(watchlist.router, prefix="/api", tags=["Watchlist"])
app.include_router(stocks.router, prefix="/api", tags=["Stocks"])
app.include_router(charts.router, prefix="/api", tags=["Charts"])
app.include_router(analysis.router, prefix="/api", tags=["Analysis"])


@app.get("/")
async def root():
    return {"message": "SDS-Analysis API", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "ok"}
