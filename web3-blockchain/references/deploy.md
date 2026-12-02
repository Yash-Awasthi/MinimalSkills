# deploy

Load for deployment, key management, multisig, monitoring, audits and incident response. Mainnet actions are irreversible and often involve other people's money: confirm each with the user.

## before any mainnet action

Confirm explicitly with the user: the chain and network, the contract addresses and commit hash, who holds the keys, the amounts, the rollback or pause plan, and that tests, a fork rehearsal and (for contracts holding meaningful value) an audit are done. If any is missing, stop and say which.

## deployment procedure

1. Freeze the commit; build with pinned compiler, optimizer and dependency versions; record them.
2. Run the full test suite, static analysis and gas snapshot on that commit.
3. Rehearse the deploy script on a local fork of the target chain at a pinned block; check resulting state, ownership, roles and parameters with assertions in the script.
4. Deploy to a public testnet; exercise the critical flows, including failure and permission paths.
5. Mainnet: deploy from a dedicated deployer account, set parameters, transfer ownership and roles to the multisig, renounce deployer privileges, and verify source code on the explorer.
6. Post-deploy checks: read back every critical parameter, owner, role, implementation address and initialization state; confirm events and ABIs.
7. Launch with limits (deposit caps, rate limits, allowlists if appropriate), raised gradually as confidence and monitoring grow.
8. Publish addresses, ABIs, commit hash, audit reports and the security contact.

Use deterministic, scripted deployments (Foundry scripts or equivalent) kept in the repository, not manual console steps. Record transactions and constructor arguments.

## keys and custody

- Private keys and seed phrases never appear in the repository, CI logs, prompts, chat or an AI agent's context. If one does, treat it as compromised: move funds and rotate.
- Hardware wallets for deployer and admin keys; multisig (for example a Safe) for ownership with signers on separate devices and people, thresholds that tolerate loss of a signer, and a documented signer rotation process.
- Separate keys by purpose: deployer, admin, operations, relayer. Relayers and bots get small balances and tight permissions, one nonce queue per key, rate limits and circuit breakers that stop on repeated RPC failures.
- Timelocks on parameter changes and upgrades so users can exit; a clearly defined emergency path with its own limits.
- Back up recovery material offline and test recovery.
- Do not use environment variables in shared CI for production keys; use a signing service or manual signing ceremonies.

## monitoring

Watch on-chain events and state: large transfers, privileged calls, parameter changes, pause and upgrade events, oracle deviations, invariant checks computed off-chain, unusual gas or failed transaction spikes, and balance anomalies. Alert to people who can act, with runbooks. Monitor dependencies too (oracles, bridges, RPC health) and upstream protocol announcements. Keep an off-chain record of expected state to compare against.

## incident response

1. Detect and confirm quickly; assign an incident lead.
2. Contain: pause if a pause exists and is appropriate, revoke approvals and roles, stop relayers, rate-limit; coordinate with integrators.
3. Preserve evidence: transaction hashes, traces, logs, block numbers.
4. Communicate honestly and promptly with users, partners, exchanges and security contacts; engage security responders and, where applicable, law enforcement.
5. Remediate: fix, test on a fork replaying the exploit, deploy via the normal governance path.
6. Post-mortem: root cause, detection gap, actions with owners. Add the exploit as a regression test.

Plan for a negotiated return or bounty process in advance. Have a published security contact and a bug bounty.

## audits

Audits find bugs; they do not prove safety. Prepare the spec, invariants, threat model and documentation; freeze the commit; budget time to fix and re-review findings; consider multiple independent reviews for large TVL; add competitive audits or a bug bounty; and re-audit significant changes. Publish the report and track fixes by finding id.

## legal and compliance awareness

Token distributions, trading and custody can fall under securities, commodities, money-transmission, tax and sanctions rules that vary by jurisdiction. Flag these to the user and recommend qualified legal advice; do not give legal conclusions.
