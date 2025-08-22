from __future__ import annotations
from pathlib import Path
from typing import List
import yaml
from core.models import MappingRule

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "mappings"

# Placeholder loader: each YAML file lists mapping rules

def load_mappings() -> List[MappingRule]:
    items: List[MappingRule] = []
    if not DATA_DIR.exists():
        return items
    for path in DATA_DIR.glob("*.yml"):
        with path.open("r", encoding="utf-8") as f:
            raw = yaml.safe_load(f)
        for r in raw.get("rules", []):
            items.append(MappingRule(**r))
    return items
