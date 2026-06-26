"""
FastAPI surface for the threat-modeling RAG server.

Run:  uvicorn app.main:app --reload
Then: POST /threat-model  {"architecture": "..."}
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.config import settings
from app.rag import build_index, answer

CORPUS_DIR = "corpus"

state: dict = {"index": None}


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Build the index once at startup so requests stay fast.
    state["index"] = build_index(CORPUS_DIR)
    yield
    state.clear()


app = FastAPI(title="Threat-Model RAG", version="0.1.0", lifespan=lifespan)


class ThreatModelRequest(BaseModel):
    architecture: str = Field(..., min_length=10, description="Architecture to threat model")


class ThreatModelResponse(BaseModel):
    answer: str
    sources: list[str]


@app.get("/health")
def health() -> dict:
    idx = state.get("index")
    return {
        "status": "ok",
        "backend": settings.base_url,
        "chat_model": settings.chat_model,
        "chunks_indexed": len(idx.chunks) if idx else 0,
    }


@app.post("/threat-model", response_model=ThreatModelResponse)
def threat_model(req: ThreatModelRequest) -> ThreatModelResponse:
    result = answer(state["index"], req.architecture)
    return ThreatModelResponse(**result)


@app.post("/reindex")
def reindex() -> dict:
    state["index"] = build_index(CORPUS_DIR)
    return {"status": "reindexed", "chunks_indexed": len(state["index"].chunks)}
