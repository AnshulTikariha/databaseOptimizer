from fastapi import APIRouter, HTTPException

from app.logger import logger
from app.models.requests import GenerateSqlRequest
from app.models.responses import GenerateSqlResponse
from app.services.sql_service import SqlService

router = APIRouter()
sql_service = SqlService()


@router.post("/generate-sql", response_model=GenerateSqlResponse)
def generate_sql(request: GenerateSqlRequest):
    try:
        result = sql_service.generate_sql(request.prompt)
        return GenerateSqlResponse(
            success=True,
            generated_sql=result["generated_sql"],
            explanation=result["explanation"],
        )
    except RuntimeError as exc:
        logger.error("Ollama error during SQL generation: %s", exc)
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.error("SQL generation failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"SQL generation failed: {exc}") from exc
