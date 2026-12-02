# ship

Load when branching, committing, opening a PR, merging, reverting or releasing.

## ground rules

Commit, push, open PRs and tag only when the user asks. Never force-push a shared branch, rewrite published history, or skip hooks (`--no-verify`) unless explicitly told to. Check `git status` and `git diff --cached` before every commit.

## branch

```bash
git switch -c fix/parser-trailing-comma
git fetch origin && git rebase origin/main     # own branch only
```

One concern per branch: a fix plus a module rename cannot be reverted cleanly.

## commit

Subject: imperative, about 50 characters as a target and 72 as a hard limit, says why (`reject trailing comma in invoice parser`). Body wraps near 72 and explains the cause and the approach, not the diff. Follow the repo's own convention if it has one.

- one logical change per commit
- never commit secrets, build artifacts, or lockfile churn from a different tool
- follow the repo's commit convention if it has one (Conventional Commits, ticket prefixes)

## pull request

Sections: what changed, why, how it was verified (command and exit status), risk, rollback path (mandatory for migrations), what was not tested. Link the issue. Before and after screenshots for UI. Keep it reviewable; split a diff over a few hundred lines unless it is mechanical.

## review loop

1. Push and read the failing CI job's log, not just the summary.
2. Address each finding with a commit or a written reason to decline.
3. Re-request review after the last change. Do not merge past an open Required finding.
4. Resolve a thread only when the code changed or the reasoning is written down.

## merge

| strategy | use when |
| --- | --- |
| squash | feature branch with noisy history |
| rebase | the project requires linear history |
| merge commit | the branch history is itself the record |

Follow the repository's setting. Delete the branch after merging.

## revert

When main is broken: revert first, diagnose second. A forward fix under pressure often adds a second defect.

```bash
git revert --no-edit <sha>          # a normal commit
git revert -m 1 <merge-sha>         # a merge commit: choose the mainline parent
```

Reverting a merge leaves its history in place, so re-merging the branch later needs the revert reverted first.

## release

Tag after CI is green on the merge commit. Generate the changelog from merged PR titles grouped by type. Publish from the tag in CI, never from a laptop working tree. Record the commit, artifact digest and who released.

## pre-push check

`git diff --check`, tests, linters, a secret scan, and a look at the file list for anything you did not mean to include.
