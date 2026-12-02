# compliance

Load when mapping controls, preparing audit evidence, answering a framework gap, or handling a breach-notification clock. Framework versions and thresholds change: confirm the current version and the exact requirement text before quoting a control to an auditor or customer.

## evidence rule

A control is not in place because a document says it is. Evidence is the configuration, command output, screenshot, ticket or log that proves it, with a date and a system name.

| claim | proof |
| --- | --- |
| encryption at rest | configuration export or CLI output, dated |
| quarterly access reviews | review tickets or sign-offs for each quarter in the period |
| logging enabled | trail or log-source status plus a recent real event |
| timely patching | scanner export with versions and dates |
| MFA enforced | identity provider policy plus a test login |
| backups restorable | restore drill record with what was restored and verified |
| change review | merged PRs with approvals linked to tickets |
| prompt offboarding | recent leavers with access revocation timestamps |

Auditors reject stale proof. Typical freshness expectations (confirm with your auditor): configuration exports within weeks of the audit date; screenshots dated and showing the system; access reviews for every cycle in the period without gaps; penetration test annually with remediation tracked; restore drills at the frequency your own policy states.

## mapping frameworks

| framework | unit | typical evidence |
| --- | --- | --- |
| SOC 2 | trust services criteria and your controls | policies, configs, tickets across a period (Type II) |
| ISO/IEC 27001:2022 | ISMS clauses and Annex A controls | statement of applicability, risk register, audit records |
| PCI DSS v4.0.1 | 12 requirements | scan reports, segmentation tests, configuration evidence (v4.0.1 is the active version; v4.0 retired 31 Dec 2024) |
| HIPAA Security Rule | administrative, physical, technical safeguards | risk analysis, access logs, policies |
| GDPR | articles | records of processing, DPAs, DPIAs, breach register |

One control can serve several frameworks: map once, reference many times. Anchors auditors ask about by id:

- **SOC 2**: Security (the Common Criteria, CC1 to CC9) is the required category; availability, confidentiality, processing integrity and privacy are optional. CC6 logical and physical access, CC7 system operations and monitoring, CC8 change management. SOC 2 is an attestation report over a period and a system description, not a certification.
- **ISO 27001:2022 Annex A**: 93 controls (down from 114 in the 2013 edition) in four themes: organizational (A.5, 37 controls), people (A.6, 8), physical (A.7, 14), technological (A.8, 34). Eleven controls are new in 2022, including A.5.7 threat intelligence, A.5.23 information security for cloud services, A.5.30 ICT readiness for business continuity, A.7.4 physical security monitoring, A.8.9 configuration management, A.8.10 information deletion, A.8.11 data masking, A.8.12 data leakage prevention, A.8.16 monitoring activities, A.8.23 web filtering and A.8.28 secure coding. Other examples: A.5.15 access control, A.8.8 management of technical vulnerabilities. Every control gets a line in the Statement of Applicability, included or excluded with a justification.
- **PCI DSS v4.0.1** (published June 2024 as a limited revision with no new or removed requirements; v4.0 retired 31 December 2024): the 51 future-dated requirements became mandatory on 31 March 2025, including 6.4.3 (payment-page scripts are inventoried, authorized and justified) and 11.6.1 (change and tamper detection on payment pages). The council has signalled a further revision (a feedback period ran in 2026), so confirm the current version before quoting. Requirement 3 protects stored account data, 4 protects data in transit, 10 logs and monitors, 11 tests security regularly. Scope reduction (segmentation, tokenization, hosted payment fields) is the most effective cost lever; segmentation is proven by testing, not diagrams.
- **GDPR**: Art. 28 processor contracts, Art. 30 records of processing, Art. 32 security of processing, Art. 33 breach notification to the authority (within 72 hours of becoming aware, where required), Art. 35 impact assessments for high-risk processing.
- **HIPAA**: the risk analysis is the most commonly missing artifact.

## gap records

```
control:  A.8.16 monitoring activities
status:   partial
gap:      alerts route to an unmonitored mailbox
risk:     detection delay over a day
action:   route to on-call; test with a synthetic event
owner:    platform
due:      <date>
```

Use a fixed vocabulary so reports compare across periods: `in place` (tested, evidence dated), `partial` (exists with a named gap), `absent`, `not applicable` (with the reason). "In progress" without an owner and date is not a status.

## audit preparation

1. Freeze scope: systems, period, framework version.
2. Build the evidence index before the auditor asks: one row per control with id, text, owner, system, artifact path, date, sampling method.
3. Sample properly: random within the period, not the three easiest; keep the population list and seed so the sample is reproducible.
4. Pre-read artifacts for stale dates, wrong system names and redaction misses.
5. Log every request and every artifact provided.

## breach clock

The notification clock starts when you become aware, not when you finish investigating. Record the awareness timestamp first. Decide whether notification is required against the risk to individuals and record the reasoning even when the answer is no. Processors notify controllers without undue delay; controllers own regulator filings. US state laws, sector rules and contracts have different clocks and content; a single incident can trigger many. Involve legal counsel early.

## claims discipline

- No certification claim from a checklist, and no "compliant" without a scope statement.
- A control tested in one account or region does not cover the organization.
- A vendor's attestation is evidence about the vendor, not about your integration; check its period and system list.
- Marketing may cite a SOC 2 report only with its type, period and scope; never "SOC 2 certified".

## sources

- ISO/IEC 27001:2022 Annex A structure (93 controls; 37/8/14/34; 114 to 93; 11 new controls) as reported consistently by ISACA, ANSI and certification bodies.
- PCI SSC and assessor materials on PCI DSS v4.0.1 (published June 2024, v4.0 retired 31 December 2024, future-dated requirements mandatory 31 March 2025, requirements 6.4.3 and 11.6.1 effective 31 March 2025).
