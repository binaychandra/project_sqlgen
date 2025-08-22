import os
import sys
import io
import json
import zipfile
import shutil
from pathlib import Path
from typing import Optional
from sqlfluff import fix

import streamlit as st

# Ensure project root src is on path when running via `streamlit run src/app/main_app.py`
CURRENT_DIR = os.path.dirname(__file__)
SRC_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, os.pardir))
if SRC_ROOT not in sys.path:
    sys.path.insert(0, SRC_ROOT)

# Data folder path for persistent storage
DATA_FOLDER = Path(SRC_ROOT) / "data"
DATA_FOLDER.mkdir(exist_ok=True)

# Optional: try to import pipeline for real SQL generation
try:
    from pipelines.text2sql_pipeline import build_text2sql_pipeline  # type: ignore
    _HAS_PIPELINE = True
except Exception:
    build_text2sql_pipeline = None  # type: ignore
    _HAS_PIPELINE = False

st.set_page_config(page_title="Text-to-SQL Generator", layout="wide")

# Session state
if "generated_sql" not in st.session_state:
    st.session_state.generated_sql = ""
if "file_stats" not in st.session_state:
    st.session_state.file_stats = {}
if "rulebook_exists" not in st.session_state:
    st.session_state.rulebook_exists = False
if "show_rulebook_upload" not in st.session_state:
    st.session_state.show_rulebook_upload = False

# Small badge about pipeline availability
badge = "🟢 Pipeline ready" if _HAS_PIPELINE else "🟡 Demo mode (no pipeline)"
st.markdown(
    f"""
    <div style="
        display:flex;align-items:center;justify-content:space-between;gap:.5rem;
        padding:.35rem .6rem;margin:.2rem 0;border-radius:10px;
        background:linear-gradient(90deg,#0ea5e9,#22c55e);color:#fff;
        box-shadow:0 1px 2px rgba(0,0,0,.06);">
      <div style="display:flex;align-items:center;gap:.5rem;">
        <span style="font-size:.95rem;">⚡</span>
        <strong style="font-size:.9rem;">TransformationRules to SQL</strong>
        <span style="opacity:.9;font-size:.85rem;">Upload files and press Submit</span>
      </div>
      <span style="
        background:rgba(255,255,255,.18);
        border:1px solid rgba(255,255,255,.25);
        padding:.15rem .5rem;border-radius:999px;
        font-size:.78rem;white-space:nowrap;">{badge}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

def _filesize_kb(file_bytes: bytes) -> float:
    return round(len(file_bytes) / 1024.0, 2)

def _check_rulebook_exists() -> bool:
    """Check if rulebook file exists in data folder"""
    for ext in ['.xlsx', '.xls', '.csv']:
        if (DATA_FOLDER / f"rulebook{ext}").exists():
            return True
    return False

def _get_existing_rulebook_path() -> Optional[Path]:
    """Get path to existing rulebook file"""
    for ext in ['.xlsx', '.xls', '.csv']:
        path = DATA_FOLDER / f"rulebook{ext}"
        if path.exists():
            return path
    return None

def _save_rulebook_to_data(uploaded_file) -> bool:
    """Save uploaded rulebook to data folder"""
    try:
        # Remove any existing rulebook files
        for ext in ['.xlsx', '.xls', '.csv']:
            existing_path = DATA_FOLDER / f"rulebook{ext}"
            if existing_path.exists():
                existing_path.unlink()
        
        # Save new file with original extension
        file_ext = Path(uploaded_file.name).suffix
        new_path = DATA_FOLDER / f"rulebook{file_ext}"
        new_path.write_bytes(uploaded_file.getvalue())
        return True
    except Exception:
        return False

def _safe_read_df(upload, ext: str):
    import pandas as pd  # pandas is part of project deps
    try:
        if ext.lower() == ".csv":
            return pd.read_csv(upload)
        if ext.lower() in (".xlsx", ".xls"):
            return pd.read_excel(upload)
    except Exception:
        return None
    return None

def _stats_for_upload(label: str, upload) -> dict:
    stats = {"label": label}
    if not upload:
        return stats
    name = upload.name
    data = upload.getvalue()
    ext = os.path.splitext(name)[1].lower()
    stats.update({
        "filename": name,
        "size_kb": _filesize_kb(data),
        "type": ext.lstrip("."),
    })
    if ext == ".json":
        try:
            obj = json.loads(data.decode("utf-8"))
            if isinstance(obj, list):
                stats["records"] = len(obj)
            elif isinstance(obj, dict):
                stats["keys"] = len(obj.keys())
        except Exception:
            pass
    else:
        df = _safe_read_df(io.BytesIO(data), ext)
        if df is not None:
            stats["rows"] = int(df.shape[0])
            stats["columns"] = int(df.shape[1])
    return stats

def _generate_sql(mapping_file, rulebook_file=None) -> str:
    if not _HAS_PIPELINE or build_text2sql_pipeline is None:
        return "-- SQL generation pipeline not available. Showing placeholder.\nSELECT 1 AS placeholder;"
    try:
        tmp_dir = Path.cwd() / ".tmp_uploads"
        tmp_dir.mkdir(exist_ok=True)
        map_path: Optional[Path] = None
        rule_path: Optional[Path] = None
        
        if mapping_file is not None:
            map_path = tmp_dir / f"mapping_{mapping_file.name}"
            map_path.write_bytes(mapping_file.getvalue())
        
        # Use uploaded rulebook or existing one from data folder
        if rulebook_file is not None:
            rule_path = tmp_dir / f"rulebook_{rulebook_file.name}"
            rule_path.write_bytes(rulebook_file.getvalue())
        else:
            # Use existing rulebook from data folder
            existing_rulebook = _get_existing_rulebook_path()
            if existing_rulebook:
                rule_path = existing_rulebook
        
        dict_final_query = build_text2sql_pipeline(  # type: ignore
            report_mapping_file=map_path if map_path else Path(""),
            rule_book_file=rule_path if rule_path else Path(""),
        )
        if isinstance(dict_final_query, (dict)):
            return (dict_final_query)
        return "-- No SQL generated."
    except Exception as e:
        return f"-- SQL generation failed: {e}\nSELECT 0 AS failed;"

# Two-column layout (compact)
left, right = st.columns([1, 2])

with left:
    st.subheader("Inputs")
    mapping_upload = st.file_uploader(
        "Report Mapping (CSV/XLSX)", type=["csv", "xlsx", "xls"], key="mapping_upload"
    )
    
    # Check if rulebook exists on page load
    st.session_state.rulebook_exists = _check_rulebook_exists()
    
    # Rulebook section
    st.markdown("**Rule Book**")
    
    if st.session_state.rulebook_exists:
        existing_path = _get_existing_rulebook_path()
        filename = existing_path.name if existing_path else "rulebook"
        
        col1, col2 = st.columns([3, 1])
        with col1:
            st.success(f"✅ Rule book found: {filename}")
        with col2:
            if st.button("Update", type="secondary", key="update_rulebook"):
                st.session_state.show_rulebook_upload = True
    else:
        st.warning("⚠️ No rule book found. Please upload one.")
        st.session_state.show_rulebook_upload = True
    
    # Show upload widget when needed
    rulebook_upload = None
    if st.session_state.show_rulebook_upload:
        rulebook_upload = st.file_uploader(
            "Upload Rule Book (CSV/XLSX)", 
            type=["csv", "xlsx", "xls"], 
            key="rulebook_upload"
        )
        
        # Save button when file is uploaded
        if rulebook_upload:
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Save Rule Book", type="primary"):
                    if _save_rulebook_to_data(rulebook_upload):
                        st.session_state.rulebook_exists = True
                        st.session_state.show_rulebook_upload = False
                        st.success("Rule book saved successfully!")
                        st.rerun()
                    else:
                        st.error("Failed to save rule book")
            with col2:
                if st.button("Cancel"):
                    st.session_state.show_rulebook_upload = False
                    st.rerun()
    
    submitted = st.button("Submit", type="primary")

    # On submit, process and show compact success messages
    if submitted:
        if not mapping_upload:
            st.warning("Please upload report mapping file.")
        elif not st.session_state.rulebook_exists and not rulebook_upload:
            st.warning("Please upload or save a rule book file.")
        else:
            stats1 = _stats_for_upload("Report Mapping", mapping_upload)
            st.session_state.file_stats = {"mapping": stats1}
            
            with st.spinner("Generating SQL…"):
                # Use uploaded rulebook if available, otherwise use existing one
                st.session_state.generated_sql = _generate_sql(mapping_upload, rulebook_upload)
            
            # Success message listing tables from generated SQL dict
            gen = st.session_state.generated_sql
            if isinstance(gen, dict) and gen:
                table_list = ", ".join(map(str, gen.keys()))
                st.success(
                    f"Successfully generated queries for tables {table_list}."
                )

with right:
    st.subheader("SQL Output")
    # Render tabs based on output type: dict -> keys as tab names; list -> Query N; str -> single
    generated = st.session_state.generated_sql

    # def _format_sql(s: str) -> str:
    #     try:
    #         import sqlparse
    #         return sqlparse.format(s, reindent=True, keyword_case="upper") if isinstance(s, str) and s.strip() else (s or "")
    #     except Exception:
    #         return s or ""

    def _format_sql(query: str) -> str:
        if not query.strip():
            return ""
        try:
            formatted = fix(
                query,
                dialect="ansi",  # or "postgres", "mysql", etc.
            )
            return formatted
        except Exception as e:
            st.error(f"SQL formatting failed: {e}")
            return query  # fallback

    if isinstance(generated, dict) and generated:
        # Dict: keys are table names; values are queries
        keys = [str(k) for k in generated.keys()]
        tabs = st.tabs(keys)
        for k, tab in zip(keys, tabs):
            with tab:
                st.code(_format_sql(generated.get(k, "")), language="sql")
        # Build ZIP with key-based filenames
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            for k in keys:
                zf.writestr(f"{k}.sql", _format_sql(generated.get(k, "")))
        st.download_button(
            label="Download all Queries (ZIP)",
            data=buf.getvalue(),
            file_name="queries.zip",
            mime="application/zip",
            use_container_width=True,
        )

    else:
        # List/tuple or single string
        if isinstance(generated, (list, tuple)):
            queries = [q for q in generated if isinstance(q, str) and q.strip()]
        elif isinstance(generated, str):
            queries = [generated] if generated.strip() else []
        else:
            queries = []

        if not queries:
            st.code("-- No SQL yet --", language="sql")
        else:
            tabs = st.tabs([f"Query {i+1}" for i in range(len(queries))])
            for i, tab in enumerate(tabs):
                with tab:
                    st.code(_format_sql(queries[i]), language="sql")
            # Build ZIP with one .sql file per query
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
                for i, q in enumerate(queries, start=1):
                    zf.writestr(f"query_{i}.sql", _format_sql(q))
            st.download_button(
                label="Download Queries (ZIP)",
                data=buf.getvalue(),
                file_name="queries.zip",
                mime="application/zip",
                use_container_width=True,
            )