# pyright: reportMissingImports=false

import time
import httpx
from fastapi import FastAPI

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
        print(f"checked {url} -> up={r.status_code < 400}")
        ms = round((time.time() - start) * 1000)
        return {"url": url, "status": r.status_code, "up": r.status_code < 400, "response_ms": ms}
    except Exception as e:
        print(f"checked {url} -> failed: {e}")
        return {"url": url, "up": False, "error": str(e)}