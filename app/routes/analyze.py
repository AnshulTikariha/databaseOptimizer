from fastapi import APIRouter, HTTPException

from app.logger import logger
from app.models.responses import AnalysisResponse
from app.services.analyzer_service import AnalyzerService

router = APIRouter()
analyzer_service = AnalyzerService()


@router.get("/analyze", response_model=AnalysisResponse)
def analyze_database():
    try:
        result = analyzer_service.analyze_schema()
        return AnalysisResponse(
            success=True,
            analysis=result["analysis"],
            schema_summary=result["schema_summary"],
        )
    except RuntimeError as exc:
        logger.error("Ollama error during analysis: %s", exc)
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.error("Analysis failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"Analysis failed: {exc}") from exc
