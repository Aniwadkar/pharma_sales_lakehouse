# src/etl/load_raw_data.py

import os
import sys
from glob import glob
from contextlib import closing
import re
import csv
from typing import List, Optional

from sqlalchemy import text
from src.db.connection import engine  # your existing engine factory

# ------------------------------------------------------------
# CONFIG
# ------------------------------------------------------------
RAW_DATA_DIR = os.getenv(
    "RAW_DATA_DIR",
    os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "raw")
)

# Optional: only if you really want to flush to stg_sales_raw (for true sales CSVs)
ENABLE_SALES_FLUSH = os.getenv("ENABLE_SALES_FLUSH", "0") == "1"   # default OFF
SALES_FILE_PREFIX = os.getenv("SALES_FILE_PREFIX", "sales_").lower()  # only files starting with this will flush

# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------
def _fail(msg: str, code: int = 1):
    print(f"[ERROR] {msg}")
    sys.exit(code)

def sanitize_col(name: str) -> str:
    """Make a safe SQL column name (snake_case, no leading digits)."""
    name = name.strip().lower()
    name = re.sub(r"[^\w]+", "_", name)
    name = re.sub(r"^(\d)", r"c_\1", name)
    name = re.sub(r"_+", "_", name).strip("_")
    return name or "col"

def discover_csvs(raw_dir: str):
    """Find all CSVs under raw_dir (recursive)."""
    pattern1 = os.path.join(raw_dir, "*.csv")
    pattern2 = os.path.join(raw_dir, "**", "*.csv")
    files = sorted(set(glob(pattern1, recursive=False)) | set(glob(pattern2, recursive=True)))
    return files

def read_csv_header(path: str) -> List[str]:
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
    return header or []

def ensure_schema(engine, schema: str):
    with engine.begin() as conn:
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {schema};"))

def ensure_auto_buffer_table(engine, table_name: str, csv_header: List[str]) -> List[str]:
    """Create a TEXT buffer table whose columns match the CSV header."""
    ensure_schema(engine, "stg")
    cols = [sanitize_col(c) for c in csv_header]
    col_defs = ",\n  ".join(f"{c} text" for c in cols)

    ddl = f"""
    CREATE TABLE IF NOT EXISTS stg.{table_name} (
      {col_defs},
      _file_name   text,
      _ingested_at timestamp DEFAULT now()
    );
    """
    with engine.begin() as conn:
        conn.execute(text(ddl))
    return cols

def table_exists(engine, schema: str, name: str) -> bool:
    sql = """
    SELECT 1
    FROM information_schema.tables
    WHERE table_schema = :schema AND table_name = :name
    LIMIT 1
    """
    with engine.connect() as conn:
        row = conn.execute(text(sql), {"schema": schema, "name": name}).fetchone()
        return row is not None

# ------------------------------------------------------------
# COPY loader (auto-buffer)
# ------------------------------------------------------------
def copy_chunk(engine, csv_path: str, file_name: Optional[str] = None):
    """
    AUTO mode: make a buffer table that matches the CSV header (all TEXT), then COPY.
    Table name is derived from file name: e.g., pharma-data.csv -> stg.buf_pharma_data
    """
    header = read_csv_header(csv_path)
    if not header:
        raise RuntimeError(f"No header found in CSV: {csv_path}")

    base = os.path.splitext(os.path.basename(csv_path))[0]
    table = f"buf_{sanitize_col(base)}"   # e.g., stg.buf_pharma_data
    cols = ensure_auto_buffer_table(engine, table, header)

    # Build COPY column list (only CSV columns, not _file_name)
    copy_cols = ", ".join(cols)

    conn = engine.raw_connection()
    try:
        with closing(conn.cursor()) as cur, open(csv_path, "r", encoding="utf-8") as f:
            cur.copy_expert(
                f"""
                COPY stg.{table} ({copy_cols})
                FROM STDIN WITH (FORMAT CSV, HEADER)
                """,
                f,
            )

        # Set _file_name AFTER COPY (since CSV has no _file_name column)
        with closing(conn.cursor()) as cur2:
            cur2.execute(
                f"UPDATE stg.{table} SET _file_name = %s WHERE _file_name IS NULL",
                (file_name or os.path.basename(csv_path),),
            )

        conn.commit()
        print(f"[OK] COPIED into stg.{table} (auto buffer)")
    finally:
        conn.close()

    return table, cols

def flush_buffer_to_sales(engine, *, rounding: str = "round"):
    """
    Move data from stg.stg_sales_raw_load (TEXT) -> stg.stg_sales_raw (typed).
    Only use this if you are loading TRUE sales CSVs into stg.stg_sales_raw_load.
    """
    qty_expr = {
        "round": "ROUND(NULLIF(quantity_text,'')::numeric)::bigint",
        "floor": "FLOOR(NULLIF(quantity_text,'')::numeric)::bigint",
    }.get(rounding)

    if qty_expr is None:
        _fail(f"Unsupported rounding mode: {rounding}. Use 'round' or 'floor'.")

    if not table_exists(engine, "stg", "stg_sales_raw") or not table_exists(engine, "stg", "stg_sales_raw_load"):
        print("[SKIP] Sales flush: required tables not found (stg.stg_sales_raw[_load]).")
        return

    sql = f"""
    INSERT INTO stg.stg_sales_raw
      (order_id, product_id, quantity, price, order_ts, _file_name, _ingested_at)
    SELECT
      NULLIF(order_id_text,'')::bigint,
      NULLIF(product_id_text,'')::bigint,
      {qty_expr},
      NULLIF(price_text,'')::numeric(12,2),
      NULLIF(order_ts_text,'')::timestamp,
      _file_name,
      _ingested_at
    FROM stg.stg_sales_raw_load;

    TRUNCATE TABLE stg.stg_sales_raw_load;
    """

    with engine.begin() as conn:
        conn.execute(text(sql))

    print("[OK] Flushed buffer -> stg.stg_sales_raw and truncated stg_sales_raw_load.")

# ------------------------------------------------------------
# Main load
# ------------------------------------------------------------
def load():
    print("Starting load…")
    print(f"[INFO] RAW_DATA_DIR = {RAW_DATA_DIR}")

    if not os.path.isdir(RAW_DATA_DIR):
        _fail(f"RAW_DATA_DIR does not exist: {RAW_DATA_DIR}. Create it or set RAW_DATA_DIR env var.")

    csv_files = discover_csvs(RAW_DATA_DIR)
    if not csv_files:
        _fail(f"No CSV files found under: {RAW_DATA_DIR}")

    for csv_path in csv_files:
        try:
            fname = os.path.basename(csv_path).lower()
            table, cols = copy_chunk(engine, csv_path, file_name=os.path.basename(csv_path))

            # OPTIONAL: only flush to sales if explicitly enabled AND file matches prefix AND sales tables exist
            if ENABLE_SALES_FLUSH and fname.startswith(SALES_FILE_PREFIX):
                flush_buffer_to_sales(engine, rounding="round")
            else:
                print(f"[INFO] Skipping sales flush for {fname} (ENABLE_SALES_FLUSH={ENABLE_SALES_FLUSH}).")

        except Exception as e:
            print(f"[FAIL] {os.path.basename(csv_path)} -> {e}")
            raise

    print("Load complete.")

if __name__ == "__main__":
    load()