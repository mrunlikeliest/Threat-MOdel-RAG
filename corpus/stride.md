# STRIDE Threat Categories

STRIDE is a model for classifying threats by the security property they violate.

Spoofing — an attacker pretends to be another principal (user, service, agent).
Violates authentication. Mitigations: strong identity, mutual TLS, signed tokens,
workload identity instead of static credentials.

Tampering — unauthorized modification of data in transit or at rest.
Violates integrity. Mitigations: signing, hashing, integrity checks, immutable
audit logs, content provenance.

Repudiation — a principal denies having performed an action and there is no proof.
Violates non-repudiation. Mitigations: tamper-evident logging, signed actions,
traceable request IDs across the pipeline.

Information Disclosure — exposure of data to parties not authorized to see it.
Violates confidentiality. Mitigations: least-privilege access, encryption,
output filtering, secret management, scoped retrieval.

Denial of Service — degrading or removing availability of a system.
Violates availability. Mitigations: rate limiting, quotas, input size caps,
timeouts, cost ceilings on model calls.

Elevation of Privilege — gaining capabilities beyond what was granted.
Violates authorization. Mitigations: deny-by-default, capability scoping,
tool allow-lists, separation of the control plane from untrusted data.

For LLM and agent systems, the highest-leverage categories are usually
Information Disclosure (prompt/context leakage, retrieval over-fetch),
Elevation of Privilege (tool misuse, agent acting beyond intended scope),
and Tampering (semantic poisoning of retrieved or ingested content).
