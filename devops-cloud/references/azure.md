# azure

Load for Azure provisioning, identity, networking and cost.

## identity

| need | choice |
| --- | --- |
| CI/CD to Azure | workload identity federation (OIDC) on an app registration or managed identity |
| workload | managed identity (system or user assigned) |
| humans | Entra ID with MFA and PIM for privileged roles |
| external users | B2B guests with access reviews |

- No client secrets or service principal passwords in pipelines.
- Scope role assignments to the narrowest level (resource, then resource group); Owner or Contributor at subscription scope is a finding. Prefer built-in roles; custom roles need a reason.
- Key Vault in RBAC mode with purge protection and soft delete.

## layout

```
subscription (per environment, or per workload class)
  rg-prod-network   vnet, NSG, private DNS
  rg-prod-app       app service / container apps / registry
  rg-prod-data      sql, storage, key vault
```

Resource groups per layer and environment; consistent naming and tags (`env`, `owner`, `cost-center`). Management groups and Azure Policy for guardrails.

## deployment

`az deployment group what-if` before `create`; build Bicep to inspect the compiled template; commit parameter files per environment without secrets (reference Key Vault). Deploy at the narrowest scope that works. Azure Developer CLI (`azd`) is fine for app templates; its environment files hold subscription and location, never secrets.

## network

- Private endpoints for storage, SQL and Key Vault, with public network access disabled and a private DNS zone linked to the VNet for each. Forgetting the DNS zone is the usual reason "private" connections fail.
- NSGs use service tags or application security groups instead of broad CIDRs.
- Controlled egress (firewall or NAT gateway with an allowlist) where exfiltration matters.

## compute

| workload | choice |
| --- | --- |
| containers, scale to zero | Container Apps |
| web app with slots | App Service |
| Kubernetes | AKS with workload identity |
| jobs | Container Apps jobs, Functions |

Set minimum replicas above zero on latency-sensitive paths and scale on a real signal (queue length, HTTP concurrency), not CPU alone.

## data

- SQL: private endpoint, Entra authentication over SQL logins, backup retention configured and restore tested.
- Storage: disable public blob access, soft delete and versioning on, prefer identity-based access over account keys.
- Key Vault: RBAC authorization, purge protection, private endpoint, no secret values in IaC outputs.

## cost

```bash
az consumption usage list --start-date <start> --end-date <end> -o table
```

Use Cost Management with tags and budgets. Delete orphaned disks, public IPs and NICs. Log Analytics retention beyond the included window bills per GB: set retention per table and archive the rest. Reservations only after a stable baseline.

## SDK habits

Use the language's Azure SDK with `DefaultAzureCredential` or a managed-identity credential; catch the typed HTTP error and read status codes; poll long-running operations with a deadline.

## review

What-if read with deletions listed; role assignments scoped and justified; private endpoints and DNS in place for every data service; no secrets in templates or outputs.
