#!/usr/bin/env python3
"""Repository quality gate for the skills folder. Standard library only.
  python check_all.py                                      structure, links, eval files
  python check_all.py --run-examples                       also runs each skill's worked-example tests
Exit 0 all good, 1 any problem. A worked-example-src folder containing a file named .needs-assets is skipped (tests need generated media)."""
import argparse, json, re, subprocess, sys
from pathlib import Path

def structure(root: Path):
    problems, names = [], sorted(p.name for p in root.iterdir() if p.is_dir() and p.name not in ("eval-harness", "runs") and not p.name.startswith("."))
    for n in names:
        d = root / n; sk = d / "SKILL.md"
        if not sk.exists(): problems.append(f"{n}: no SKILL.md"); continue
        s = sk.read_text()
        m = re.match(r'---\nname: (.+)\ndescription: "(.+)"\n(license: .+\n)?---\n', s, re.S)
        if not m: problems.append(f"{n}: bad frontmatter"); continue
        if m.group(1) != n: problems.append(f"{n}: name mismatch ({m.group(1)})")
        refs = set(re.findall(r'(?<![\w\-]/)references/([\w\-]+\.md)', s)); ondisk = {f.name for f in (d / "references").glob("*.md")} if (d / "references").is_dir() else set()
        problems += [f"{n}: SKILL.md cites missing references/{r}" for r in sorted(refs - ondisk)]
        problems += [f"{n}: orphan references/{r}" for r in sorted(ondisk - refs)]
        for sc in set(re.findall(r'scripts/([\w\-]+\.py)', s)):
            if not (d / "scripts" / sc).exists(): problems.append(f"{n}: SKILL.md cites missing scripts/{sc}")
        for f in [sk, *(d / "references").glob("*.md")]:
            t = f.read_text()
            if t.count("```") % 2: problems.append(f"{f.relative_to(root)}: unbalanced code fence")
            for other, ref in re.findall(r'\b([a-z][a-z0-9\-]+)/references/([\w\-]+\.md)', t):
                if (root / other).is_dir() and not (root / other / "references" / ref).exists(): problems.append(f"{f.relative_to(root)}: broken cross-skill link {other}/references/{ref}")
        tj = d / "evals" / "tasks.json"
        if not tj.exists(): problems.append(f"{n}: no evals/tasks.json"); continue
        try:
            data = json.loads(tj.read_text()); ids = [t["id"] for t in data["tasks"]]
            if len(ids) != len(set(ids)): problems.append(f"{n}: duplicate task ids")
            for t in data["tasks"]:
                if not any(r["kind"] == "must" for r in t["rubric"]): problems.append(f"{n}/{t['id']}: no must item")
                if any(r["kind"] not in ("must", "must_not") or r["weight"] <= 0 for r in t["rubric"]): problems.append(f"{n}/{t['id']}: bad rubric item")
        except Exception as e: problems.append(f"{n}: tasks.json unreadable ({e})")
    return names, problems

def run_examples(root: Path):
    problems, ran = [], 0
    for src in sorted(root.glob("*/evals/worked-example-src")):
        if (src / ".needs-assets").exists(): print(f"  skip   {src.parent.parent.name} (needs generated assets)"); continue
        tests = sorted(src.glob("test_*.py")) + sorted(src.glob("*.test.mjs"))
        for t in tests:
            cmd = [sys.executable, t.name] if t.suffix == ".py" else ["node", "--test", t.name]
            r = subprocess.run(cmd, cwd=src, capture_output=True, text=True, timeout=300); ran += 1
            print(f"  {'ok  ' if r.returncode == 0 else 'FAIL'}   {src.parent.parent.name}/{t.name}")
            if r.returncode: problems.append(f"{src.parent.parent.name}/{t.name} failed:\n{(r.stdout + r.stderr)[-400:]}")
    return ran, problems

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--skills-dir", default="."); ap.add_argument("--run-examples", action="store_true"); a = ap.parse_args()
    root = Path(a.skills_dir); names, problems = structure(root)
    ev = sum(len(json.loads((root / n / "evals" / "tasks.json").read_text())["tasks"]) for n in names if (root / n / "evals" / "tasks.json").exists())
    print(f"{len(names)} skills, {ev} eval tasks; structure problems: {len(problems)}")
    if a.run_examples:
        ran, p2 = run_examples(root); problems += p2; print(f"{ran} example test files run; failures: {len(p2)}")
    for p in problems: print("PROBLEM:", p)
    sys.exit(1 if problems else 0)
