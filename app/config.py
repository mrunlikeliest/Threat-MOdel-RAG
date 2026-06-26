"""
Configuration for the threat-modeling RAG server.

Design note: the entire backend is swappable by editing .env only.
Local dev points the OpenAI-compatible client at an LM Studio server
running on the Windows host (from WSL). To move to a hosted model,
change BASE_URL / API_KEY / model names and nothing else.

We intentionally use the plain OpenAI client, NOT AzureOpenAI. The Azure
client rewrites request paths into Azure-style routes
(/openai/deployments/<name>/...), which an OpenAI-compatible local
server like LM Studio does not expose, so calls 404. Pointing the plain
client at the host IP keeps the request path standard.
"""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    # e.g. http://172.x.x.x:1234/v1  (Windows host IP from WSL, LM Studio default port)
    base_url: str = os.getenv("LLM_BASE_URL", "http://localhost:1234/v1")
    # LM Studio ignores the key, but the OpenAI client requires a non-empty value.
    api_key: str = os.getenv("LLM_API_KEY", "lm-studio")
    chat_model: str = os.getenv("CHAT_MODEL", "local-model")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "text-embedding-nomic-embed-text-v1.5")
    top_k: int = int(os.getenv("TOP_K", "4"))
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "900"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "120"))


settings = Settings()
