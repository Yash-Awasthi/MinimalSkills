# observability

Load for metrics, logs, traces, alerts, incidents and postmortems.

## three signals

| signal | answers | cost |
| --- | --- | --- |
| metrics | is it healthy, how fast, how much | low (aggregated) |
| logs | what happened in this case | high (per event) |
| traces | where the time went across services | medium (sampled) |

Instrument all three on a request path; one alone cannot answer "why is it slow". Use OpenTelemetry-compatible instrumentation so the backend can change.

## what to measure

- Services (RED): request rate, error rate, duration (percentiles per route, not averages).
- Resources (USE): utilization, saturation, errors for CPU, memory, disks, pools, queues.
- Four golden signals: latency, traffic, errors, saturation. Separate 4xx from 5xx.
- Queues: depth, age of the oldest message, consumer lag.
- Business signal for key flows (checkouts completed), because a service can be "up" and useless.

## alerting

Alert on symptoms users feel, tied to a service level objective, not on causes. A CPU alert pages someone for a machine doing its job.

- Define an SLO (for example availability or latency over 30 days) and its error budget. Page on budget burn rate using multiple windows (a fast burn over a short window and a slower burn over a longer one), which catches both outages and slow leaks while ignoring blips. Burn rate is `(1 - success rate) / (1 - SLO)`: 1 spends the budget exactly over the SLO window, 14.4 spends a 30-day budget in about 2 days. The Google SRE Workbook's multiwindow, multi-burn-rate recipe for a 30-day window (the short window is one twelfth of the long one, and both must exceed the threshold to fire):

| severity | long window | short window | burn rate | budget spent by the time it fires |
| --- | --- | --- | --- | --- |
| page | 1 hour | 5 minutes | 14.4 | 2% |
| page | 6 hours | 30 minutes | 6 | 5% |
| ticket | 1 day | 2 hours | 3 | 10% |
| ticket | 3 days | 6 hours | 1 | 10% |
- Two kinds only: page (a human must act now) and ticket (next business day).
- Every page has a runbook, an owner and a dashboard link. No runbook, no page.
- Use `for:` durations or burn windows to avoid flapping; review alerts regularly and delete those nobody acted on.

```yaml
- alert: ApiHighErrorRate
  expr: sum(rate(http_requests_total{code=~"5.."}[5m])) / sum(rate(http_requests_total[5m])) > 0.02
  for: 10m
  labels: { severity: page }
  annotations: { runbook: "https://runbooks.example/api-error-rate" }
```

(A single-window threshold like this is illustrative; prefer the burn-rate pairs above, e.g. `err_ratio_1h > 14.4 * 0.001 and err_ratio_5m > 14.4 * 0.001` for a 99.9% SLO.)

## logs

Structured JSON, one event per line, with timestamp, level, service, version, request or trace id, hashed user id, outcome and latency. Never log tokens, passwords, full card numbers, secrets or raw bodies containing personal data. Sample noisy debug logs; keep errors complete. Set retention by data class and cost.

## traces

Propagate trace context across every hop, including queues. Span per outbound call with target and status. Head sampling (decide at the start) cannot guarantee that errors are kept; use tail-based sampling in a collector to keep all errors and slow traces and sample the rest. Treat span attributes as logs for privacy purposes.

## backups and recovery

Define recovery time and recovery point objectives from business need, not defaults. A backup that has not been restored is a hope. Test restores on a schedule and record the duration. Keep copies in a separate account or region with separate credentials.

## incident response

1. Declare, with severity (SEV1 customer-facing outage or data loss; SEV2 degraded with workaround; SEV3 internal). One incident commander, one communications owner, one channel.
2. Stabilize first: roll back, flag off, shed load, scale. Diagnose after mitigation.
3. Communicate on a clock (a first update quickly, then at a stated interval, even with no news): impact, action, next update time.
4. Keep a UTC timeline as you go (time, action, actor, result); memory reconstructs it wrongly.
5. Resolve, then run a blameless review soon after.

## postmortem

```
impact:   who was affected, how long, budget spent
timeline: detection, response, mitigation, resolution (UTC)
cause:    the trigger and the latent condition that let it happen
detection gap: why it took as long as it did to notice
actions:  owner, date, verifiable outcome (a test, an alert, a runbook step)
```

Blameless means the system is the subject: name the missing check, the alert that did not fire, the runbook step that was absent. Actions that are not turned into tickets with owners will recur.

## cost observability

Attribute cost per service, environment and tenant; untagged resources are unbudgetable. Watch telemetry itself: log volume and high-cardinality metrics are common surprise bills.

## sources

- Google SRE Workbook, "Alerting on SLOs" (burn rate definition, multiwindow multi-burn-rate table). OpenTelemetry documentation on head versus tail sampling.
