# aws

Load for AWS provisioning, identity, networking, data and cost. The same principles apply to other clouds (project per environment, workload identity federation instead of keys, private networking, org policies to block key creation).

## terraform / opentofu shape

```hcl
terraform {
  required_version = "~> 1.9"
  required_providers { aws = { source = "hashicorp/aws", version = "~> 5.0" } }
  backend "s3" {
    bucket  = "org-tfstate"
    key     = "prod/network.tfstate"
    region  = "us-east-1"
    encrypt      = true
    use_lockfile = true   # S3-native locking; opt-in, default is false (an unlocked backend)
  }
}
```

- State locking is opt-in on the S3 backend and defaults to off, so an unconfigured backend is unlocked. `use_lockfile = true` (introduced in Terraform 1.10, generally available from 1.11) writes a `<key>.tflock` object beside the state and needs `s3:GetObject`, `s3:PutObject` and `s3:DeleteObject` on that object. DynamoDB-based locking (`dynamodb_table`) is deprecated and slated for removal in a future minor version; both can be set together while migrating. Enable bucket versioning for state recovery. Set `required_version` to a release that supports what you use.
- One state per environment and per layer (network, data, app). A single state for everything serializes the team and widens every blast radius.
- Pin the Terraform and provider versions; commit the lock file. An unpinned provider changes behavior at the next `init`.
- `prevent_destroy` on databases and buckets with data, and deletion protection on the resource itself.
- Tag everything with `env`, `owner`, `cost-center`; set default tags at the provider.
- `terraform plan -out` then apply that file. `-target` is an emergency tool, not a workflow. Treat any `destroy` or `replace` in a plan as a stop-and-confirm.
- Use `moved` blocks to refactor without destroying; avoid `ignore_changes` as a way to hide drift.
- Never `terraform import` or edit state by hand without a state backup.

## identity

| need | choice |
| --- | --- |
| workload on AWS | instance, task or Lambda execution role |
| CI/CD from another system | OIDC federation to a role, no stored keys |
| humans | SSO with short sessions and MFA |
| cross-account | role assumption (with external id for third parties) |

- No long-lived access keys. Where one exists, it has an owner, rotation and a reason.
- One role per workload, scoped to the actions and resources used. Wildcards on both action and resource are a finding. Generate least-privilege policies from access analysis, then tighten.
- Permission boundaries and SCPs for anything that can create roles or leave guardrails.
- Resource policies (S3, KMS, SQS) are part of the authorization decision; a 403 can come from either side.

## network

```
vpc
  public subnets   -> load balancers, NAT
  private subnets  -> app, data
  endpoints        -> S3, DynamoDB, Secrets Manager, ECR, logging
```

- Databases in private subnets without public addresses. Security groups reference other groups for internal traffic, not wide CIDRs.
- VPC endpoints for AWS services cut NAT cost and keep traffic off the internet. Cross-AZ and NAT data transfer is a common hidden cost.
- Egress control (allowlist or firewall) where exfiltration matters.

## compute

| workload | choice |
| --- | --- |
| event or request driven, short | Lambda (measure memory, cold starts and concurrency before tuning) |
| steady containers without cluster ops | ECS on Fargate |
| need the Kubernetes ecosystem | EKS with managed node groups |
| batch, workflows | AWS Batch, Step Functions |

Do not buy provisioned concurrency or bigger instances before measuring the actual constraint.

## data

- S3: account-level Block Public Access, default encryption, versioning and lifecycle rules, access logging where required.
- RDS/Aurora: multi-AZ for production, automated backups, and a restore you have actually tested. Deletion protection on.
- DynamoDB: choose on-demand until traffic is predictable; hot partitions beat provisioned capacity as the real constraint.
- KMS keys with explicit key policies; separate keys for separate data classes.

## cost

```bash
aws ce get-cost-and-usage --time-period Start=<start>,End=<end> \
  --granularity MONTHLY --metrics UnblendedCost --group-by Type=DIMENSION,Key=SERVICE
```

- Attribute first (service, usage type, tag, account); the culprit is often data transfer, idle capacity or logging, not the service named in the complaint.
- Enable cost allocation tags and budgets with alerts before optimizing.
- Remove unattached volumes, old snapshots, idle load balancers, unused IPs; tag owner and expiry so cleanup is not guesswork.
- Commit to savings plans or reservations only after a stable baseline (often a few months); a commitment on a shrinking workload is prepaid waste.

## review

`plan` read with replacements listed; IAM diff read line by line; deletion protection and backups on stateful resources; no public exposure introduced; cost delta estimated and labeled as estimate.

## sources

- HashiCorp Terraform docs, S3 backend (use_lockfile, DynamoDB locking deprecated, required permissions, lock object name) and the Terraform upgrade guides (S3 native locking GA); AWS Prescriptive Guidance on Terraform backends (S3 native locking recommended, available since 1.10.0).
