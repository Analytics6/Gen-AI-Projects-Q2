import os
import sqlite3
import hashlib
import secrets
import json
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOME = Path(os.getenv("FIELD_DATA", ROOT / "runtime"))


@contextmanager
def db(write=False):
    if os.getenv("FIELD_POSTGRES"):
        from postgres import Postgres

        con = Postgres(os.environ["FIELD_POSTGRES"])
    else:
        con = sqlite3.connect(HOME / "store.sqlite", timeout=15)
        con.row_factory = sqlite3.Row
    try:
        with con:
            if write:
                con.execute("BEGIN IMMEDIATE")
            yield con
    finally:
        con.close()


def rows(c, q, *args):
    return [dict(x) for x in c.execute(q, args)]


def digest(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 310000).hex()


def init():
    HOME.mkdir(parents=True, exist_ok=True)
    with db() as c:
        c.executescript("""
  CREATE TABLE IF NOT EXISTS accounts(name TEXT PRIMARY KEY,salt TEXT,pw TEXT,role TEXT,payload TEXT);
  CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,owner TEXT,expires REAL);
  CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY,owner TEXT,action INTEGER,detail TEXT,status TEXT,outcome TEXT,nonce TEXT,UNIQUE(owner,nonce));
  CREATE TABLE IF NOT EXISTS conversations(trace TEXT PRIMARY KEY,owner TEXT,created REAL,payload TEXT,run_id TEXT);
  CREATE TABLE IF NOT EXISTS evaluations(trace TEXT PRIMARY KEY,coverage REAL,valid INTEGER,rating INTEGER);
  CREATE TABLE IF NOT EXISTS spans(trace TEXT,span TEXT,parent TEXT,name TEXT,ms REAL,status TEXT,at REAL,detail TEXT);
  CREATE INDEX IF NOT EXISTS span_trace ON spans(trace);
  """)
        for name, record in json.loads(
            (ROOT / "data/accounts.json").read_text(encoding="utf8")
        ).items():
            if c.execute("SELECT 1 FROM accounts WHERE name=?", (name,)).fetchone():
                continue
            salt = secrets.token_hex(16)
            c.execute(
                "INSERT INTO accounts VALUES(?,?,?,?,?)",
                (
                    name,
                    salt,
                    digest("fieldday123", salt),
                    "staff" if name == "ops" else "member",
                    json.dumps(record),
                ),
            )
