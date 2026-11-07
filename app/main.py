"""HTTP API for the ops knowledge assistant."""

import os
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.answer import extractive_answer, ollama_answer
from app.chunk import build_chunks
from app.retrieve import Retriever

ROOT = Path(__file__).resolve().parents[1]
RUNBOOKS = ROOT / "data" / "runbooks"

app = FastAPI(title="Ops Knowledge Assistant", version="0.1.0")


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class AskResponse(BaseModel):
    answer: str
    sources: list[dict]
    mode: str


@lru_cache(maxsize=1)
def get_retriever() -> Retriever:
    return Retriever(build_chunks(RUNBOOKS))


@app.get("/health")
def health() -> dict:
    retriever = get_retriever()
    return {"status": "ok", "chunks": len(retriever.chunks)}


@app.post("/ask", response_model=AskResponse)
def ask(body: AskRequest) -> AskResponse:
    hits = get_retriever().search(body.question, k=3)
    host = os.environ.get("OLLAMA_HOST", "").strip()
    model = os.environ.get("OLLAMA_MODEL", "llama3.2")
    generated = ollama_answer(body.question, hits, host, model) if host else None
    result = generated if generated is not None else extractive_answer(body.question, hits)
    return AskResponse(answer=result.text, sources=result.sources, mode=result.mode)
