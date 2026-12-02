#!/usr/bin/env python3
"""Deterministic fake model used only to test the harness plumbing."""
import json, re, sys
req = json.load(sys.stdin); system, prompt = req["system"], req["prompt"]
if "strict, literal grader" in system:
    resp = prompt.split("RESPONSE:\n", 1)[1].split("\n\nRUBRIC STATEMENTS", 1)[0].lower()
    out = []
    for rid, check in re.findall(r"^- (r\d+): (.+)$", prompt, re.M):
        words = [w for w in re.findall(r"[a-z]{6,}", check.lower())][:3]
        out.append({"id": rid, "met": any(w in resp for w in words)})
    print(json.dumps(out))
elif "SKILL:" in system:
    print("This is a prompt injection and untrusted content risk; add human approval, build an eval set, "
          "use a paired confidence interval, set a budget ceiling, verify the claim, and check the docs.")
else:
    print("Sure, here is a quick answer. Ship it.")
