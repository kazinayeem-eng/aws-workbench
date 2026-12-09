# ADR-010 — CloudFormation templates, deployed by GitHub Actions

## Context

Kazi prefers native CloudFormation templates deployed through a GitHub pipeline. The deployment story must still be reviewable in the repo, repeatable, and fully deletable — and for a portfolio, a CI/CD pipeline is itself evidence.

## Decision

Infrastructure is plain CloudFormation YAML in the existing repo, as one project of the platform: `projects/apa/`, with one stack folder per phase under `projects/apa/stacks/` (`00-foundation/`, `01-pipeline/`, `03-memory/`, `04-approval/`, `07-observability/`, `08-ship/`, each with `template.yml`, `dev.json` and `prod.json`; a phase with no new resources has no folder). The Step Functions definition is written by hand in the template. The platform’s pipeline is used as it stands: `main` is protected (pull request required, linear history), work happens on `feature/<x>` branches, and every pull request runs *Lint and policy scan* (cfn-lint, the Guard rules in `guard/`, actionlint, zizmor, shellcheck and the script tests) and a change-set *Preview* in dev and prod through the read-only OIDC role `kazi-github-plan-<env>`; from Phase 5, if you choose CI evals (decision 6), an *Evals* job too, signing in with its own role, `kazi-github-evals-dev`. The project’s own workflow, `.github/workflows/deploy-apa.yml` (a copy of `deploy-sample.yml`), deploys dev on merge and prod after your approval, with `kazi-github-deploy-<env>` handing CloudFormation the service role `kazi-cfn-service-<env>`. Stacks are named `kazi-<env>-apa-<name>` (the folder name without its number), and every resource `kazi-<env>-apa-…`. At first the service role can create only S3 buckets and IAM roles, and a role only if it is named `kazi-<env>-…` and carries the permissions boundary `kazi-workload-boundary-<env>`. A phase that needs another AWS service first widens the service role, scoped to `kazi-<env>-*` names and never `*`, in a platform pull request that you deploy by hand (setup guide §9.5): the pipeline never changes its own permissions. GitHub authenticates with OIDC; there are no IAM users or access keys, and only this repository’s own token subjects are trusted, so a fork cannot assume a role or spend the Bedrock budget. Nothing else is deployed from the Mac; the console is for reading (logs, traces, executions), not for creating resources. The deliberate exceptions, recorded in the retrospective, are the platform deploys, enabling CloudWatch Transaction Search (a one-time account setting, Phase 7) and the optional final teardown.

## Alternatives considered

*CDK (Python)* — more expressive, but a second framework to learn in Phase 0 and its generated templates are harder to read in a portfolio review. *Terraform* — excellent, but another tool and a state file, with no advantage at this scale. *Manual `aws cloudformation deploy` from the Mac* — works, but unreviewable as a process and it teaches nothing about CI/CD.

## Consequences

Phase 0 adds a project to a working pipeline instead of building one: no plumbing, no project artifacts bucket, no code-version workaround. Every deployment is a reviewed, repeatable pipeline run; the portfolio shows CI/CD, not just code; and there is no layer between the repo and AWS. Cost: GitHub Actions is free for public repos; OIDC costs nothing. Known limits: the deploy script passes the template inline, so a template must stay under 51,200 bytes — split the stack by phase, not by moving to CDK. Preview does not test the service role, so a missing permission shows up as a failed event at deploy time, not in the PR. Every merge that touches `projects/apa/` outside Markdown and `docs/` runs *Deploy apa*, even for Python-only changes: the stacks then report no changes, and you still approve the prod step. Stacks are applied in folder order, so a stack refers to a resource in a later stack by its fixed name, never through an import.

## Status

**ACCEPTED** 18 Nov 2026 — decided by Kazi.
