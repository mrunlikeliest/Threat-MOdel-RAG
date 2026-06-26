"""
RAG core: load corpus -> chunk -> embed -> retrieve by cosine similarity.

Kept deliberately small and dependency-light (numpy + an OpenAI-compatible
client). No external vector DB: for a corpus this size an in-memory matrix
is faster to reason about and easier to audit, which matters when the whole
point of the project is threat modeling.
"""

from __future__ import annotations

import glob
import os
from dataclasses import dataclass, field

import numpy as np
from openai import OpenAI

from app.config import settings

client = OpenAI(base_url=settings.base_url, api_key=settings.api_key)


@dataclass
class Chunk:
    text: str
    source: str


@dataclass
class Index:
    chunks: list[Chunk] = field(default_factory=list)
    matrix: np.ndarray | None = None  # shape (n_chunks, dim), L2-normalized


def _chunk_text(text: str, source: str) -> list[Chunk]:
    size, overlap = settings.chunk_size, settings.chunk_overlap
    step = max(size - overlap, 1)
    out: list[Chunk] = []
    for start in range(0, len(text), step):
        piece = text[start : start + size].strip()
        if piece:
            out.append(Chunk(text=piece, source=source))
    return out


def _embed(texts: list[str]) -> np.ndarray:
    resp = client.embeddings.create(model=settings.embedding_model, input=texts)
    vecs = np.array([d.embedding for d in resp.data], dtype=np.float32)
    norms = np.linalg.norm(vecs, axis=1, keepdims=True)
    return vecs / np.clip(norms, 1e-8, None)  # L2-normalize for cosine via dot product


def build_index(corpus_dir: str) -> Index:
    chunks: list[Chunk] = []
    for path in sorted(glob.glob(os.path.join(corpus_dir, "*.md"))):
        with open(path, "r", encoding="utf-8") as f:
            chunks.extend(_chunk_text(f.read(), source=os.path.basename(path)))
    if not chunks:
        raise RuntimeError(f"No corpus files found in {corpus_dir}")
    matrix = _embed([c.text for c in chunks])
    return Index(chunks=chunks, matrix=matrix)


def retrieve(index: Index, query: str, top_k: int | None = None) -> list[Chunk]:
    k = top_k or settings.top_k
    q = _embed([query])[0]
    scores = index.matrix @ q  # cosine similarity (both sides normalized)
    top = np.argsort(scores)[::-1][:k]
    return [index.chunks[i] for i in top]


SYSTEM_PROMPT = (
    "You are a security threat-modeling assistant. Given an architecture "
    "description, use ONLY the retrieved reference material to identify "
    "relevant threats and concrete mitigations. Map findings to STRIDE, the "
    "OWASP LLM Top 10, or MITRE ATLAS where applicable. If the references do "
    "not cover something, say so rather than inventing a control."
)


def answer(index: Index, query: str) -> dict:
    hits = retrieve(index, query)
    context = "\n\n---\n\n".join(f"[{c.source}]\n{c.text}" for c in hits)
    resp = client.chat.completions.create(
        model=settings.chat_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Reference material:\n{context}\n\nArchitecture to threat model:\n{query}"},
        ],
        temperature=0.2,
    )
    return {
        "answer": resp.choices[0].message.content,
        "sources": sorted({c.source for c in hits}),
    }
