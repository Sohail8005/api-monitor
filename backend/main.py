# pyright: reportMissingImports=false

import time
import httpx
from fastapi import FastAPI

import os
import psycopg

DATABASE_URL = os.environ["DATABASE_URL"]

def init_db():
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS checks (
                id SERIAL PRIMARY KEY,
                url TEXT NOT NULL,
                up BOOLEAN NOT NULL,
                status INTEGER,
                response_ms INTEGER,
                checked_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )
        """)
    print("Database ready: checks table exists")


init_db()

def save_check(url, up, status, response_ms):
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute(
            "INSERT INTO checks (url, up, status, response_ms) VALUES (%s, %s, %s, %s)",
            (url, up, status, response_ms),
        )
    print(f"Saved check: {url} up={up}")

app = FastAPI()
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "API Monitor backend is running"}


@app.get("/check")
def check(url: str):
    start = time.time()
    try:
        r = httpx.get(url, timeout=10, follow_redirects=True)
        ms = round((time.time() - start) * 1000)
        result = {"url": url, "status": r.status_code, "up": r.status_code < 400, "response_ms": ms}
    except Exception as e:
        result = {"url": url, "up": False, "error": str(e)}

    save_check(url, result["up"], result.get("status"), result.get("response_ms"))
    return result
@app.get("/history")
def history():
    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute(
            "SELECT url, up, status, response_ms, checked_at "
            "FROM checks ORDER BY id DESC LIMIT 10"
        ).fetchall()
    return [
        {
            "url": r[0],
            "up": r[1],
            "status": r[2],
            "response_ms": r[3],
            "checked_at": r[4].isoformat(),
        }
        for r in rows
    ]