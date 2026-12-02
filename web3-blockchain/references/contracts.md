# contracts

Load for Solidity, Foundry, DeFi mechanics, vulnerability review, upgrades and gas. Compiler, EVM and library versions change behavior (checked arithmetic by default since 0.8; transient storage and a changed `selfdestruct` since the Cancun fork); read the pinned versions in the project and test against them. Two Cancun-era facts worth knowing: under EIP-6780, `SELFDESTRUCT` only transfers the balance and no longer deletes code or storage, except when it runs in the same transaction that created the contract (so CREATE2 "redeploy after selfdestruct" patterns and metamorphic contracts no longer work, and no design should rely on destroying a contract); and EIP-1153 transient storage (`TSTORE`/`TLOAD`) is cleared at the end of every transaction, which makes it a cheap home for reentrancy locks (Solidity 0.8.24 added the `tstore`/`tload` assembly builtins and the Cancun EVM target; check the installed compiler for higher-level support).

## solidity essentials

```solidity
function withdraw(uint256 amount) external nonReentrant {
    uint256 bal = balance[msg.sender];
    if (amount > bal) revert InsufficientBalance(amount, bal);   // checks
    balance[msg.sender] = bal - amount;                          // effects
    (bool ok, ) = msg.sender.call{value: amount}("");            // interaction last
    if (!ok) revert TransferFailed();
    emit Withdrawn(msg.sender, amount);
}
```

- Order: checks, effects, interactions. A guard is a second layer, not a replacement.
- Custom errors over revert strings (cheaper, typed). Events for every state change; indexers cannot read storage history.
- `immutable` and `constant` where possible. `unchecked` only where overflow is impossible and you can say why.
- Visibility is explicit; default to the narrowest. Initialize everything; avoid shadowing.
- Prefer `calldata` for read-only external arguments; pack storage deliberately but never at the expense of clarity in security-critical code.
- Do not rely on `block.timestamp` for precision beyond seconds-level tolerance, on `blockhash` or `prevrandao` for randomness (use a verifiable randomness source), or on `address(this).balance` as an accounting source (it can be forced up).
- Use `SafeERC20` for token transfers: some tokens do not return a boolean or return false instead of reverting.

## vulnerability classes (review each explicitly)

| class | what to check |
| --- | --- |
| reentrancy | state updated before external calls; cross-function and cross-contract reentrancy; read-only reentrancy through view functions used by other protocols |
| access control | every state-changing function has the right modifier; initializers protected; no unprotected `delegatecall`, `selfdestruct`-like or upgrade paths |
| arithmetic and rounding | division order, precision loss, rounding direction, zero and max values, decimals mismatch between tokens |
| oracle and price | manipulable spot prices, stale or zero feeds, wrong decimals, circuit breakers |
| token assumptions | fee-on-transfer, rebasing, ERC-777 hooks, non-standard returns, blacklists and pausing tokens, tokens with more or fewer than 18 decimals |
| signatures | replay across chains and contracts (domain separator, nonce, deadline), malleability (use a vetted ECDSA library), EIP-712 typed data, permit front-running |
| front-running and MEV | slippage and deadline parameters, commit-reveal where order matters, sandwiching, donation and first-depositor attacks |
| denial of service | unbounded loops, push payments that can revert, griefing through dust or forced ether |
| external calls | unchecked return values, gas assumptions, callbacks into untrusted code, `delegatecall` into mutable code |
| upgrades | storage layout compatibility, uninitialized implementations, initializer reuse, admin key trust |
| governance | flash-loan voting, proposal spam, timelock bypass |
| cross-chain | message replay, bridge trust, finality and reorg handling |

## Foundry testing

```bash
forge test -vvv --match-test testWithdraw
forge test --fuzz-runs 10000
forge coverage --report summary
forge snapshot --diff
forge script script/Deploy.s.sol --fork-url $RPC       # simulate; add --broadcast only when approved
```

| test type | use |
| --- | --- |
| unit | each function, each revert path, access control (expect revert for unauthorized callers) |
| fuzz | `testFuzz_*(uint256 x)` with `bound` to realistic ranges; properties not examples |
| invariant | `invariant_*` functions with handler contracts that exercise state transitions in random order |
| fork | real state, oracles and tokens at a pinned block |
| differential | compare against a reference implementation or a simple model |

Write the invariant test for conservation properties (total assets versus total shares, sum of balances) and check it breaks when you introduce a deliberate bug. Complement tests with static analysis (Slither, Aderyn), a stronger fuzzer (Echidna, Medusa) and, for critical math, symbolic or formal tools (Halmos, Certora). A passing fuzz run is evidence, not proof.

## DeFi mechanics and their failure modes

| primitive | invariant | classic failure |
| --- | --- | --- |
| constant-product AMM | reserves product does not decrease except by fees | spot-price manipulation, donation attacks, rounding in favor of the trader |
| lending market | total borrows are covered by collateral and supply | oracle manipulation at liquidation, bad debt from stale prices |
| vault (ERC-4626 style) | assets are at least the value of outstanding shares | first-depositor share inflation, rounding drain, donation to skew the exchange rate |
| staking and rewards | reward accounting is monotonic and sums correctly | late-depositor dilution, reward-token weirdness |
| stablecoin | collateral value exceeds liabilities under stress | oracle failure, liquidation spirals |

Defend vault inflation with virtual shares and assets (the OpenZeppelin formula since v4.9: `shares = assets * (totalSupply + 10**offset) / (totalAssets + 1)`), a minimum initial deposit by the deployer, or dead shares. Know what each achieves; in an exact-arithmetic simulation (worked-example.md) of an attacker depositing 1 wei and donating 10,000 tokens before a 10,000-token victim deposit: a naive vault gave the victim 0 shares and a 10,000-token loss (the attacker's profit); the OpenZeppelin formula at the default offset 0 made the attack unprofitable for the attacker (-3,333 tokens) but still cost the victim 3,333 tokens, because virtual shares capture value; at offset 6 the victim's loss fell to 0.0025 tokens. "Unprofitable" is not "harmless", so pick the offset deliberately and test it. OpenZeppelin's own docs say the mitigation does not fully prevent the attack and that virtual shares capture a very small part of accrued value. Round in favor of the vault on both directions (shares down on deposit, assets down on redeem): rounding shares up let an attacker net 1 wei per cycle at the vault's expense in the simulation. Assume any balance can change inside a single transaction through flash loans. Use TWAPs or decentralized feeds with staleness checks, and bound acceptable values.

## access control and governance

Use a role-based or ownable pattern from a maintained library, with two-step ownership transfer (a single-step transfer to a wrong address is permanent). Admin keys are multisigs; sensitive parameter changes sit behind a timelock so users can exit. If you add a pause, decide deliberately what it covers; pausing user withdrawals is a trust decision users should know about. Emit events for every privileged action.

## upgradeable contracts

Upgradeability replaces "code is law" with "admin is law". If required: use a standard, audited proxy pattern; keep implementation contracts uninitialized or locked; use initializer guards and disable initializers in constructors; preserve storage layout (append only; or use namespaced storage); run layout checks in CI; put the upgrade authority behind a multisig and timelock; test the upgrade on a fork with real state; plan migration or an immutable endpoint for the long run.

## gas

Gas costs differ by opcode, access (cold versus warm), and hard fork; do not memorize numbers. Measure with `forge test --gas-report` and `forge snapshot`. Optimize the few hot paths: fewer storage writes, cache storage reads in memory, batch operations, avoid unbounded loops, consider transient storage (EIP-1153) for state that must only live for one transaction, such as a reentrancy lock, where the target chain and compiler support it. Correctness and clarity beat micro-optimizations in security-critical code.

## pre-audit

1. Freeze the commit; the audit applies to that hash.
2. Provide the spec, invariants, threat model, trust assumptions and a deployment plan.
3. Static analysis clean or each finding justified in writing.
4. Strong test coverage on value-moving paths (fund flows, accounting, access control), with fuzz and invariant tests.
5. Documentation of external dependencies and their risks.
6. A plan for fixing findings, re-review of changes and, post-launch, a bug bounty and monitoring.

## sources

- OpenZeppelin Contracts ERC4626 (v5.4.0 source and v4.9 introduction PR #3979): virtual shares and assets, `_decimalsOffset()`, rounding directions, the documented caveat that the mitigation does not fully prevent the attack and that virtual shares capture a very small part of the value.
- EIP-6780 (SELFDESTRUCT only in the same transaction) and EIP-1153 (transient storage), both in the Cancun/Dencun fork; Solidity 0.8.24 release announcement (26 January 2024): `tstore`/`tload` builtins, Cancun EVM version, EIP-6780 behavior.
