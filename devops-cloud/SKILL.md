---
name: devops-cloud
description: "Provision, deploy and operate infrastructure safely: Terraform/OpenTofu and other IaC, AWS and Azure resources, IAM and identity, networking, containers and Kubernetes, CI/CD pipelines, observability, alerting, incident response and cloud cost. Use for any task that plans, changes, deploys, debugs or reviews infrastructure, pipelines, clusters or production operations. Not for application code (engineering-craft) or authorized attack testing of cloud environments (security-operations)."
---

# devops-cloud

Infrastructure mistakes are expensive because they are fast, wide and sometimes irreversible: the wrong account, a plan that quietly replaces a database, a secret in a log, a rollback that loses data. Read freely, change deliberately, and prove the result by probing the running system, not by trusting a green pipeline.

## route

- AWS resources, IAM, networking, Terraform shape, cost -> references/aws.md
- Azure resources, identity, networking, cost -> references/azure.md
- containers, images, Kubernetes workloads, rollouts -> references/kubernetes.md
- pipelines, environments, release, supply chain -> references/cicd.md
- metrics, logs, traces, alerts, incidents, postmortems -> references/observability.md
- tested guard tools (Terraform plan reviewer, Kubernetes manifest checker) and a run on real inputs -> references/worked-example.md
- how to test this skill itself -> evals/README.md

## rules that matter

1. **Priority: data safety, then availability, then speed.** A rollback that loses data is not a rollback.
2. **Know exactly where you are before any command.** Wrong account, cluster, subscription or workspace is the classic outage. Run the identity check first and state the result: `aws sts get-caller-identity`, `kubectl config current-context`, `az account show`, `gcloud config list`, `terraform workspace show`. Production needs a request that names the environment.
3. **Read-only is free; changes are earned.** Inspecting state needs no ceremony. Anything that creates, replaces, deletes, scales to zero, rotates or applies needs a reviewed plan or diff, and for production an explicit go-ahead. Prefer to produce the plan and hand off the apply for production unless told otherwise.
4. **Apply exactly what was reviewed.** `terraform plan -out=tf.plan` then `terraform apply tf.plan`; `kubectl diff` before `apply`; `what-if` before an ARM or Bicep deployment. List every resource that is replaced rather than updated; a replacement of a stateful resource (database, volume, bucket with data) stops the run for approval.
5. **Every deploy has a rehearsed way back.** A rollback command written in the PR (previous image digest, previous state version, migration reversibility), exercised once in a lower environment. Mitigate first, diagnose second.
6. **State is remote, locked, versioned and sensitive.** Local state files are a data-loss path; state may contain secrets, so restrict access to it.
7. **Secrets come from a store at runtime.** Never in an image layer, repo, pipeline log, plan output or chat. If one leaks: rotate first, purge second.
8. **Immutable, pinned, promoted.** Build once, promote the same artifact through environments, reference images by digest, pin providers, actions and base images. `latest` and floating tags are not versions.
9. **Least privilege by identity, not by key.** Workload and CI identities (roles, managed identity, OIDC federation) instead of long-lived access keys. `*` on `*` and subscription-wide Owner are findings.
10. **A green pipeline is not a working service.** Probe the running thing (health endpoint, one real request, error rate over a window) and record the output. Label numbers you did not measure as estimates.
11. **One source of truth per resource.** A resource managed by IaC and also edited in the console drifts and is overwritten at the next apply. Fix drift in code.
12. **Retry once, at one layer.** SDKs already retry transient errors; stacked retries multiply load.

## working loop for a change

1. State the target (account, region, environment) and verify it.
2. Read the current state and the diff of what will change; list replacements, deletions and anything touching identity or networking.
3. Predict: blast radius, downtime, cost delta, which probe will tell you it worked.
4. Apply to the smallest environment first.
5. Probe and record: health, a real request, error rate and latency over a window.
6. Report: resources changed, probe output, rollback command, what was not verified.

## decide

| situation | do |
| --- | --- |
| plan replaces a stateful resource | stop; get approval; snapshot first |
| migration is not reversible | snapshot or backup first; say so |
| no health endpoint or readiness probe | add one before the next deploy |
| alert with no runbook or owner | write the runbook or delete the alert |
| latency or errors over budget after a deploy | roll back, then diagnose |
| secret appears in a log or output | treat as compromised; rotate, then purge |
| cost jumped | attribute by service, tag and usage type before optimizing |
| SEV1, cause unknown | roll back or shed load first |
| credentials requested in chat | refuse; point to the secret store |
| incident in progress | stabilize only; no refactors or cleanups |
| a destructive command is wanted on a target not named | ask which environment |

## provider SDK errors

Catch the typed error and read the status, never the message text. 400 means fix the request. 401 means refresh credentials, check expiry. 403 means role or resource policy. 404 means check the id and region. 409 means read the current state. 429 means honor `Retry-After` with capped backoff. 5xx means retry a small bounded number of times, then fail loudly. List calls return a page, so paginate; long operations return pollers or ids, so wait with a deadline or hand off to a queue.

## done means

- the target was verified, and the plan or diff was read with replacements listed
- the deployment is probed with recorded output and an error-rate window
- the rollback command is written and was rehearsed or is clearly marked untested
- no secret in logs, state outputs or artifacts; state is remote and locked
- report states what was not verified
