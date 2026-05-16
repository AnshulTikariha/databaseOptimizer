from pydantic import BaseModel, Field


class OptimizeQueryRequest(BaseModel):
    sql: str = Field(..., min_length=1, description="SQL query to optimize")

    model_config = {"json_schema_extra": {"example": {"sql": "SELECT * FROM users WHERE email = 'test@example.com'"}}}


class GenerateSqlRequest(BaseModel):
    prompt: str = Field(..., min_length=3, description="Natural language description of the desired SQL")

    model_config = {
        "json_schema_extra": {
            "example": {"prompt": "Get all users who registered in the last 30 days with their order count"}
        }
    }
