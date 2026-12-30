"""Small SQLite demo repository; intentionally isolated from real production and ERP data."""
from pathlib import Path
import os
import shutil
import sqlite3

SEED_DB=Path(__file__).resolve().parents[2]/'database'/'demo.sqlite3'
DB=Path(os.getenv('DEMO_DB_PATH',str(SEED_DB))).expanduser()


def ensure_database():
    if DB.is_file() and DB.stat().st_size:
        return
    if DB.resolve()==SEED_DB.resolve():
        raise FileNotFoundError(f'Demo SQLite database is missing: {SEED_DB}')
    if not SEED_DB.is_file():
        raise FileNotFoundError(f'Demo SQLite seed database is missing: {SEED_DB}')
    DB.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(SEED_DB,DB)


def connect():
    ensure_database()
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
