"""Small SQLite demo repository; intentionally isolated from real production and ERP data."""
from pathlib import Path
import sqlite3
DB=Path(__file__).resolve().parents[2]/'database'/'demo.sqlite3'
def connect():
    con=sqlite3.connect(DB, timeout=10)
    con.row_factory=sqlite3.Row
    con.execute('PRAGMA foreign_keys=ON')
    con.execute('PRAGMA busy_timeout=10000')
    return con
def fetch_all(sql,params=()):
    with connect() as db: return [dict(x) for x in db.execute(sql,params)]
def fetch_one(sql,params=()):
    with connect() as db:
        o=db.execute(sql,params).fetchone()
        return dict(o) if o else None
