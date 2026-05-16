from fastapi import APIRouter

from app.ai_engine import OllamaEngine
from app.db import check_database_connection
from app.models.responses import HealthResponse

router = APIRouter()
ollama_engine = OllamaEngine()


@router.post("/health", response_model=HealthResponse)
def health_check():
    db_status = check_database_connection()
    ollama_status = ollama_engine.check_health()

    overall = (
        "healthy"
        if db_status.get("status") == "healthy" and ollama_status.get("status") == "healthy"
        else "degraded"
    )

    return HealthResponse(
        success=overall == "healthy",
        status=overall,
        database=db_status,
        ollama=ollama_status,
    )
