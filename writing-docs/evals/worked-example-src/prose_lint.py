#!/usr/bin/env python3
"""Editing aid for machine-sounding prose. NOT an AI detector: marker words are population-level signals and say nothing reliable about one text.
usage: python prose_lint.py file.md [--json] [--keep-code]     (code blocks, inline code and table rows are skipped unless --keep-code)
Categories: MEASURED (words with excess use in 2024 PubMed abstracts, Kobak et al. 2024), TELL (commonly reported openers, fillers, puffery), STRUCTURE (rhythm and density)."""
import json, re, statistics, sys

MEASURED = r"\b(delv(?:e|es|ed|ing)|showcas(?:e|es|ed|ing)|underscor(?:e|es|ed|ing)|crucial)\b"
TELLS = {
  "opener/closer": r"(great question|in this (?:article|post|guide),? we(?:'ll| will)|i hope this helps|let me know if|feel free to|in conclusion|to sum up|overall,|ultimately,)",
  "throat-clearing": r"(it(?:'s| is) (?:important|worth) (?:to )?not(?:e|ing)|it should be noted|needless to say)",
  "puffery": r"\b(seamless(?:ly)?|robust|leverag(?:e|es|ed|ing)|tapestry|landscape|unlock(?:s|ed|ing)?|empower(?:s|ed|ing)?|game-chang(?:ing|er)|cutting-edge|revolutioni[sz](?:e|es|ed|ing)|supercharg(?:e|es|ed|ing))\b",
  "not just X but Y": r"(not just [^.;]{1,60}, but |more than just |not only [^.;]{1,60} but also )",
  "connective padding": r"\b(additionally|moreover|furthermore)\b",
}

def prepare(text, keep_code):
    if keep_code: return text
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"`[^`]*`", " ", text)
    text = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("|"))
    return re.sub(r"^---\n.*?\n---\n", " ", text, flags=re.S)           # frontmatter

def analyze(raw, keep_code=False):
    text = prepare(raw, keep_code); words = re.findall(r"[A-Za-z0-9'’-]+", text); n = max(len(words), 1)
    out = {"words": n, "hits": {}, "metrics": {}}
    out["hits"]["MEASURED"] = [m.group(0).lower() for m in re.finditer(MEASURED, text, re.I)]
    for k, pat in TELLS.items(): out["hits"][k] = [m.group(0).lower() for m in re.finditer(pat, text, re.I)]
    hedges = len(re.findall(r"\b(may|might|could|potentially|arguably|perhaps)\b", text, re.I))
    out["metrics"]["hedge words per 100 words (a few is normal; stacking is the tell)"] = round(hedges * 100 / n, 1)
    out["metrics"]["em dashes per 1000 words"] = round(text.count("\u2014") * 1000 / n, 1)
    sents = [s for s in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", text)) if len(s.split()) > 2]
    lens = [len(s.split()) for s in sents] or [0]
    out["metrics"]["sentence length mean / sd"] = f"{statistics.mean(lens):.1f} / {statistics.pstdev(lens):.1f}"
    lines = [l for l in text.splitlines() if l.strip()]; bullets = sum(1 for l in lines if re.match(r"\s*([-*]|\d+\.)\s", l))
    out["metrics"]["bullet lines %"] = round(100 * bullets / max(len(lines), 1))
    paras = [p for p in re.split(r"\n\s*\n", text) if len(p.split()) > 8]
    out["metrics"]["paragraphs ending in a summary-style sentence"] = sum(1 for p in paras if re.search(r"(overall|ultimately|in short|in essence)[, ][^.]*\.\s*$", p.strip(), re.I))
    return out

def main():
    path = sys.argv[1]; res = analyze(open(path).read(), "--keep-code" in sys.argv)
    if "--json" in sys.argv: print(json.dumps(res, indent=1)); return
    n = res["words"]; total = sum(len(v) for v in res["hits"].values())
    print(f"{path}: {n} words | tell hits {total} ({total * 1000 / n:.1f} per 1000 words)")
    for k, v in res["hits"].items():
        if v: print(f"  {k:18s} {len(v):3d}  {sorted(set(v))[:6]}")
    for k, v in res["metrics"].items(): print(f"  {k}: {v}")

if __name__ == "__main__": main()
