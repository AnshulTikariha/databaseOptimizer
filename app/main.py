from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.logger import logger
from app.routes import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("AI Database Analyzer starting up")
    yield
    logger.info("AI Database Analyzer shutting down")


app = FastAPI(
    title="AI Database Analyzer",
    description="Analyze MySQL schemas and optimize queries using Ollama Gemma 4",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled error on %s %s: %s", request.method, request.url.path, exc)
    return JSONResponse(
        status_code=500,
        content={"success": False, "message": "Internal server error", "detail": str(exc)},
    )


@app.get("/")
def root():
    return {
        "name": "AI Database Analyzer",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "schema": "GET /schema",
            "analyze": "GET /analyze",
            "optimize": "POST /optimize-query",
            "generate_sql": "POST /generate-sql",
            "health": "POST /health",
        },
    }
