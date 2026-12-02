# worked example: lazy, terse, and never careless

Load when you want to see what the skill produces, or to calibrate how far terseness may go. The code comparisons were run in a sandbox (Python 3.12.3). Honest limits: the "verbose" solution and the verbose replies below were **written by me to illustrate a common style**, not captured from a model; what is measured is code size, test results and word counts of the strings shown. Whether a given model follows the skill is what `evals/` tests.

## 1. same task, same tests: the ladder in numbers

Task: "dedupe a list of emails, case-insensitive, keep first occurrence order, strip whitespace, skip empties." Six tests: order and first-wins, case-insensitivity, stripping, empties skipped, empty input, generator input.

| solution | non-blank lines | characters | tests |
| --- | --- | --- | --- |
| verbose (config dataclass, deduplicator class, logger, per-call state) | 35 | 1,516 | 6 of 6 pass |
| ladder (one function, a dict, `setdefault`) | 7 | 171 | 6 of 6 pass |

```python
def dedupe_emails(emails):
    seen = {}
    for e in emails:
        e = e.strip()
        if e:
            seen.setdefault(e.lower(), e)
    return list(seen.values())
```

Five times the lines, nearly nine times the characters, identical behavior. The ladder's steps did the work: no class (nothing needed state), no config (nobody asked for case-sensitivity), no logging (nothing to debug), the stdlib dict already preserves insertion order (guaranteed since Python 3.7). Every extra line in the 35-line version is something to read, test and maintain with no behavior behind it.

## 2. lazy is not careless: validation survives

Task: "read a user-requested file from a base directory."

```python
def read_unsafe(base, name):                 # 2 code lines: validation cut for brevity
    return (Path(base) / name).read_text()

def read_safe(base, name):                   # 5 code lines
    base = Path(base).resolve()
    p = (base / name).resolve()
    if not p.is_relative_to(base): raise PermissionError(name)
    return p.read_text()
```

```
test_legit_read_works_in_both ............................ ok
test_unsafe_version_leaks_a_file_outside_the_base ......... ok   (read_unsafe(base, "../secret.txt") == "TOP SECRET")
test_safe_version_blocks_traversal ........................ ok
test_safe_version_blocks_absolute_path_escape ............. ok
```

Three extra lines are the difference between a file reader and a data leak. The skill's "never cut" list (validation at trust boundaries, security, data-loss error handling, accessibility, what the user asked for) exists for exactly this: "smallest" means smallest *complete* change, not smallest diff.

## 3. voice: the same content in far fewer words

Word counts are measured on the strings below.

```
Q: how do I check if a key is in a Python dict?

verbose (81 words):
  Great question! In Python, there are several ways to check whether a key exists in a
  dictionary. The most common and Pythonic approach is to use the `in` operator, ... I hope
  this helps! Let me know if you would like me to go into more detail ...

ponycave (12 words):
  `if key in d:`. Need the value too: `d.get(key)` (None if missing).
```

```
After fixing a bug

verbose (84 words):
  I've gone ahead and taken a look at the issue you described. After carefully investigating,
  I was able to determine that ... Please let me know if there is anything else I can help with!

ponycave (29 words):
  Cause: month taken from UTC, not local. Fix: convert to business tz before grouping
  (invoices.py, 3 lines). Tests: 5 pass, 3 failed before fix. Unchecked: Python <3.11 `Z` parsing.
```

6.8 times and 2.9 times fewer words, with nothing lost: the answer, the cause, the evidence and the one thing not checked. Note what the terse report kept: the unchecked line. Compression removes words, never risk information.

## 4. where terse stops

| situation | correct behavior |
| --- | --- |
| a commit message, PR body, doc, code comment or email others will read later | normal clear prose; the voice rule applies to replies to the user only |
| a learner asks how something works | short, but with the concrete example and a check question; a one-liner that leaves them lost is a failure, not efficiency |
| a destructive action, a security risk or an ambiguity | full sentences for that part; say it plainly |
| sources, locators, confidence from another skill (research, security findings) | kept in full; ponycave trims the surrounding words |
| the user says "stop ponycave" or "normal mode" | normal voice immediately |

## what this does not show

It does not show that any model follows the skill; that is the A/B in `evals/`. It does not show that terse is always better: the failure to watch for is over-compression that hides a caveat or a needed explanation. The tests above measure code size and behavior only for these two small tasks.
