from __future__ import annotations

from typing import Any

from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

from app.db import get_engine
from app.logger import logger


class SchemaReader:
    def __init__(self, engine: Engine | None = None):
        self.engine = engine or get_engine()
        self.inspector = inspect(self.engine)

    def read_full_schema(self) -> dict[str, Any]:
        try:
            tables = self.inspector.get_table_names()
            schema: dict[str, Any] = {
                "database": self._get_database_name(),
                "table_count": len(tables),
                "tables": [],
            }

            for table_name in tables:
                schema["tables"].append(self._read_table(table_name))

            schema["relationships"] = self._build_relationships(schema["tables"])
            return schema
        except SQLAlchemyError as exc:
            logger.error("Failed to read schema: %s", exc)
            raise

    def _get_database_name(self) -> str:
        with self.engine.connect() as conn:
            result = conn.execute(text("SELECT DATABASE()"))
            row = result.fetchone()
            return row[0] if row and row[0] else "unknown"

    def _read_table(self, table_name: str) -> dict[str, Any]:
        columns = self.inspector.get_columns(table_name)
        indexes = self.inspector.get_indexes(table_name)
        pk = self.inspector.get_pk_constraint(table_name)
        foreign_keys = self.inspector.get_foreign_keys(table_name)
        unique_constraints = self.inspector.get_unique_constraints(table_name)

        return {
            "name": table_name,
            "columns": [
                {
                    "name": col["name"],
                    "type": str(col["type"]),
                    "nullable": col.get("nullable", True),
                    "default": str(col["default"]) if col.get("default") is not None else None,
                    "autoincrement": col.get("autoincrement", False),
                    "comment": col.get("comment"),
                }
                for col in columns
            ],
            "primary_key": pk.get("constrained_columns", []),
            "indexes": [
                {
                    "name": idx.get("name"),
                    "columns": idx.get("column_names", []),
                    "unique": idx.get("unique", False),
                }
                for idx in indexes
            ],
            "foreign_keys": [
                {
                    "name": fk.get("name"),
                    "constrained_columns": fk.get("constrained_columns", []),
                    "referred_table": fk.get("referred_table"),
                    "referred_columns": fk.get("referred_columns", []),
                }
                for fk in foreign_keys
            ],
            "unique_constraints": [
                {
                    "name": uc.get("name"),
                    "columns": uc.get("column_names", []),
                }
                for uc in unique_constraints
            ],
            "row_count": self._get_row_count(table_name),
        }

    def _get_row_count(self, table_name: str) -> int | None:
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(f"SELECT COUNT(*) FROM `{table_name}`"))
                row = result.fetchone()
                return int(row[0]) if row else None
        except SQLAlchemyError:
            logger.warning("Could not fetch row count for table %s", table_name)
            return None

    def _build_relationships(self, tables: list[dict[str, Any]]) -> list[dict[str, Any]]:
        relationships = []
        for table in tables:
            for fk in table.get("foreign_keys", []):
                relationships.append(
                    {
                        "from_table": table["name"],
                        "from_columns": fk["constrained_columns"],
                        "to_table": fk["referred_table"],
                        "to_columns": fk["referred_columns"],
                        "constraint": fk.get("name"),
                    }
                )
        return relationships

    def schema_to_text(self, schema: dict[str, Any]) -> str:
        lines: list[str] = [
            f"Database: {schema.get('database', 'unknown')}",
            f"Tables: {schema.get('table_count', 0)}",
            "",
        ]

        for table in schema.get("tables", []):
            lines.append(f"TABLE: {table['name']} (rows: {table.get('row_count', 'N/A')})")
            lines.append("  Columns:")
            for col in table.get("columns", []):
                nullable = "NULL" if col["nullable"] else "NOT NULL"
                pk_marker = " [PK]" if col["name"] in table.get("primary_key", []) else ""
                lines.append(f"    - {col['name']}: {col['type']} {nullable}{pk_marker}")

            if table.get("indexes"):
                lines.append("  Indexes:")
                for idx in table["indexes"]:
                    unique = "UNIQUE " if idx.get("unique") else ""
                    lines.append(f"    - {unique}{idx['name']}: ({', '.join(idx['columns'])})")

            if table.get("foreign_keys"):
                lines.append("  Foreign Keys:")
                for fk in table["foreign_keys"]:
                    cols = ", ".join(fk["constrained_columns"])
                    ref_cols = ", ".join(fk["referred_columns"])
                    lines.append(
                        f"    - {cols} -> {fk['referred_table']}({ref_cols})"
                    )
            lines.append("")

        if schema.get("relationships"):
            lines.append("RELATIONSHIPS:")
            for rel in schema["relationships"]:
                lines.append(
                    f"  {rel['from_table']}.{','.join(rel['from_columns'])} "
                    f"-> {rel['to_table']}.{','.join(rel['to_columns'])}"
                )

        return "\n".join(lines)

    def schema_to_compact_text(
        self, schema: dict[str, Any], table_names: list[str] | None = None
    ) -> str:
        lines: list[str] = [f"Database: {schema.get('database', 'unknown')}", ""]
        tables = schema.get("tables", [])

        if table_names:
            names_lower = {n.lower() for n in table_names}
            tables = [t for t in tables if t["name"].lower() in names_lower]
            if not tables:
                tables = schema.get("tables", [])

        for table in tables:
            cols = ", ".join(
                f"{c['name']}:{c['type']}" + ("[PK]" if c["name"] in table.get("primary_key", []) else "")
                for c in table.get("columns", [])
            )
            idxs = ", ".join(
                f"{','.join(i['columns'])}" for i in table.get("indexes", [])
            ) or "none"
            lines.append(f"{table['name']}({cols}) indexes:[{idxs}]")

        return "\n".join(lines)
