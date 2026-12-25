import logging
import os
from pathlib import Path

import anthropic
from fastapi import FastAPI, Header, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import ai, matcher
from .extract import MAX_BYTES, MAX_CHARS, extract_text

app = FastAPI(title="Resume and Job Match")
log = logging.getLogger("resume-job-match")


class AnalyseRequest(BaseModel):
    resume: str = Field(min_length=30, max_length=MAX_CHARS)
    job: str = Field(min_length=30, max_length=MAX_CHARS)


@app.get("/api/health")
def health() -> dict:
    return {"ok": True, "server_key": bool(os.getenv("ANTHROPIC_API_KEY"))}


@app.post("/api/extract")
def extract(file: UploadFile) -> dict:
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "The file is larger than 2 MB.")
    try:
        return {"text": extract_text(file.filename or "", data)}
    except ValueError as error:
        raise HTTPException(422, str(error)) from error


@app.post("/api/analyze")
def analyze(body: AnalyseRequest, x_api_key: str | None = Header(default=None)) -> dict:
    result: dict = {"keywords": matcher.match(body.resume, body.job), "ai": None, "ai_error": None}
    key = x_api_key or os.getenv("ANTHROPIC_API_KEY")
    if not key:
        return result
    try:
        result["ai"] = ai.analyse(body.resume, body.job, key).model_dump()
    except anthropic.AuthenticationError:
        result["ai_error"] = "The API key was rejected."
    except anthropic.RateLimitError:
        result["ai_error"] = "Rate limit reached. Try again shortly."
    except Exception as error:  # noqa: BLE001 - the keyword match must survive any AI failure
        log.warning("AI analysis failed: %s", type(error).__name__)  # never log the documents
        result["ai_error"] = "AI analysis failed. The keyword match is still shown."
    return result


# Serve the built React app, when it exists, from the same origin as the API.
dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True), name="web")
