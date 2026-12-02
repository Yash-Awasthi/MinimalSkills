#!/usr/bin/env python3
"""TEMPLATE (untested here): adapter for the Anthropic Python SDK. Set ANTHROPIC_API_KEY and MODEL.
Read the current API docs for your model: sampling and thinking parameters differ by generation,
so this sends none."""
import json, os, sys
import anthropic
req = json.load(sys.stdin)
client = anthropic.Anthropic()
msg = client.messages.create(
    model=os.environ["MODEL"], max_tokens=4000,
    system=req["system"], messages=[{"role": "user", "content": req["prompt"]}],
)
print("".join(b.text for b in msg.content if b.type == "text"))
