# cloud

Load for authorized cloud, container and cluster posture review. Read-only configuration review is the default; testing active exploitation of a cloud account needs authorization for that specific account id, not the company name.

## identity first

Identity is the perimeter. Establish who you are and what you can reach, then look at what others can reach.

| check | AWS example |
| --- | --- |
| current identity | `aws sts get-caller-identity` |
| long-lived keys and their age | `aws iam list-access-keys`, credential report |
| roles and trust policies | `aws iam get-role`; who can assume it, with what conditions |
| privilege escalation paths | roles that can create or pass roles, attach policies, or modify trust |
| root account use | CloudTrail lookup for root activity |

Findings to look for: long-lived access keys, wildcard actions and resources, overly broad trust (any principal in an account), missing MFA on humans, CI credentials stored rather than federated, unused but powerful roles. The same questions apply to Azure (role assignments and scope, service principals, PIM) and GCP (service account keys, IAM bindings at org or project level).

## data stores

- Object storage: block public access at the account level; public read on a bucket that holds data is a finding, an empty public bucket is informational; check versioning, encryption, access logs, and who can write.
- Snapshots, images and backups: public or cross-account sharing leaks entire disks.
- Databases: public endpoints, default credentials, encryption, backup access.
- Secrets managers and key stores: who can read, rotation, key policies.

## network

Security groups or firewall rules open to the world on non-public ports; databases or admin interfaces reachable from the internet; load balancers fronting private services without authentication; workloads that fetch user-supplied URLs and can reach the metadata service (require the hardened metadata version); no egress control (an exfiltration path); flow logs absent.

## containers and Kubernetes

| issue | signal |
| --- | --- |
| privileged container | `privileged: true`, added capabilities |
| host access | `hostPath`, `hostNetwork`, `hostPID`, container runtime socket mounted |
| runs as root | no `runAsNonRoot`, `runAsUser: 0` |
| no resource limits | missing `resources` |
| overbroad RBAC | bindings to `cluster-admin`, wildcard verbs or resources, workload service accounts with write access |
| exposed control plane | public API server or dashboards without strong authentication |
| unscanned or mutable images | `latest` tags, no signature verification, known-vulnerable base images |

Also check: network policies per namespace, service account tokens automounted where not needed, secrets encrypted at rest or externalized, admission controls enforcing policy, image provenance. Scan images with a vulnerability scanner and triage by reachability, not raw counts.

## logging and detection

Audit logging on in every region and account with integrity protection and a separate log account; findings from the cloud's threat detection routed to a person who acts on them; alerts for root use, policy changes, disabled logging, new access keys and public exposure. Baseline normal activity before calling something anomalous.

## review method

Prefer configuration export and policy analysis tools over live probing. Cross-check findings against actual exposure (is the public resource reachable, does the role have a path to data). Record account id, region and time for each observation.
