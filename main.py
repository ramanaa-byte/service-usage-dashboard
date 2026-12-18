import json
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from usage import SERVICES, clean, dashboard

ROOT = Path(__file__).resolve().parent
rows, issues = clean(json.loads((ROOT / "service-usage.json").read_text()))
app = FastAPI()


@app.get("/")
def index():
    return FileResponse(ROOT / "static/index.html")


@app.get("/api/usage")
def usage(service: str | None = None):
    if service is not None and service not in SERVICES:
        raise HTTPException(404, "Unknown service")
    return dashboard(rows, issues, service)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
