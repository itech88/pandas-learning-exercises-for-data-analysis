"""
main.py
FastAPI application for the Pandas Learning Platform.

Start:
    uvicorn backend.main:app --reload --port 8000

Or from the pandas-platform/ root:
    uvicorn backend.main:app --reload --port 8000
"""

from pathlib import Path

import pandas as pd
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend import executor
from backend.routers import execute, lessons

DATA_DIR = Path(__file__).parent.parent / "data"

app = FastAPI(
    title="Pandas Learning Platform API",
    description="Backend for the interactive pandas tutorial platform.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def load_datasets():
    """Load all datasets once at startup and inject into the executor namespace."""
    print("Loading datasets…")

    coffee = pd.read_csv(DATA_DIR / "coffee.csv")
    bios = pd.read_csv(DATA_DIR / "bios.csv")
    noc = pd.read_csv(DATA_DIR / "noc_regions.csv")
    results = pd.read_parquet(DATA_DIR / "results.parquet")

    executor.SHARED_DATA.update({
        "coffee": coffee,
        "bios": bios,
        "noc_regions": noc,
        "results": results,
    })

    print(f"  coffee:      {coffee.shape}")
    print(f"  bios:        {bios.shape}")
    print(f"  noc_regions: {noc.shape}")
    print(f"  results:     {results.shape}")
    print("Datasets ready.")


app.include_router(execute.router, prefix="/api", tags=["Execute"])
app.include_router(lessons.router, prefix="/api", tags=["Lessons"])


@app.get("/", tags=["Health"])
def health():
    return {"status": "ok", "service": "Pandas Learning Platform", "version": "1.0.0"}
