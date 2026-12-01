"""FastAPI application entry point.

Run with:  uvicorn app.main:app --reload   (from the backend/ directory)
Interactive docs appear at http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes import router
from .config import settings

app = FastAPI(title=settings.app_title, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "service": settings.app_title,
        "docs": "/docs",
        "endpoints": ["/route", "/geocode", "/reverse", "/health"],
    }


@app.get("/health")
def health():
    return {"status": "ok"}
