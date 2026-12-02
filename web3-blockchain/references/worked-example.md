# worked example: the vault inflation attack, in exact integer arithmetic

Load when you write or review a vault, a share-price system, or anything that divides. The simulation mirrors Solidity's integer arithmetic (floor division, no floats) in Python and reproduces the share math of a naive ERC-4626 vault and of OpenZeppelin's virtual-share formula (v4.9 and later, checked against the v5.4.0 source). **It is arithmetic only: there is no compiler or EVM in the sandbox, so it does not run contracts, gas or reentrancy.** Python 3.12.3; the script is `evals/worked-example-src/vault_sim.py` and its output is identical on repeated runs.

## the attack in one paragraph

Attacker deposits 1 wei into an empty vault and receives 1 share. They then send tokens straight to the vault (a plain transfer, no shares minted), so one share is now worth about 10,000 tokens. A victim deposits; the vault computes `shares = assets * supply / totalAssets` with floor division and, if the deposit is not much larger than the donation, mints 0 or 1 shares. The attacker redeems their share and takes the victim's money.

## results (attacker deposits 1 wei, donates 10,000 tokens, a victim then deposits)

```
naive vault            victim 10,000: victim shares 0          victim loss +10,000.0000 tokens  attacker profit +10,000.0000
naive vault            victim 20,000: victim shares 1          victim loss  +5,000.0000 tokens  attacker profit  +5,000.0000
OpenZeppelin offset 0  victim 10,000: victim shares 1          victim loss  +3,333.3333 tokens  attacker profit  -3,333.3333
OpenZeppelin offset 0  victim 20,000: victim shares 3          victim loss  +2,000.0000 tokens  attacker profit  -4,000.0000
OpenZeppelin offset 6  victim 10,000: victim shares 1,999,999  victim loss     +0.0025 tokens   attacker profit  -4,999.9987
OpenZeppelin offset 6  victim 20,000: victim shares 3,999,999  victim loss     +0.0017 tokens   attacker profit  -4,999.9992
OpenZeppelin offset 18 victim 10,000: victim shares 1,999,999,999,999,999,999   victim loss +2500 wei   attacker profit -5,000.0000
OpenZeppelin offset 18 victim 20,000: victim shares 3,999,999,999,999,999,999   victim loss +1666 wei   attacker profit -5,000.0000
```

| reading | meaning |
| --- | --- |
| naive vault, victim deposit equals the donation | the victim gets **0 shares** and loses everything; the attacker nets the victim's deposit |
| naive vault, victim deposits twice the donation | still loses half: rounding down to 1 share is enough |
| OpenZeppelin, offset 0 | the attack **loses** money for the attacker, so nobody profits, **but the victim still loses 3,333 tokens** in this extreme case: the virtual shares capture value. OpenZeppelin documents this trade-off |
| offset 6 | the victim's loss falls to a quarter of a hundredth of a token (0.0025) |
| offset 18 | the victim's loss is a couple of thousand wei |

Takeaways: the mitigation works by **changing the economics and precision**, not by making the attack impossible. "Unprofitable" is not "harmless": at the default offset a victim can still be hurt by a griefing attacker. Choose the offset against the asset's decimals and the largest realistic donation, and test the extreme case, not the typical one.

## the rounding-direction bug

A vault where one share is worth 3 assets, an attacker who deposits 1 wei and redeems the shares, 1,000 times:

```
round up  (wrong):  attacker net +1000 wei; vault total assets 3,000,000 -> 2,999,000
round down (right): attacker net -1000 wei; vault total assets 3,000,000 -> 3,001,000
```

Rounding shares **up** on deposit mints a share for 1 wei that redeems for more than 1 wei, and the vault pays the difference every cycle. Rounding **down** makes each dust deposit a donation. Both directions should favor the vault: shares down on deposit, assets down on redeem, shares up on withdraw, assets up on mint.

(My first version of this simulation reported "net +0" for the round-down case. The attacker's lost wei was not being counted. Fixed, and the result is now -1000. Check your accounting of both sides.)

## what to do with it

1. Write the invariant: assets backing the shares are at least the value of the shares issued.
2. Write the attack as a test before choosing the mitigation: deposit 1 wei, donate, victim deposits, victim redeems; assert the victim's loss is below a stated tolerance at your offset.
3. Fuzz the rounding: for random sequences of deposit, redeem, donate, assert the vault's assets never decrease relative to shares outstanding.
4. Consider a deployer seed deposit (dead shares) as a second layer.
5. Run the same scenarios on the real contract in Foundry (fork and invariant tests); this simulation shows the arithmetic, not your code.

## what this does not cover

Reentrancy and callbacks, gas, access control, oracle manipulation, token quirks (fee-on-transfer, rebasing), flash-loan sequencing, ERC-4626 `maxDeposit` and slippage-check interfaces, and the behavior of a real implementation. A passing simulation says the formula is sound under these scenarios, not that a contract is safe.
