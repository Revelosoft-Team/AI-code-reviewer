
from contextlib import asynccontextmanager
from backend.routes.dashboard import router as dashboard_router
from fastapi.middleware.cors import CORSMiddleware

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

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "PATCH"],
    allow_headers=["*"],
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

app.include_router(dashboard_router, prefix="/api/dashboard")
