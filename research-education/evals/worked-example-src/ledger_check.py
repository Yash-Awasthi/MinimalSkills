#!/usr/bin/env python3
"""Check a research claim ledger against the rules in the research-education skill.
usage: python ledger_check.py ledger.json     exit 0 no errors, 1 errors (warnings never fail the run)

ledger.json: {"as_of": "YYYY-MM-DD", "claims": [{"id","claim","verdict","confidence","time_sensitive"?,"as_of"?,
   "sources":[{"title","authors","year","venue","id"(doi or url),"locator","kind":"primary|secondary","origin","read":"full|abstract|snippet|none","quote"?,"retraction_checked"?}]}]}
Verdicts: confirmed, supported, weak, unverified, contradicted, rejected."""
import json, sys
from collections import Counter

VERDICTS = {"confirmed", "supported", "weak", "unverified", "contradicted", "rejected"}

def check(ledger):
    errors, warns = [], []
    for c in ledger["claims"]:
        cid, v, srcs = c["id"], c["verdict"], c.get("sources", [])
        if v not in VERDICTS: errors.append(f"{cid}: unknown verdict '{v}'"); continue
        if v == "unverified":
            if srcs: warns.append(f"{cid}: marked unverified but lists sources; read them or leave the list empty")
            continue
        if not srcs: errors.append(f"{cid}: verdict '{v}' with no sources"); continue
        for s in srcs:
            for field in ("title", "year", "id", "locator", "origin", "kind", "read"):
                if not s.get(field): errors.append(f"{cid}: source '{s.get('title','?')[:30]}' missing {field}")
            if len(s.get("quote", "").split()) > 15: errors.append(f"{cid}: quote from '{s['title'][:30]}' is over 15 words; paraphrase")
            if s.get("kind") == "primary" and s.get("retraction_checked") is False: warns.append(f"{cid}: retraction/correction status not checked for '{s['title'][:30]}'")
        origins = {s["origin"] for s in srcs}
        primary_full = [s for s in srcs if s.get("kind") == "primary" and s.get("read") == "full"]
        primary_any = [s for s in srcs if s.get("kind") == "primary"]
        if v == "confirmed" and not primary_full: errors.append(f"{cid}: 'confirmed' needs a primary source read in full (read levels: {[s.get('read') for s in primary_any]})")
        if v == "supported" and not primary_any and not srcs: errors.append(f"{cid}: 'supported' needs a source")
        if len(srcs) > len(origins): warns.append(f"{cid}: {len(srcs)} sources but only {len(origins)} independent origin(s); echoes count once")
        if v in ("confirmed", "supported") and len(origins) < 2 and c.get("confidence") == "high": warns.append(f"{cid}: 'high' confidence from a single origin")
        if c.get("time_sensitive") and not (c.get("as_of") or ledger.get("as_of")): errors.append(f"{cid}: time-sensitive claim has no as-of date")
    return errors, warns

def main(path):
    ledger = json.load(open(path)); errors, warns = check(ledger)
    counts = Counter(c["verdict"] for c in ledger["claims"])
    print(f"{len(ledger['claims'])} claims | " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    for e in errors: print("ERROR:", e)
    for w in warns: print("WARN: ", w)
    print(f"{len(errors)} error(s), {len(warns)} warning(s)")
    return 1 if errors else 0

if __name__ == "__main__": sys.exit(main(sys.argv[1]))
