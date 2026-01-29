from pathlib import Path
import duckdb

# ROOT = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parent
QUERIES = ROOT / "queries"
DATA = ROOT / "data"

def connect(db_path=":memory:"):
    con = duckdb.connect(db_path)
    con.execute("PRAGMA threads=4")
    return con

def load_sql(name: str) -> str:
    return (QUERIES / name).read_text(encoding="utf-8")

def query(con, sql_name: str, params: dict = None) -> list:
    sql = load_sql(sql_name)
    # DuckDB supports named parameters via python bindings  
    return con.execute(sql, params or {}).fetchall()