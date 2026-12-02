# kubernetes

Load for container images and cluster workloads.

## image

```dockerfile
# pin to a maintained LTS and, in production, to a digest
FROM node:<lts>-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:<lts>-alpine
WORKDIR /app
USER node
COPY --from=build /app/dist ./dist
CMD ["node", "dist/main.js"]
```

- Multi-stage: no compilers or build tools in the runtime image. Add a `.dockerignore` (`.git`, `node_modules`, `.env`).
- Non-root user; read-only root filesystem where the app allows. One process per container; logs to stdout and stderr.
- Build-time secrets via BuildKit secret mounts (`--mount=type=secret`), never `ARG`/`ENV`/`COPY` (they persist in layers).
- Reference by digest in production (`image: app@sha256:...`); scan images in CI and sign them.

## workload

```yaml
securityContext:
  runAsNonRoot: true
  allowPrivilegeEscalation: false
  readOnlyRootFilesystem: true
  capabilities: { drop: ["ALL"] }
  seccompProfile: { type: RuntimeDefault }
resources:
  requests: { cpu: 100m, memory: 256Mi }
  limits:   { memory: 256Mi }          # memory limit = request; omit the CPU limit unless you need it
startupProbe:   { httpGet: { path: /healthz, port: 8080 }, failureThreshold: 30, periodSeconds: 2 }
readinessProbe: { httpGet: { path: /ready,   port: 8080 }, periodSeconds: 5, failureThreshold: 3 }
livenessProbe:  { httpGet: { path: /livez,   port: 8080 }, periodSeconds: 30, failureThreshold: 3 }
```

- Requests drive scheduling; limits drive throttling and OOM kills. Memory cannot be reclaimed, so set memory request equal to limit. CPU limits cause throttling even when the node is idle, so many teams set a CPU request and no CPU limit. QoS class: **Guaranteed** needs every container to have both CPU and memory requests and limits, with requests equal to limits; **Burstable** is anything between (at least one request or limit set); **BestEffort** has none. When a container sets a limit but no request, the request defaults to the limit, so a memory-only limit gives a memory request equal to it, yet the pod is still Burstable because CPU is unspecified. Under node memory pressure BestEffort pods are evicted first, then Burstable pods using more than their requests; the class is also reflected in `kubectl describe pod`.
- Readiness gates traffic; liveness restarts the container; startup protects slow starters from liveness. Liveness must check only the process itself. Pointing it at a database makes every pod restart when the database blips.
- `PodDisruptionBudget` for anything with more than one replica; `topologySpreadConstraints` across zones; graceful termination (`preStop` plus `terminationGracePeriodSeconds`) so in-flight requests finish.
- Autoscale on a signal that tracks load (requests, queue depth); verify metrics exist and requests are set, or HPA does nothing.

## rollout

```bash
kubectl diff -f k8s/
kubectl rollout status deploy/app -n prod
kubectl rollout undo deploy/app -n prod
```

Rolling update with `maxUnavailable: 0`, `maxSurge: 1` for zero-downtime. Run migrations as a job before the rollout and keep them compatible with the old version still running. `rollout undo` reverts the pod template, not your database.

## debug

| symptom | first command |
| --- | --- |
| crash loop | `kubectl logs <pod> --previous`, then `describe pod` for exit code |
| pending | `kubectl describe pod`: scheduler events (resources, taints, PVC) |
| OOMKilled | last state in `describe pod`; the container limit killed it, not the node |
| no traffic | `kubectl get endpoints <svc>`: empty means selector or readiness |
| DNS failure | run a debug pod and `nslookup <svc>` |
| image pull | `describe pod` events; registry credentials, digest, architecture |

A crash loop is the application exiting. A pod that is Running but unready is failing its readiness probe: read the probe path and logs before blaming the cluster. Check `kubectl config current-context` before any mutation.

## hygiene

- Namespaces per environment or team with ResourceQuota and LimitRange.
- Default-deny NetworkPolicy, then explicit allows (confirm your CNI enforces it).
- Pod Security Admission at `restricted` where possible; no `privileged`, no hostPath for app data, no cluster-admin bindings for workloads.
- Secrets from an external store (CSI driver or operator) or sealed/encrypted in git; base64 is not encryption. Prefer short-lived, projected service account tokens with workload identity.
- Helm: use `--atomic --timeout` for upgrades; pass a values file rather than `--reuse-values` (it silently ignores new chart defaults). Render with `helm template` and review. Kustomize overlays per environment, bases not edited in place.
- GitOps (Argo CD, Flux): the repo is the source of truth; manual `kubectl edit` gets reverted, which is the point. Promote by changing a pinned digest in git.

## sources

- Kubernetes documentation, "Configure Quality of Service for Pods" and "Resource Management for Pods and Containers": QoS class rules; a limit without a request makes the request default to the limit.
