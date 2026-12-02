# worked example: guards that read the plan and the manifest, not the summary

Load when you review a Terraform plan or a Kubernetes manifest, or want to turn "be careful with infrastructure" into a check that fails. The two tools below were run in a sandbox (Python 3.12.3, PyYAML). Honest limits: Terraform and kubectl are not installed there, so the four plan files are **hand-written to Terraform's documented `terraform show -json` format** (`resource_changes[].change.actions`, `replace_paths`), not captured from a real run, and the tools perform static checks only. The tool code and its tests are real.

## why read the plan instead of the summary

Terraform's one-line summary counts a replacement as one add and one destroy, so "1 to add, 0 to change, 1 to destroy" can mean a production database is being dropped and recreated. In plan JSON a replacement is `["delete","create"]` (or `["create","delete"]` with `create_before_destroy`). A reviewer who sees "destroy" on a stateful resource should stop; the guard makes that automatic.

## tool 1: plan guard

Rules: block (exit 2) when a stateful resource is deleted or replaced; warn (exit 1) on `Allow * on *` IAM statements and security-group ingress open to `0.0.0.0/0`; otherwise exit 0. It reads `replace_paths` so the report says which attribute forced the replacement.

```
$ python3 plan_guard.py plan_benign.json
changes: create=1, none=1, update=1
[exit 0]

$ python3 plan_guard.py plan_db_replace.json
changes: replace=1, update=1
BLOCK: REPLACE of stateful resource aws_db_instance.main (aws_db_instance) because of [['identifier']]
[exit 2]

$ python3 plan_guard.py plan_cbd_replace_and_delete.json
changes: delete=1, replace=1
BLOCK: REPLACE of stateful resource aws_ebs_volume.data (aws_ebs_volume) because of [['availability_zone']]
BLOCK: DELETE of stateful resource aws_s3_bucket.logs (aws_s3_bucket)
[exit 2]

$ python3 plan_guard.py plan_risky_iam_sg.json
changes: update=2
WARN:  aws_iam_policy.ci: Allow * on * (full admin)
WARN:  aws_security_group.web: ingress open to the internet on ports 22-22
[exit 1]
```

What it shows: renaming `identifier` on a database is a replacement, not an edit, and the cause is named; the create-before-destroy ordering is still recognized as a replacement; a one-line IAM change that grants everything is surfaced even though it is "just an update".

## tool 2: manifest checker

Checks: image pinned by digest (not `latest` or untagged), memory request equal to limit, CPU request present, `allowPrivilegeEscalation: false`, `runAsNonRoot`, read-only root filesystem, capabilities dropped, readiness probe present, liveness distinct from readiness and not dependency-shaped, no long `initialDelaySeconds` where a `startupProbe` belongs, and a reminder to add a PodDisruptionBudget when `replicas > 1`.

```
$ python3 manifest_check.py deploy_sloppy.yaml
... replicas > 1: add a PodDisruptionBudget (not checkable from this file)
... image 'registry.example.com/api:latest' is unpinned (no digest, tag missing or latest)
... no memory request
... no cpu request (scheduler and autoscaler have nothing to work with)
... allowPrivilegeEscalation not false
... runAsNonRoot not set
... readOnlyRootFilesystem not true
... capabilities not dropped (drop: [ALL])
... liveness and readiness share a path; liveness should check only the process itself
... large initialDelaySeconds on liveness; use a startupProbe instead
deploy_sloppy.yaml: 10 finding(s)

$ python3 manifest_check.py deploy_good.yaml
... replicas > 1: add a PodDisruptionBudget (not checkable from this file)
deploy_good.yaml: 1 finding(s)
```

```
$ python3 test_guards.py
Ran 6 tests ... OK
```

## how to use this in practice

1. Verify the target first (`aws sts get-caller-identity`, `kubectl config current-context`, `terraform workspace show`) and say what it returned.
2. `terraform plan -out=tf.plan`, then `terraform show -json tf.plan > plan.json`, then run the guard. A block means stop and get approval; a warning goes in the review.
3. Apply the saved plan file, not a fresh plan.
4. Run the manifest checker in CI on rendered manifests (`helm template`, `kustomize build`) so what is checked is what is applied.
5. Still probe the running system afterwards; a static check says nothing about whether the service works.

## what these tools do not catch

- Stateful types outside the list (extend `STATEFUL` for your provider and modules), and data loss from `update` actions that change an immutable setting without replacement.
- Policy documents built from variables the plan marks as unknown, and IAM risk that is not literally `*` on `*` (broad but not wildcard grants, `iam:PassRole` combinations).
- Anything about runtime behavior: a manifest with every field right can still crash on start.
- Whether a security-group `0.0.0.0/0` rule is intended (a public load balancer on 443 is normal; the tool flags all ports and leaves the judgment to you).
- Drift between the plan and the real account, which is why the apply uses the saved plan and the identity check comes first.

## the habit this encodes

The review step is a program that fails, not a sentence in a checklist. A frontier model reading a plan summary can reason well and still skim past "1 to destroy"; a guard that exits 2 cannot.
