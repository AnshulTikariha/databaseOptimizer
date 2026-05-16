import re

from app.ai_engine import OllamaEngine
from app.prompts import NATURAL_LANGUAGE_SQL_PROMPT
from app.services.schema_service import SchemaService


class SqlService:
    def __init__(self):
        self.schema_service = SchemaService()
        self.ai_engine = OllamaEngine()

    def generate_sql(self, user_prompt: str) -> dict[str, str]:
        schema_text = self.schema_service.get_schema_text()
        prompt = NATURAL_LANGUAGE_SQL_PROMPT.format(
            schema_text=schema_text,
            user_request=user_prompt.strip(),
        )
        raw_response = self.ai_engine.generate(prompt)
        sql, explanation = self._parse_sql_response(raw_response)
        return {
            "generated_sql": sql,
            "explanation": explanation,
        }

    def _parse_sql_response(self, response: str) -> tuple[str, str]:
        code_blocks = re.findall(r"```(?:sql)?\s*([\s\S]*?)```", response, re.IGNORECASE)
        if code_blocks:
            sql = code_blocks[0].strip()
            explanation = response.replace(f"```sql\n{code_blocks[0]}```", "").strip()
            explanation = explanation.replace(f"```\n{code_blocks[0]}```", "").strip()
            return sql, explanation

        lines = response.strip().split("\n")
        sql_lines = []
        explanation_lines = []
        in_sql = False

        for line in lines:
            upper = line.strip().upper()
            if upper.startswith(("SELECT", "INSERT", "UPDATE", "DELETE", "WITH", "CREATE")):
                in_sql = True
            if in_sql and (upper.startswith(("SELECT", "INSERT", "UPDATE", "DELETE", "WITH")) or sql_lines):
                if line.strip() and not line.strip().startswith("--") and len(explanation_lines) == 0:
                    sql_lines.append(line)
                elif sql_lines and not upper.startswith(("THE", "THIS", "NOTE", "EXPLANATION")):
                    if ";" in line or (sql_lines and line.strip() == ""):
                        sql_lines.append(line)
                        in_sql = False
                    else:
                        sql_lines.append(line)
                else:
                    explanation_lines.append(line)
            else:
                explanation_lines.append(line)

        sql = "\n".join(sql_lines).strip() if sql_lines else response.strip()
        explanation = "\n".join(explanation_lines).strip()
        return sql, explanation
