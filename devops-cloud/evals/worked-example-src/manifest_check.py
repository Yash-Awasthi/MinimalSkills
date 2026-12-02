#!/usr/bin/env python3
"""Static checks for Kubernetes Deployment manifests. Exit 0 clean, 1 findings."""
import re, sys, yaml

def containers(doc):
    spec = doc.get("spec", {}).get("template", {}).get("spec", {})
    return spec, spec.get("containers", [])

def check(doc):
    f = []
    if doc.get("kind") != "Deployment": return f
    pod, cs = containers(doc)
    if doc["spec"].get("replicas", 1) > 1:
        f.append("replicas > 1: add a PodDisruptionBudget (not checkable from this file)")
    for c in cs:
        n = c.get("name", "?")
        img = c.get("image", "")
        if "@sha256:" not in img and (":" not in img.split("/")[-1] or img.endswith(":latest")):
            f.append(f"{n}: image '{img}' is unpinned (no digest, tag missing or latest)")
        res = c.get("resources", {})
        req, lim = res.get("requests", {}), res.get("limits", {})
        if "memory" not in req: f.append(f"{n}: no memory request")
        elif "memory" in lim and lim["memory"] != req["memory"]: f.append(f"{n}: memory request != limit (memory is not compressible)")
        if "memory" not in lim: f.append(f"{n}: no memory limit (one container can take the node)")
        if "cpu" not in req: f.append(f"{n}: no cpu request (scheduler and autoscaler have nothing to work with)")
        sc = c.get("securityContext", {})
        if sc.get("allowPrivilegeEscalation") is not False: f.append(f"{n}: allowPrivilegeEscalation not false")
        if sc.get("runAsNonRoot") is not True and not pod.get("securityContext", {}).get("runAsNonRoot"):
            f.append(f"{n}: runAsNonRoot not set")
        if sc.get("readOnlyRootFilesystem") is not True: f.append(f"{n}: readOnlyRootFilesystem not true")
        if "ALL" not in (sc.get("capabilities", {}).get("drop") or []): f.append(f"{n}: capabilities not dropped (drop: [ALL])")
        if "readinessProbe" not in c: f.append(f"{n}: no readinessProbe (traffic reaches pods that are not ready)")
        lp, rp = c.get("livenessProbe"), c.get("readinessProbe")
        if lp and rp and lp.get("httpGet", {}).get("path") == rp.get("httpGet", {}).get("path"):
            f.append(f"{n}: liveness and readiness share a path; liveness should check only the process itself")
        if lp and re.search(r"db|database|redis|dep", str(lp.get("httpGet", {}).get("path", "")), re.I):
            f.append(f"{n}: liveness path looks dependency-based; a dependency outage would restart every pod")
        if lp and "startupProbe" not in c and lp.get("initialDelaySeconds", 0) >= 30:
            f.append(f"{n}: large initialDelaySeconds on liveness; use a startupProbe instead")
    return f

def main(path):
    total = 0
    for doc in yaml.safe_load_all(open(path)):
        if not doc: continue
        for msg in check(doc):
            print(f"{path}: {doc['metadata']['name']}: {msg}"); total += 1
    print(f"{path}: {total} finding(s)")
    return 1 if total else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
