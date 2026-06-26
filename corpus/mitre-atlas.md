# MITRE ATLAS (adversarial ML tactics, summary)

ATLAS adapts the ATT&CK structure to machine-learning systems, describing
adversary tactics and techniques across the AI lifecycle.

Reconnaissance — the adversary studies the target model, its API, and its
guardrails before attacking (probing for behavior, discovering system prompts).

Resource Development — building or acquiring tooling: adversarial datasets,
poisoned content, proxy models for offline attack development.

Initial Access — entry via the ML supply chain, a public API, or untrusted
content the system ingests. Indirect prompt injection through retrieved
documents is an initial-access vector for agentic systems.

ML Model Access — degrees of access ranging from black-box API queries to full
white-box weight access; more access enables stronger attacks.

Execution — getting the system to run adversary-influenced behavior, including
prompt injection that triggers unintended tool calls.

Persistence — maintaining a foothold, e.g. poisoning a knowledge base or memory
store so the malicious instruction survives across sessions.

Defense Evasion — evading content filters and detectors via obfuscation,
encoding, or phrasing that slips past guardrails.

Exfiltration — extracting training data, system prompts, secrets in context, or
model weights.

Impact — degrading integrity, availability, or trust: producing harmful output,
denial of service, or eroding confidence in the system.

For RAG and agent pipelines, the chain to watch is: poison ingested content
(Resource Development) -> deliver via retrieval (Initial Access) -> trigger a
tool call (Execution) -> persist in the vector store or memory (Persistence).
