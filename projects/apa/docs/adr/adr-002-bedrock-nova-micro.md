# ADR-002 — Amazon Bedrock, Nova Micro as the default model

## Context

Agents need a model that is cheap enough to run hundreds of learning iterations, available in ap-southeast-2, and capable enough to follow tool schemas.

## Decision

Bedrock with Nova Micro by default; Claude Haiku used for one comparison run in Phase 7 so the evals can show the cost/quality trade-off with numbers.

## Model access

Bedrock now grants access to serverless foundation models by default — no per-model access request. Anthropic models still need a one-time usage form. Nova Micro is in-region in Sydney: the plain model ID `amazon.nova-micro-v1:0` worked in a 21 Nov test run, and Phase 0 Spike B records the confirmed IDs (Nova Micro and Titan v2) here. **The account’s guardrails SCP denies every region except ap-southeast-2 and us-east-1.** A cross-region inference profile (`apac.`, `au.`, `us.`) is refused if any region it can route to is blocked — and the `au.` profile routes to Melbourne (ap-southeast-4). Current Claude models are normally reached only through such a profile, so the Phase 7 Haiku comparison needs a decision, to be recorded here: (a) a deliberate, reviewed change to the guardrails SCP (a human deploy from the management account), (b) an older in-region Claude model if the test shows one is available, or (c) compare against a second in-region Amazon model instead.

## Alternatives considered

*Claude Sonnet as default* — better reasoning, but roughly 10–20× the token price; unjustifiable while the loop itself is what is being learned. *Local models via Ollama* — free, but tool-calling reliability on small local models is poor and would teach the wrong lessons about agent behaviour. *OpenAI API* — fine model, wrong cloud: it adds a second bill and a second credential for no benefit.

## Consequences

Model spend stays in cents. The evals in Phase 5 are model-specific and must be re-run if the model changes — that is documented, not hidden. Revisit if: Nova Micro fails the tool-calling evals in Phase 5 (pass mark: 20-case set ≥ 17/20, §11); Haiku becomes the default (which needs option (a) or (b) above) and the cost model is re-priced.

## Spike B result

Tested 9 Dec 2026 in `ap-southeast-2` with the `kazi-dev-admin` profile. Both plain model IDs work, with no cross-region inference profile needed, so the guardrails SCP is not an issue for them:

- **Nova Micro:** `amazon.nova-micro-v1:0` returned a reply ("Hello").
- **Titan Text Embeddings v2:** `amazon.titan-embed-text-v2:0` returned a 1024-dimension embedding, the dimension pgvector will use.

The Phase 7 Haiku comparison is still undecided. Spike B did not test it, so options (a), (b) and (c) above remain open.
