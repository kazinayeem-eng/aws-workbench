# ADR-012 — Step Functions Activities bridge the cloud state machine to the Mac in Phases 1–7

## Context

ADR-004 runs the code on the Mac for Phases 1–7; ADR-006 puts the pipeline orchestration in Step Functions, which is a cloud service. A cloud state machine cannot call a process on a laptop behind a home router, so without a bridge Phase 1 would need a cloud Lambda reading a database on the Mac, which ADR-004 itself says cannot work.

## Decision

The state machine and the EventBridge schedule live in the cloud from Phase 1. Its work states (run the load, run the incident, resume after approval, publish) are Step Functions Activities in Phases 1–7. A small worker on the Mac (`src/worker/`, run with `uv run`) long-polls `GetActivityTask`, runs the same handler function that Lambda will run in Phase 8, and reports `SendTaskSuccess` or `SendTaskFailure`. The worker only dials out: no inbound port, no tunnel. In Phase 8 the four states change from Activity to Lambda invoke; the payload contract and the handler code do not. The approval wait is unaffected: `waitForTaskToken`, SNS and the approve endpoint are cloud services in every phase. Activity timeouts are set to 15 minutes, matching the Lambda cap, so Phase 8 changes nothing about sizing.

## Alternatives considered

*SQS + `waitForTaskToken`* — the same idea with a queue to create and drain; Activities are the simpler fit. *Start executions from the Mac only, no cloud state machine until Phase 8* — simplest, but Phase 1 would teach nothing about Step Functions and Term 1's proof (an execution visible in the console) would not exist until the end. *Expose the Mac with a tunnel (ngrok, Tailscale Funnel)* — opens an inbound path to a laptop that holds the database; wrong trade for a portfolio repo. *Postgres in the cloud from Phase 1* — rejected in ADR-004 on cost.

## Consequences

Step Functions is practised properly in Phase 1 and the move to the cloud in Phase 8 is a diff of four states. The state machine only makes progress while the worker runs, so a scheduled 02:00 run needs the Mac awake: the schedule is created but disabled in Phases 1–7, enabled for one test evening and for the Phase 8 demo, and learning runs start from `aws stepfunctions start-execution`. With no worker, an execution does not wait forever: the state machine's top-level `TimeoutSeconds` ends it as `TIMED_OUT` (Spike C: after 60 seconds). A Task-level `TimeoutSeconds` alone would not, because it only starts counting once a worker takes the task. A full incident is about a dozen state transitions, far inside the free 4,000 a month. Cost: one more thing to build in Phase 1 (about 40 lines of boto3 plus the Activity resources); Phase 0 Spike C proves it before anything depends on it. Revisit if: the always-awake requirement becomes a nuisance — the answer is to reach Phase 8, not to add infrastructure.

## Status

approved

## Spike C Result
Spike C passed, 10 Dec 2026: SUCCEEDED with the worker, TIMED_OUT after 60 s without it
