#!/usr/bin/env python3
"""Read `terraform show -json plan.tfplan` output and refuse dangerous plans.
Exit codes: 0 ok, 1 warnings, 2 blocked (needs explicit human approval)."""
import json, sys

STATEFUL = {"aws_db_instance", "aws_rds_cluster", "aws_s3_bucket", "aws_ebs_volume", "aws_dynamodb_table",
            "aws_efs_file_system", "aws_kms_key", "aws_elasticache_replication_group", "azurerm_mssql_database",
            "azurerm_storage_account", "google_sql_database_instance", "kubernetes_persistent_volume_claim"}

def classify(actions):
    a = tuple(actions)
    if a == ("no-op",) or a == ("read",): return "none"
    if a == ("create",): return "create"
    if a == ("update",): return "update"
    if a == ("delete",): return "delete"
    if set(a) == {"delete", "create"}: return "replace"      # ["delete","create"] or ["create","delete"] (create_before_destroy)
    return "other:" + "/".join(a)

def policy_statements(doc):
    if isinstance(doc, str):
        try: doc = json.loads(doc)
        except ValueError: return []
    st = (doc or {}).get("Statement", [])
    return st if isinstance(st, list) else [st]

def wild(v): return v == "*" or (isinstance(v, list) and "*" in v)

def review(plan):
    blocks, warns, counts = [], [], {}
    for rc in plan.get("resource_changes", []):
        ch, kind = rc["change"], classify(rc["change"]["actions"])
        counts[kind] = counts.get(kind, 0) + 1
        if kind == "none": continue
        addr, typ = rc["address"], rc["type"]
        if kind in ("replace", "delete") and typ in STATEFUL:
            why = ch.get("replace_paths") or rc.get("action_reason") or ""
            blocks.append(f"{kind.upper()} of stateful resource {addr} ({typ}) {('because of ' + str(why)) if why else ''}".strip())
        after = ch.get("after") or {}
        if typ in ("aws_iam_policy", "aws_iam_role_policy") and kind in ("create", "update", "replace"):
            for s in policy_statements(after.get("policy")):
                if s.get("Effect") == "Allow" and wild(s.get("Action")) and wild(s.get("Resource")):
                    warns.append(f"{addr}: Allow * on * (full admin)")
        if typ == "aws_security_group" and kind in ("create", "update", "replace"):
            for r in after.get("ingress") or []:
                if "0.0.0.0/0" in (r.get("cidr_blocks") or []):
                    warns.append(f"{addr}: ingress open to the internet on ports {r.get('from_port')}-{r.get('to_port')}")
    return counts, blocks, warns

def main(path):
    counts, blocks, warns = review(json.load(open(path)))
    print("changes:", ", ".join(f"{k}={v}" for k, v in sorted(counts.items())) or "none")
    for b in blocks: print("BLOCK:", b)
    for w in warns: print("WARN: ", w)
    return 2 if blocks else (1 if warns else 0)

if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
