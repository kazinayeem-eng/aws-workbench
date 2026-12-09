# ADR-009 — uv as the Python package and environment manager

## Context

The project needs reproducible Python environments on the Mac and in CI, with pinned dependencies a reviewer can reproduce exactly. Phase 0 needs to name one tool for this, not leave it to chance.

## Decision

Use [uv](https://docs.astral.sh/uv/) (Astral) for everything Python: `uv python install 3.13` for the interpreter, `uv init` / `uv add` for dependencies, `uv sync` to build the environment, `uv run` to execute. Dependencies are declared in `pyproject.toml` and pinned in the committed `uv.lock` lockfile.

## Lambda packages

On the Mac and in tests, everything runs under `uv run`. For Lambda (Phase 8) the platform’s pipeline does the packaging: `scripts/cfn-change.sh` runs `aws cloudformation package`, which zips the folder a template’s `Code` property points at and uploads it to the platform’s artifacts bucket under a name derived from its contents, so new code always reaches the function (decision D7 in the repo’s `docs/decisions.md`). cfn-lint warns that a local folder only works once packaged (`W3002`), so each such function says in its own `Metadata` that this is intended, and the lint check stays green. What the pipeline cannot do yet is install third-party packages, such as the Strands SDK, into that folder. Phase 8 adds this as a small platform change: a per-project `build.sh` that installs wheels from the locked, hashed requirements before any AWS credentials are assumed. CI installs uv with `astral-sh/setup-uv`, which is on the repo’s Actions allow-list.

## Alternatives considered

*pip + venv (original plan)* — works, but no lockfile, so “works on my machine” is a real risk for a portfolio repo. *Poetry* — lockfile and good UX, but slower, heavier, and its Lambda story is worse than uv's export path. *pip-tools* — lockfile via `pip-compile`, but it is two tools doing what uv does in one.

## Consequences

Reproducible environments from one lockfile; faster installs; one tool instead of three. Cost: uv is a new tool to learn in Phase 0 — budgeted there, about 30 minutes, and it replaces the venv lesson rather than adding to it. Revisit if: `uv export` output ever fails a CloudFormation deploy, in which case the fallback is a hand-maintained `requirements.txt` checked by CI against the lockfile.

## Status

**ACCEPTED** 18 Nov 2026.
