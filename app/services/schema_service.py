from __future__ import annotations

from __future__ import annotations

import re
from typing import Any

from app.schema_reader import SchemaReader


class SchemaService:
    def __init__(self):
        self.reader = SchemaReader()

    def get_schema(self) -> dict[str, Any]:
        return self.reader.read_full_schema()

    def get_schema_text(self) -> str:
        schema = self.get_schema()
        return self.reader.schema_to_text(schema)

    def get_compact_schema_text(self, sql: str | None = None) -> str:
        schema = self.get_schema()
        table_names = self._extract_table_names(sql) if sql else None
        return self.reader.schema_to_compact_text(schema, table_names)

    def _extract_table_names(self, sql: str) -> list[str]:
        pattern = r"(?:FROM|JOIN|INTO|UPDATE)\s+`?(\w+)`?"
        return list(dict.fromkeys(re.findall(pattern, sql, re.IGNORECASE)))

    def get_schema_summary(self, schema: dict[str, Any] | None = None) -> dict[str, Any]:
        if schema is None:
            schema = self.get_schema()
        return {
            "database": schema.get("database"),
            "table_count": schema.get("table_count"),
            "tables": [t["name"] for t in schema.get("tables", [])],
            "relationship_count": len(schema.get("relationships", [])),
        }
