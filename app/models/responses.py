from typing import Any

from pydantic import BaseModel, Field


class ApiResponse(BaseModel):
    success: bool = True
    message: str = "OK"


class SchemaResponse(BaseModel):
    success: bool = True
    data: dict[str, Any]


class AnalysisResponse(BaseModel):
    success: bool = True
    analysis: str
    schema_summary: dict[str, Any] = Field(default_factory=dict)


class OptimizeQueryResponse(BaseModel):
    success: bool = True
    original_query: str
    suggestions: str


class GenerateSqlResponse(BaseModel):
    success: bool = True
    generated_sql: str
    explanation: str = ""


class HealthResponse(BaseModel):
    success: bool = True
    status: str
    database: dict[str, Any]
    ollama: dict[str, Any]
