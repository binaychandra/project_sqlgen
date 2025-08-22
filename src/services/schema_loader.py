from __future__ import annotations
from pathlib import Path
from typing import List
import yaml
from core.models import TableSchema, TableColumn

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "schemas"

# Placeholder: load *.yml files each defining a table

def load_schemas() -> List[TableSchema]:
    schemas: List[TableSchema] = []
    if not DATA_DIR.exists():
        return schemas
    for path in DATA_DIR.glob("*.yml"):
        with path.open("r", encoding="utf-8") as f:
            raw = yaml.safe_load(f)
        columns = [TableColumn(**c) for c in raw.get("columns", [])]
        schemas.append(TableSchema(
            name=raw["name"],
            columns=columns,
            primary_key=raw.get("primary_key"),
            foreign_keys=raw.get("foreign_keys"),
            description=raw.get("description"),
        ))
    return schemas

def summarize_schema(schemas: List[TableSchema]) -> str:
    parts = []
    for t in schemas:
        col_str = ", ".join(f"{c.name}:{c.data_type}" for c in t.columns[:18])
        if len(t.columns) > 18:
            col_str += " ..."
        parts.append(f"{t.name}({col_str})")
    return " | ".join(parts)
