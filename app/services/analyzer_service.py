from typing import Any

from app.ai_engine import OllamaEngine
from app.prompts import QUERY_OPTIMIZATION_PROMPT, SCHEMA_ANALYSIS_PROMPT
from app.services.schema_service import SchemaService


class AnalyzerService:
    def __init__(self):
        self.schema_service = SchemaService()
        self.ai_engine = OllamaEngine()

    def analyze_schema(self) -> dict[str, Any]:
        schema = self.schema_service.get_schema()
        schema_text = self.schema_service.reader.schema_to_text(schema)
        prompt = SCHEMA_ANALYSIS_PROMPT.format(schema_text=schema_text)
        analysis = self.ai_engine.generate(prompt)
        return {
            "analysis": analysis,
            "schema_summary": self.schema_service.get_schema_summary(schema),
        }

    def optimize_query(self, sql: str) -> dict[str, str]:
        schema_text = self.schema_service.get_compact_schema_text(sql)
        prompt = QUERY_OPTIMIZATION_PROMPT.format(
            schema_text=schema_text,
            sql_query=sql.strip(),
        )
        suggestions = self.ai_engine.generate(prompt, num_predict=512)
        return {
            "original_query": sql.strip(),
            "suggestions": suggestions,
        }
