from fastapi import APIRouter, HTTPException

from app.logger import logger
from app.models.responses import SchemaResponse
from app.services.schema_service import SchemaService

router = APIRouter()
schema_service = SchemaService()


@router.get("/schema", response_model=SchemaResponse)
def get_schema():
    try:
        schema = schema_service.get_schema()
        return SchemaResponse(success=True, data=schema)
    except Exception as exc:
        logger.error("Failed to fetch schema: %s", exc)
        raise HTTPException(status_code=500, detail=f"Failed to read schema: {exc}") from exc
