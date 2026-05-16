from fastapi import APIRouter, HTTPException

from app.logger import logger
from app.models.requests import OptimizeQueryRequest
from app.models.responses import OptimizeQueryResponse
from app.services.analyzer_service import AnalyzerService

router = APIRouter()
analyzer_service = AnalyzerService()


@router.post("/optimize-query", response_model=OptimizeQueryResponse)
def optimize_query(request: OptimizeQueryRequest):
    try:
        result = analyzer_service.optimize_query(request.sql)
        return OptimizeQueryResponse(
            success=True,
            original_query=result["original_query"],
            suggestions=result["suggestions"],
        )
    except RuntimeError as exc:
        logger.error("Ollama error during optimization: %s", exc)
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.error("Query optimization failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"Optimization failed: {exc}") from exc
