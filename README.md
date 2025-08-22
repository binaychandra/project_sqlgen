# SQLGen (Text-to-SQL with Azure OpenAI + LangChain + Streamlit)

Goal: Convert business / report mapping requirements plus table schemas + transformation rules into validated, executable SQL.

## High-Level Architecture

Layers:
1. Data Ingestion: Load schemas, report mapping specs, sample data.
2. Representation: Normalize schema metadata (tables, columns, data types, PK/FK, semantics, business tags).
3. Prompt Construction: Dynamic assembly of system + schema + mapping + conversation context.
4. Reasoning Pipeline:
   - Intent Understanding
   - Field / Metric Mapping
   - Transformation Plan Draft
   - Plan Validation & Gap Detection
   - SQL Synthesis
   - SQL Validation (parse + lightweight execution / explain if possible)
5. UI (Streamlit): Chat-style interface with streaming tokens & plan transparency.

## Folder Structure
```
src/
  app/                # Streamlit entrypoints
  core/               # Core domain models & abstractions
  data/               # Static input data (schemas, mappings) - not prod secrets
    schemas/
    mappings/
  prompts/            # Prompt templates
  services/           # LLM, vector store, SQL validator, retrieval
  pipelines/          # Multi-step orchestration chains
  utils/              # Helpers (logging, timing, cache)
infra/                # (Optional) IaC / deployment assets
scripts/              # Setup helpers
.tests/               # Tests
```

## Environment Variables (.env)
Copy `.env.example` to `.env` and fill values:
```
AZURE_OPENAI_ENDPOINT=...
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_DEPLOYMENT=gpt-4o-sql
AZURE_OPENAI_API_VERSION=2024-05-01-preview
MODEL_TEMPERATURE=0.1
SQL_TARGET_DIALECT=ANSI
```

## OneDrive / Filesystem Note
If this repo is inside a synced OneDrive folder, hardlinks may fail during dependency install. The provided `scripts/setup_env.ps1` forces copy mode and falls back to manual installs. For best reliability, place the project outside OneDrive or disable syncing for the `.venv` directory.

## Quickstart
```
# PowerShell
./scripts/setup_env.ps1
Copy-Item .env.example .env
# edit .env with your Azure OpenAI credentials
streamlit run src/app/main_app.py
```

## Next Steps
- Implement actual schema loader (from DB information_schema) & caching.
- Add vector retrieval for large schemas (table summary embeddings).
- Add SQL execution sandbox / dry-run.
- Add guardrail for PII columns.
- Add follow-up Q/A refinement loop.
- Add SQL lint & heuristic validator.

## License
TBD
