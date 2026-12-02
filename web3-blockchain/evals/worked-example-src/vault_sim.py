"""Integer-exact simulation of ERC-4626 share math (Solidity floor division). No EVM: arithmetic only.
NaiveVault   : the classic early implementation (first deposit 1:1, then assets * supply / totalAssets).
OZVault(k)   : OpenZeppelin >= 4.9 formula with virtual shares and assets and a decimals offset k:
               shares = assets * (supply + 10**k) // (totalAssets + 1);   assets = shares * (totalAssets + 1) // (supply + 10**k)"""
from dataclasses import dataclass, field

E18 = 10 ** 18

@dataclass
class Vault:
    offset: int | None = None          # None = naive vault
    total_assets: int = 0
    supply: int = 0
    shares: dict = field(default_factory=dict)
    def to_shares(self, assets, ceil=False):
        if self.offset is None:
            if self.supply == 0: return assets
            num, den = assets * self.supply, self.total_assets
        else:
            num, den = assets * (self.supply + 10 ** self.offset), self.total_assets + 1
        return -(-num // den) if ceil else num // den
    def to_assets(self, shares):
        if self.offset is None: return 0 if self.supply == 0 else shares * self.total_assets // self.supply
        return shares * (self.total_assets + 1) // (self.supply + 10 ** self.offset)
    def deposit(self, who, assets, ceil=False):
        s = self.to_shares(assets, ceil); self.total_assets += assets; self.supply += s
        self.shares[who] = self.shares.get(who, 0) + s; return s
    def donate(self, assets): self.total_assets += assets                      # a plain token transfer: no shares minted
    def redeem(self, who, shares):
        a = self.to_assets(shares); self.shares[who] -= shares; self.supply -= shares; self.total_assets -= a; return a

def attack(make, donation, victim_deposit):
    v = make(); a_sh = v.deposit("attacker", 1)                                 # 1 wei
    v.donate(donation)                                                          # front-run: inflate the share price
    v_sh = v.deposit("victim", victim_deposit)
    got_victim = v.redeem("victim", v_sh) if v_sh else 0
    got_attacker = v.redeem("attacker", a_sh)
    return dict(victim_shares=v_sh, victim_loss=victim_deposit - got_victim, attacker_profit=got_attacker - 1 - donation)

fmt = lambda x: f"{x / E18:+,.4f} tokens" if abs(x) >= 10 ** 12 else f"{x:+d} wei"
X = 10_000 * E18
print("scenario: attacker deposits 1 wei, then donates 10,000 tokens straight to the vault, then a victim deposits")
for label, make in [("naive vault           ", lambda: Vault(None)), ("OpenZeppelin offset 0 ", lambda: Vault(0)),
                    ("OpenZeppelin offset 6 ", lambda: Vault(6)), ("OpenZeppelin offset 18", lambda: Vault(18))]:
    for vd_label, vd in (("victim deposits 10,000", X), ("victim deposits 20,000", 2 * X)):
        r = attack(make, X, vd)
        print(f"  {label} {vd_label}: victim shares {r['victim_shares']:>26,}  victim loss {fmt(r['victim_loss']):>22}  attacker profit {fmt(r['attacker_profit']):>22}")

print("\nrounding direction: shares minted on deposit rounded UP (wrong) vs DOWN (right), vault where 1 share = 3 assets")
for label, ceil in (("round up  (wrong)", True), ("round down (right)", False)):
    v = Vault(0); v.supply, v.total_assets = 1_000_000, 3_000_000                # price 3 assets per share (offset-0 virtual terms ignored for clarity)
    v.shares["lp"] = 1_000_000; v.offset = None
    cash = 0; cycles = 0
    for _ in range(1000):
        s = v.to_shares(1, ceil=ceil)                                          # deposit 1 wei
        if s == 0: cycles += 1; cash -= 1; v.deposit("atk", 1); continue    # the vault keeps the wei and mints nothing: the attacker is down 1 wei
        v.deposit("atk", 1, ceil=ceil); cash += v.redeem("atk", s) - 1; cycles += 1
    print(f"  {label}: 1000 deposit-1-wei-then-redeem cycles -> attacker net {cash:+d} wei; vault total assets now {v.total_assets:,}")
