from db import connect, query, DATA

def get_dau(start_date: str, end_date: str) -> list:
    con = connect()
    rows = query(con, "dau.sql", {
        "events_path": str(DATA / "events.parquet"),
        "start_date": start_date,
        "end_date": end_date
    })
    return [{"date": str(d), "dau": int(v)} for (d, v) in rows]


if __name__ == "__main__":
    result = get_dau("2023-01-01", "2023-01-31")
    print(result)