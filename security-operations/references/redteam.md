# redteam

Load for planning authorized adversary simulation, purple-team exercises and detection engineering. This file covers engagement governance and defensive value. It deliberately does not provide operational tradecraft for evading defenses or building implants; that work belongs with an accredited team operating under its own rules and legal agreements.

## plan before any action

1. **Objective**: a business-relevant goal (reach a data store, test a process, validate detection of a specific behavior), not "get in".
2. **Entry assumption**: external, assumed breach, insider, or supply chain.
3. **Rules of engagement**: allowed and forbidden techniques, excluded systems (safety-critical, third-party, fragile), testing windows, notification threshold, emergency contact, data-handling rules.
4. **Detection goals**: what the defenders should see and by when; how success is scored.
5. **Stop conditions**, written before the first action: live adversary found, real data exposure, service degradation, scope doubt.
6. **Deconfliction**: a trusted agent on the defending side who can tell an exercise from a real incident, and a clear way to halt.

An engagement without a stop condition becomes an incident.

## purple teaming

Treat the exercise as a control test, not a contest. For each technique class in scope (map to a shared framework such as MITRE ATT&CK so both sides use the same ids): execute a safe, bounded variant, check whether telemetry was produced, whether an alert fired, whether a person responded, and how long each took. Record misses as detection gaps with a remediation owner. Repeat after the fix to confirm closure.

| phase | question for the defender |
| --- | --- |
| initial access | would we notice a valid-but-unusual login or an exposed-service probe |
| execution and persistence | would a new service, scheduled task or token be flagged against a baseline |
| privilege escalation and credential access | do least privilege and secret handling limit the blast radius |
| lateral movement | does segmentation and identity logging expose the path |
| collection and exfiltration | does egress control or data-loss monitoring see volume or destination anomalies |

Map every exercised action to a technique id and a log source. An unmapped action is an unreported action.

## detection engineering

| signal | typical source | rule shape |
| --- | --- | --- |
| new service or scheduled task created | endpoint and OS logs | name not in baseline, unusual parent |
| access to credential stores | endpoint telemetry | process requesting sensitive memory or files |
| cloud metadata endpoint used from a workload | flow logs, cloud audit logs | unexpected caller or volume |
| mass file modification | filesystem audit | rate over threshold |
| token reuse from two locations | identity provider logs | same token, impossible travel window |
| security tooling disabled | audit logs | any change to logging or detection settings |

Ship each rule with a test that should fire and a test that should stay quiet. Track precision (alerts that mattered) and time to detect. Retire rules nobody acts on. Prefer behavior and baseline-deviation detections over brittle indicators that expire.

## engagement hygiene

- Every artifact, account and callback created during the exercise has an owner and a kill date; payloads are stored encrypted and destroyed at closeout.
- No real user credentials or real personal data in exercise payloads.
- Social engineering only with explicit written approval naming targets, exclusions (such as executives or counsel unless listed) and a pre-agreed report path so training does not resemble a real incident.
- Notify per the threshold the moment a real vulnerability with immediate risk is found; do not hold it for the report.

## closeout

Verify every implant, account and callback is removed (check logs, not memory). Rotate any credentials used. Deliver a timeline with timestamps and technique ids, results against the detection goals, and gaps with owners and dates. Give the defending team the misses and the successes, and a plan to retest.
