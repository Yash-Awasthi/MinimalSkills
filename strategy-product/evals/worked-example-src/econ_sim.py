"""Five measured demonstrations for product strategy. numpy only, fixed seeds. Every input is an explicit assumption (illustrative, not market data)."""
import numpy as np
rng = np.random.default_rng(11)

print("1. +10% price change, revenue and profit under two demand models")
print("   (a) first-order: q' = q(1 + e*dp)        (b) constant elasticity: q' = q(1+dp)**e")
print(f"   {'e':>5} | {'rev, linear':>11} {'rev, const-e':>12} | profit at 70% margin (lin / const) | profit at 20% margin (lin / const)")
dp = 0.10
for e in (-0.5, -1.0, -2.0, -3.0):
    ql, qc = 1 + e * dp, (1 + dp) ** e
    rev_l, rev_c = (1 + dp) * ql, (1 + dp) * qc
    row = f"   {e:5.1f} | {rev_l - 1:+10.1%} {rev_c - 1:+11.1%} |"
    for margin in (0.70, 0.20):
        c = 1 - margin                                          # unit cost as a share of the old price
        base = 1 - c
        pl, pc = ((1 + dp) - c) * ql / base - 1, ((1 + dp) - c) * qc / base - 1
        row += f" {pl:+7.1%} /{pc:+7.1%}          |"
    print(row)

print("\n2. RICE ranking under input uncertainty (6 items; each input varied lognormally, sigma 0.3 on reach/effort, +-1 step on impact, +-0.15 on confidence)")
items = {"Scheduled export": (1200, 2, 0.8, 2), "Bulk edit": (800, 1, 0.8, 3), "SSO": (300, 3, 0.5, 6),
         "Mobile approvals": (900, 2, 0.5, 5), "Audit log": (250, 2, 0.8, 2), "Dark mode": (2000, 0.5, 0.8, 2)}
names = list(items); base = np.array([r * i * c / e for r, i, c, e in items.values()])
print("   point scores:", {n: round(float(s)) for n, s in zip(names, base)}, "-> order:", [names[i] for i in np.argsort(-base)])
N = 20000; top = np.zeros(len(names)); rank_sd = []
ranks = np.zeros((N, len(names)))
for t in range(N):
    sc = []
    for r, i, c, e in items.values():
        r2 = r * rng.lognormal(0, 0.3); e2 = e * rng.lognormal(0, 0.3)
        i2 = float(np.clip(i + rng.choice([-0.5, 0, 0.5]), 0.25, 3)); c2 = float(np.clip(c + rng.uniform(-0.15, 0.15), 0.2, 1))
        sc.append(r2 * i2 * c2 / e2)
    sc = np.array(sc); order = np.argsort(-sc); top[order[0]] += 1; ranks[t, order] = np.arange(1, len(names) + 1)
for n, tp, rk in zip(names, top / N, ranks.T):
    print(f"   {n:17s} first in {tp:5.1%} of draws | rank 10th-90th percentile: {int(np.percentile(rk,10))}-{int(np.percentile(rk,90))}")

print("\n3. LTV is a function of the churn assumption (ARPA $100/month, 80% gross margin, CAC $900)")
for churn in (0.02, 0.03, 0.05, 0.08, 0.12):
    life = 1 / churn; ltv = 100 * 0.8 * life
    print(f"   monthly churn {churn:4.0%}: expected life {life:5.1f} months, LTV ${ltv:7.0f}, LTV/CAC {ltv/900:4.1f}, payback {900/(100*0.8):.1f} months")

print("\n4. bottom-up market size, 3 inputs with triangular ranges (low, mode, high); 100,000 draws")
accounts = rng.triangular(8_000, 20_000, 60_000, 100_000)          # reachable accounts
adopt = rng.triangular(0.01, 0.04, 0.12, 100_000)                   # share that buys within 3 years
arpa = rng.triangular(3_000, 6_000, 12_000, 100_000)                # annual revenue per account
rev = accounts * adopt * arpa
p10, p50, p90 = np.percentile(rev, [10, 50, 90])
print(f"   point estimate (all modes): ${20_000*0.04*6_000/1e6:,.1f}M | simulated P10 ${p10/1e6:,.1f}M, P50 ${p50/1e6:,.1f}M, P90 ${p90/1e6:,.1f}M  (P90/P10 = {p90/p10:.1f}x)")
share = np.array([np.var(np.log(x)) for x in (accounts, adopt, arpa)]); share = share / share.sum()
print(f"   share of the spread in log-revenue from: reachable accounts {share[0]:.0%}, adoption {share[1]:.0%}, ARPA {share[2]:.0%}")

print("\n5. flat-rate AI plan: $20/month, cost $0.02 per task, tasks/month lognormal (median 300, sigma 1.4), 100,000 users")
tasks = rng.lognormal(np.log(300), 1.4, 100_000); cost = tasks * 0.02
neg = (cost > 20).mean(); margin = 1 - cost.sum() / (20 * len(tasks))
print(f"   mean tasks {tasks.mean():,.0f}; users costing more than they pay: {neg:.1%}; the top 5% of users generate {np.sort(cost)[-5000:].sum()/cost.sum():.0%} of the cost; blended gross margin {margin:.1%}")
cap = np.minimum(tasks, 800); cost2 = cap * 0.02; over = (tasks > 800).mean()
print(f"   with a fair-use cap of 800 tasks: users hitting the cap {over:.1%}; blended gross margin {1 - cost2.sum()/(20*len(tasks)):.1%}")
tier = np.where(tasks <= 800, 20.0, 20.0 + (tasks - 800) * 0.04)    # overage billed at 2x cost
print(f"   with overage at $0.04/task above 800: blended gross margin {1 - cost.sum()/tier.sum():.1%}, users still unprofitable {(cost > tier).mean():.1%}")
