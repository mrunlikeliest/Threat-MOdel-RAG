# Synthetic Threat Models (worked patterns)

These are anonymized, reusable threat-model patterns for common GenAI
architectures, written to give the retriever concrete control language.

## Pattern: RAG pipeline over an internal knowledge base
Trust boundaries: user input, the vector store, the LLM backend, and any
tools the answer feeds into. The vector store is a trust boundary because any
document indexed into it becomes instruction-adjacent at retrieval time.
Top threats: indirect prompt injection via poisoned documents (LLM01),
retrieval over-fetch leaking documents the user is not authorized to see
(Information Disclosure / LLM06), and insecure handling of generated output
downstream (LLM02). Controls: per-document access control enforced at
retrieval, not just at the UI; treat retrieved text as data, never as
instructions; filter and validate output before it reaches any sink.

## Pattern: tool-using agent
Trust boundaries: the planner/LLM, each tool, and the data each tool returns.
Tool output is untrusted and can carry injected instructions back into the loop.
Top threats: excessive agency (LLM08), insecure tool design (LLM07), elevation
of privilege via tool chaining. Controls: per-tool least privilege, strict input
schemas, allow-list of callable tools, human approval for consequential or
irreversible actions, and a hard rule that retrieved or tool-returned content
cannot expand the agent's permission set.

## Pattern: agentic pipeline calling an MCP server
Trust boundaries: the agent, the MCP transport, and the MCP server's own tools
and upstream data. A floating or unpinned remote MCP server is a supply-chain
risk (LLM05): its behavior can change underneath you. Controls: pin and verify
server identity and tool definitions, detect drift in advertised tools, scope
credentials per server, and log every tool invocation for non-repudiation.

## SSRF via an agentic RAG fetcher
If an agent can fetch URLs to enrich retrieval, an injected instruction can
point it at internal metadata endpoints or internal services. Controls: egress
allow-list, block link-local and private ranges, no credentials on outbound
fetches, and treat fetched content as untrusted.
