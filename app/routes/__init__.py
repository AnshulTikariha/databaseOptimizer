from fastapi import APIRouter

from app.routes import analyze, generate_sql, optimize, schema, health

api_router = APIRouter()

api_router.include_router(schema.router, tags=["Schema"])
api_router.include_router(analyze.router, tags=["Analysis"])
api_router.include_router(optimize.router, tags=["Optimization"])
api_router.include_router(generate_sql.router, tags=["SQL Generation"])
api_router.include_router(health.router, tags=["Health"])
