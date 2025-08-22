from __future__ import annotations
from typing import List
from pydantic import BaseModel
from langchain_community.utilities import SQLDatabase
from typing import List, TypedDict, Annotated

class QueryOutput(TypedDict):
    """Generated SQL query."""
    query: Annotated[str, ..., "Syntactically valid SQL query."]    

def get_schema(tblname: List[str]) -> str:
    database = "database_ki.db"
    db = SQLDatabase.from_uri(f"sqlite:///src/data/{database}")
    lst_schemas: List[str] = []
    for item in tblname:
        schema = db.get_table_info([item])
        lst_schemas.append(f"Schema of {item}: {schema}")
    return "\n".join(lst_schemas)