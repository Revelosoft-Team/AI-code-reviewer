
from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.routes.webhook import router as webhook_router
from database.database import init_db
from database import models


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="AI Code Reviewer Agent",
    description="Automated AI-powered GitHub code review",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/")
async def home():
    return {
        "message": "AI Code Reviewer Agent is running"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "ai-code-reviewer"
    }


app.include_router(webhook_router, prefix="/api")
