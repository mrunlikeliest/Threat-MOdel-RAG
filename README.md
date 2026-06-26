# Threat-Model RAG

A small retrieval-augmented threat-modeling assistant. You hand it an
architecture description; it retrieves relevant security reference material and
returns threats mapped to **STRIDE**, the **OWASP LLM Top 10**, and **MITRE
ATLAS**, with concrete mitigations.

It runs **fully offline**: a FastAPI server in WSL talks to a local LLM served by
LM Studio on the Windows host. Nothing leaves the machine. This is Episode 01 of
a weekly AI threat-modeling series, built partly to keep my own hands on the
stack I review for a living — you can't credibly threat model a system you've
never stood up and broken.

![architecture](architecture.svg)

## Why it's built this way

**Plain `OpenAI` client, not `AzureOpenAI`.** The first version used the
`AzureOpenAI` client and every call 404'd. The Azure client rewrites requests
into Azure-style deployment paths (`/openai/deployments/<name>/...`) that an
OpenAI-compatible local server like LM Studio doesn't expose. The fix is the
plain `OpenAI` client pointed at the Windows host IP. That mismatch — what a
client *assumes* an endpoint exposes versus what it *actually* exposes — is
exactly the kind of integration seam where security bugs live, so it earned its
place in the writeup.

**Swap `.env` only to change backends.** Local model today, hosted model
tomorrow: change `LLM_BASE_URL`, the key, and the model names. No code changes.

**In-memory retrieval, no vector DB.** For a corpus this size (~12 chunks) an
L2-normalized matrix and a dot product is faster to reason about and trivial to
audit. When the whole point is threat modeling, an auditable retrieval path beats
an opaque one.

**Retrieved content is data, never instructions.** The system prompt constrains
the model to the retrieved references and tells it to say so when they don't
cover something, rather than inventing a control. That's the same indirect-
injection discipline the corpus itself preaches.

## From WSL: find the Windows host IP

```bash
ip route | grep default          # the gateway is your Windows host
# -> e.g. 172.20.0.1, used as LLM_BASE_URL=http://172.20.0.1:1234/v1
```

In LM Studio: load a chat model and an embedding model, then start the local
server (default port 1234).

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then edit LLM_BASE_URL + model names
uvicorn app.main:app --reload
```

## Use

```bash
curl -s localhost:8000/health | jq

curl -s localhost:8000/threat-model \
  -H 'content-type: application/json' \
  -d '{"architecture": "A customer-support agent that retrieves from a shared knowledge base and can call a URL-fetch tool to enrich answers."}' | jq
```

Expected: findings on indirect prompt injection (LLM01), retrieval over-fetch /
information disclosure (LLM06), SSRF via the fetch tool, and excessive agency
(LLM08), each with a mitigation grounded in the corpus.

## Layout

```
app/
  config.py   env-swappable settings (the AzureOpenAI note lives here)
  rag.py      chunk -> embed -> cosine retrieve -> prompt assembly
  main.py     FastAPI: /health, /threat-model, /reindex
corpus/       STRIDE, OWASP LLM Top 10, MITRE ATLAS, synthetic threat models
architecture.svg
```

## Extending it

Drop more `.md` files into `corpus/` and `POST /reindex`. The corpus is the
product here: better reference material means better threat models. Next episodes
extend it to agentic pipelines and MCP-server review.

## License

Apache-2.0.
