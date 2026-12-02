# cicd

Load for pipelines, releases, environment promotion and supply-chain safety.

## pipeline shape

```
lint -> typecheck -> test -> build (once) -> scan -> deploy staging -> smoke -> deploy prod (approval)
```

- Cheapest and fastest checks first; fail fast.
- Build once, promote the same artifact. Rebuilding per environment makes the staging test meaningless.
- One job per concern; pass artifacts, do not rebuild them.
- Cache by lockfile hash. Install with the lockfile frozen (`npm ci`, `pnpm install --frozen-lockfile`) so drift fails the build.
- Record the digest being deployed in the log.

## required checks

| check | blocks merge |
| --- | --- |
| lint, format, typecheck | yes |
| unit and integration tests | yes |
| build | yes |
| dependency and image scan | high and critical |
| secret scan | any finding |

A workflow that is not a required status check in branch protection blocks nothing. Protect the default branch (reviews, required checks, no force push).

## pipeline security

CI is a privileged system; attackers target it.

- Pin third-party actions and orbs to a full commit SHA, not a tag or branch. Tags are mutable: in March 2025 an attacker compromised `reviewdog/action-setup` (11 March) and then `tj-actions/changed-files` (detected 14 March, used by more than 23,000 repositories) and repointed existing version tags at a payload that dumped runner secrets into logs; workflows pinned to full SHAs were unaffected. GitHub's own hardening guide calls a full-length commit SHA the only way to use an action as an immutable release.
- A SHA pin is a snapshot. The `# v4.1.0` comment beside it is not enforced by anything, so keep pins current with Dependabot version updates (the `github-actions` ecosystem) or Renovate and review each diff, or you will freeze known-vulnerable code.
- Least-privilege tokens: set `permissions:` explicitly (read-only by default, write only in the job that needs it).
- Authenticate to clouds with OIDC federation, not stored keys; scope the trust policy to repo, branch or environment.
- Untrusted code (fork PRs) never gets secrets. Be careful with triggers that run in the base repo's context (`pull_request_target`) and never check out and run untrusted code there. Treat PR titles, branch names and issue text as injection vectors in shell steps; pass them via environment variables, never interpolate them into scripts.
- Self-hosted runners are persistent attack surface: ephemeral, isolated, no production network access unless needed.
- Sign artifacts and attach provenance and an SBOM; verify at deploy.

## environments

| env | data | access | deploy |
| --- | --- | --- | --- |
| preview | synthetic | team | per PR, auto-expires |
| staging | anonymized | team | on merge |
| production | real | restricted, break-glass | on approval |

No production credentials in preview or test jobs. Environment protection rules (required reviewers) on the deploy job. Preview environments expire; orphans cost money and leak data.

## deploy strategy

| strategy | when | rollback |
| --- | --- | --- |
| rolling | default | redeploy the previous digest |
| blue-green | instant cutover, easy switch back | route to the old stack |
| canary | risk is measurable | shift traffic to zero |

A canary needs its promotion and abort thresholds defined before it starts (for example error rate and p95 compared with the baseline over a stated window), with automatic rollback. Database changes follow expand and contract so rollback of code stays possible.

## artifacts

Tag images with the commit sha, reference by digest in deployments. `latest` is not a version. Keep build provenance. Garbage-collect old artifacts on a retention policy, not by hand.

## secrets

Injected at runtime from the platform store; scoped per environment; masked in logs; rotated on a schedule. A secret printed in a log is compromised: rotate first, purge second. Do not pass secrets as command-line arguments (they show in process lists).

## releases

Tag after CI is green on the merge commit; publish from CI, not a laptop. Changelog from merged PRs, reviewed by a human. Package publishing with provenance where the registry supports it. Record who released what and when.

## flakiness in CI

Retries that turn a failing test green hide defects; allow a retry only with a ticket and a flake-rate metric (engineering-craft/references/test.md).

## platform notes

Platform specifics (GitLab `rules` and `needs`, Jenkins credentials and plugin pinning, serverless platform timeouts and limits) change frequently. Read the current docs of the platform in use before relying on remembered limits.

## sources

- Incident reports and analyses of the March 2025 tj-actions/changed-files and reviewdog/action-setup compromises (StepSecurity, Wiz, Unit 42, Semgrep); GitHub Actions security hardening guide (pinning to a full-length commit SHA).
