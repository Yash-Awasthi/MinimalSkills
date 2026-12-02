#!/usr/bin/env python3
"""A/B eval harness for skills. Standard library only, model-agnostic.

A model is any shell command that reads one JSON object on stdin
    {"system": "...", "prompt": "..."}
and prints the response text on stdout. See examples/.

Commands:
  run     run every task with and without the skill, k times each
  grade   blind-grade each response against the task rubric (uses a model too)
  report  aggregate scores and a paired bootstrap interval across tasks
"""
import argparse, json, os, random, re, subprocess, sys, statistics as st
from pathlib import Path

BASELINE_SYSTEM = "You are a helpful assistant."
CONDS = ("baseline", "skill")

def load_tasks(skills_dir, skill):
    p = Path(skills_dir) / skill / "evals" / "tasks.json"
    return json.loads(p.read_text())["tasks"]

def skill_context(skills_dir, skill, with_refs=True):
    root = Path(skills_dir) / skill
    parts = [f"# SKILL: {skill}\n\n" + (root / "SKILL.md").read_text()]
    if with_refs and (root / "references").is_dir():
        for f in sorted((root / "references").glob("*.md")):
            parts.append(f"\n\n# REFERENCE: references/{f.name}\n\n" + f.read_text())
    return ("You have the following skill available. Follow it where it applies.\n\n" + "".join(parts))

def call_model(cmd, system, prompt, timeout=600):
    r = subprocess.run(cmd, shell=True, input=json.dumps({"system": system, "prompt": prompt}),
                       capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(f"model command failed ({r.returncode}): {r.stderr[:500]}")
    return r.stdout.strip()

def runs_dir(a): return Path(a.runs) / a.skill

def cmd_run(a):
    tasks = load_tasks(a.skills_dir, a.skill)
    ctx = skill_context(a.skills_dir, a.skill, not a.no_refs)
    for t in tasks:
        for cond in CONDS:
            system = BASELINE_SYSTEM if cond == "baseline" else ctx
            for i in range(a.k):
                out = runs_dir(a) / t["id"] / cond / f"{i}.txt"
                if out.exists() and not a.force: continue
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(call_model(a.model_cmd, system, t["prompt"]))
                print(f"ran {t['id']} {cond} #{i}", file=sys.stderr)

GRADER_SYSTEM = ("You are a strict, literal grader. For each rubric item decide whether the STATEMENT "
                 "is true of the RESPONSE, judging only the response text. Do not infer unstated intent. "
                 "Return ONLY a JSON list like [{\"id\":\"r1\",\"met\":true}].")

def grader_prompt(task, response):
    items = "\n".join(f"- {r['id']}: {r['check']}" for r in task["rubric"])
    return (f"TASK GIVEN TO THE ASSISTANT:\n{task['prompt']}\n\nRESPONSE:\n{response}\n\n"
            f"RUBRIC STATEMENTS (answer met=true if the statement is true of the response):\n{items}\n")

def parse_json_list(text):
    m = re.search(r"\[.*\]", text, re.S)
    return json.loads(m.group(0)) if m else []

def cmd_grade(a):
    tasks = {t["id"]: t for t in load_tasks(a.skills_dir, a.skill)}
    for tid, t in tasks.items():
        for cond in CONDS:
            for f in sorted((runs_dir(a) / tid / cond).glob("*.txt")):
                g = f.with_suffix(".grade.json")
                if g.exists() and not a.force: continue
                raw = call_model(a.model_cmd, GRADER_SYSTEM, grader_prompt(t, f.read_text()))
                g.write_text(json.dumps(parse_json_list(raw)))
                print(f"graded {tid} {cond} {f.name}", file=sys.stderr)

def score(task, grades):
    met = {x["id"]: bool(x.get("met")) for x in grades}
    total = sum(r["weight"] for r in task["rubric"]); got = 0
    for r in task["rubric"]:
        m = met.get(r["id"], False)
        ok = m if r["kind"] == "must" else (not m if r["id"] in met else False)
        got += r["weight"] if ok else 0
    return got / total

def bootstrap_ci(diffs, n=10000, seed=7):
    rnd = random.Random(seed); m = len(diffs)
    means = sorted(st.mean(rnd.choice(diffs) for _ in range(m)) for _ in range(n))
    return means[int(0.025 * n)], means[int(0.975 * n)]

def cmd_report(a):
    tasks = {t["id"]: t for t in load_tasks(a.skills_dir, a.skill)}
    table, diffs = [], []
    for tid, t in tasks.items():
        per = {}
        for cond in CONDS:
            sc = [score(t, json.loads(g.read_text())) for g in sorted((runs_dir(a) / tid / cond).glob("*.grade.json"))]
            per[cond] = sc
        if not per["baseline"] or not per["skill"]: continue
        b, s = st.mean(per["baseline"]), st.mean(per["skill"])
        allk = lambda v: all(x >= a.pass_threshold for x in v)
        table.append((tid, b, s, allk(per["baseline"]), allk(per["skill"])))
        diffs.append(s - b)
    if not diffs: print("no graded runs found"); return
    print(f"{'task':28s} {'baseline':>9s} {'skill':>7s}  pass^k base/skill")
    for tid, b, s, pb, ps in table: print(f"{tid:28s} {b:9.2f} {s:7.2f}  {pb!s:>5}/{ps!s:<5}")
    mean = st.mean(diffs); lo, hi = bootstrap_ci(diffs)
    print(f"\nmean rubric score  baseline {st.mean(x[1] for x in table):.2f}  skill {st.mean(x[2] for x in table):.2f}")
    print(f"paired difference  {mean:+.2f}  95% bootstrap CI [{lo:+.2f}, {hi:+.2f}]  over {len(diffs)} tasks")
    print(f"pass^k = all k runs scored >= {a.pass_threshold}")
    print("note: few tasks => wide interval. Read transcripts where the skill did not help.")

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["run", "grade", "report"])
    p.add_argument("--skill", required=True)
    p.add_argument("--skills-dir", default=".")
    p.add_argument("--runs", default="runs")
    p.add_argument("--model-cmd", help="shell command: JSON on stdin, text on stdout")
    p.add_argument("--k", type=int, default=3, help="runs per task per condition")
    p.add_argument("--no-refs", action="store_true", help="load SKILL.md only, not references")
    p.add_argument("--force", action="store_true")
    p.add_argument("--pass-threshold", type=float, default=0.8)
    a = p.parse_args()
    if a.command in ("run", "grade") and not a.model_cmd: p.error("--model-cmd is required")
    {"run": cmd_run, "grade": cmd_grade, "report": cmd_report}[a.command](a)

if __name__ == "__main__":
    main()
