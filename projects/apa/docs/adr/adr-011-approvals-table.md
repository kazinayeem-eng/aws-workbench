# ADR-011 — Approvals in their own DynamoDB table; only the approve endpoint writes

## Context

The swap must not run without a human approval, and the approval must be checkable by the tool that performs the swap. If the approval record lives in the same table the agents write memory to, any agent that can write memory can approve its own work — the Fixer could approve itself.

## Decision

A separate DynamoDB table `apa-approvals`, on-demand, inside the always-free allowance. Only the approve endpoint's IAM role (a Lambda Function URL) can write to it; the tool servers' role can only read it, and the agent runtime has no direct access (agents reach data only through MCP). The record is bound to the incident ID, the hash of the test copy, and an expiry. `swap_tables` reads the record and refuses unless it matches this incident AND the hash of `customers_test` as it is right now, is unexpired, and has not been applied before. Single use is enforced where the swap happens: the swap transaction inserts the approval ID into `applied_approvals` (unique key) in Postgres, so a second swap with the same approval fails and the swap tool never needs write access to `apa-approvals`.

## How the link works

Step Functions' approval step sends the SNS email with `waitForTaskToken`; the link carries the incident ID, the test-copy hash and Step Functions' own task token (AWS-issued, unguessable, accepted once). Opening the link shows a confirmation page and changes nothing, so a scanner prefetching it cannot approve. Only the POST behind a deliberate click writes the record (a conditional put) and resumes the state machine. If the hash in the link is edited, the swap tool compares against the real hash and refuses.

## Alternatives considered

*Approval record in `apa-memory`* — one fewer table, but the Fixer writes memory, so it could write its own approval; rejected on the trust boundary. *Key-scoped IAM on one table* — DynamoDB item-level IAM is coarse and hard to audit; a separate table is a clearer boundary. *A `used` flag in `apa-approvals` set by the swap tool* — the tool would then need write access to the table that is supposed to be write-only for the endpoint; the Postgres ledger gives single use atomically with the swap instead. *Approval as a Step Functions token only, no table* — the token proves the human clicked, but the swap tool needs a durable, checkable record tied to the test copy's hash; the token alone does not carry it.

## Consequences

The approval is a durable, auditable record a reviewer can read. Cost: one more on-demand table inside the always-free allowance — $0. The approve endpoint is a second Lambda to deploy (Phase 4), and the confirm page is a small static page. IAM, not Postgres roles, enforces this boundary, so it only holds if the identities really are separate: the Mac's `kazi-dev-apa` profile gets read-only on `apa-approvals`, and a Phase 4 test proves a PutItem with that profile returns AccessDenied. Revisit if: the approval flow needs more than one approver, in which case the record gains an approver field — the table shape, not the boundary, changes.

## Status

**DRAFT** 20 Nov 2026, amended 21 Nov 2026 (single-use ledger, IAM enforcement); for approval with this plan.
