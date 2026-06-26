# OWASP Top 10 for LLM Applications (summary)

LLM01 Prompt Injection — untrusted input alters model behavior. Direct injection
comes from the user; indirect injection arrives through retrieved or ingested
content (documents, web pages, tool output). Indirect injection is the dangerous
case for RAG and agents because the malicious instruction rides in on data the
system trusts. Mitigation: treat all retrieved content as untrusted, separate
instructions from data, constrain tool use, and never let retrieved text expand
the agent's privileges.

LLM02 Insecure Output Handling — downstream systems trust model output without
validation, enabling XSS, SSRF, SQL injection, or command execution. Mitigation:
treat model output as untrusted input to the next stage; encode, validate, sandbox.

LLM03 Training Data Poisoning — corrupted training or fine-tuning data introduces
backdoors or bias. Mitigation: data provenance, vetting, integrity checks.

LLM04 Model Denial of Service — crafted inputs drive runaway resource or token
consumption. Mitigation: input caps, rate limits, cost ceilings, timeouts.

LLM05 Supply Chain Vulnerabilities — compromised models, plugins, datasets, or
dependencies. Mitigation: signed artifacts, SBOMs, pinned and verified components.

LLM06 Sensitive Information Disclosure — the model reveals secrets or PII from
context or training data. Mitigation: input/output filtering, scoped retrieval,
data minimization.

LLM07 Insecure Plugin/Tool Design — tools with coarse permissions or weak input
validation give an attacker reach. Mitigation: least privilege per tool, strict
schemas, human approval for high-impact actions.

LLM08 Excessive Agency — the agent has more autonomy, permissions, or tools than
the task needs. Mitigation: minimize scope, gate consequential actions, require
confirmation.

LLM09 Overreliance — humans trust unverified model output. Mitigation: cite
sources, surface uncertainty, keep a human in the loop for high-stakes decisions.

LLM10 Model Theft — unauthorized exfiltration of model weights or artifacts.
Mitigation: access control, egress monitoring, encryption.
