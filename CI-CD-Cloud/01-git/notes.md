---
title: Git
priority: 1
jd: Git, CI/CD
---
## Keywords to say
commit, branch, HEAD · working tree, index, repository · merge and rebase · fast-forward · cherry-pick · revert and reset · stash · bisect · reflog · pull request · trunk-based development

## 30-second answer
Git stores **snapshots** in a graph, and a branch is only a movable name for one commit. **Merge** keeps history as it happened, **rebase** rewrites my commits on top of another branch for a straight line. My rule: rebase my own unshared work, never shared history. To undo something that is already shared I use **revert**, which adds a commit. For testers the best command is **bisect**: it finds the commit that broke a test by binary search.

## Learn
### Three places
Working tree → `git add` → index (staging) → `git commit` → repository → `git push` → remote.

### Undo, the right way
| Situation | Command |
|---|---|
| Change not staged, throw away | `git restore file` |
| Staged by mistake | `git restore --staged file` |
| Last commit message is wrong, not pushed | `git commit --amend` |
| Last commit not pushed, keep the changes | `git reset --soft HEAD~1` |
| Commit already **pushed** | `git revert <commit>` |
| "I lost my commit" | `git reflog`, then `git switch -c rescue <commit>` |
| Secret was pushed | **Revoke the secret first**, then clean the history |

### Reset has three strengths
| Option | Commit pointer | Index | Files |
|---|---|---|---|
| `--soft` | Moves | Kept | Kept |
| `--mixed` (default) | Moves | Reset | Kept |
| `--hard` | Moves | Reset | **Reset, changes are lost** |

### Find the guilty commit
{{code: bisect_demo.py#bisect}}

For 1,000 commits, bisect needs about 10 runs.

### Daily commands
```bash
git switch -c feature/login           # new branch
git fetch && git rebase origin/main   # bring my work up to date
git log --oneline --graph --all       # see the graph
git blame -L 40,60 file.py            # who changed these lines, and in which commit
git stash push -m "half done"         # put work aside; git stash pop brings it back
git cherry-pick <commit>              # copy one fix to a release branch
```

## Interview questions
### Merge or rebase?
Merge creates a commit with two parents: true history, but more lines. Rebase copies my commits onto the new base: straight history, new commit IDs. So never rebase commits that others already have. Many teams rebase locally and squash-merge the pull request.

### Reset or revert?
Reset moves the branch back, for local work. Revert adds a new commit that undoes an old one, for shared branches. On `main`, always revert.

### What is the difference between fetch and pull?
`fetch` only downloads. `pull` is fetch plus merge or rebase. I prefer fetch first, look, then integrate.

### How do you resolve a merge conflict?
Understand both sides first: `git log --merge` and talk to the author if needed. Edit the marked places, run the tests, `git add`, continue. `--abort` returns to the start. Conflicts get smaller with short-lived branches.

### What is cherry-pick, and when do you use it?
It copies one commit as a new commit to another branch. Typical: a fix made on `main` is needed in the release branch. Too much of it means that the branch model is wrong.

### A test that passed last week now fails. How do you find the commit?
`git bisect start`, mark a bad and a good commit, then `git bisect run pytest path::test`. Git does a binary search by itself. The test must be stable and must run for old commits too. Exit code 125 means "skip this one".

### What is a detached HEAD?
HEAD points directly to a commit and not to a branch, for example after checking out a tag. Commits made there belong to no branch. `git switch -c name` saves them.

### What is `git stash`?
It puts uncommitted changes aside. `-u` includes new files. Use it for minutes, not weeks: a temporary commit on a branch is safer.

### Which branching strategy do you prefer?
**Trunk-based**: branches live one or two days, `main` is always releasable, unfinished work is behind flags. It fits continuous delivery and needs a quick, reliable test suite. **Git Flow** with develop and release branches fits products with several supported versions.

### How do you use Git as a test lead?
Tests live beside the product code and change in the same pull request. Protected `main` with required checks and review. Code owners for the framework. Commit messages with the ticket number, so that the release scope can be read from the log.

### Somebody committed a password. What do you do?
Treat it as leaked: revoke and replace at once. Then remove it from history with `git filter-repo`, inform everyone who has a copy, and check access logs. Prevention: secret scanning before the commit and on the server.

### What does `.gitignore` do for files that are already tracked?
Nothing. First `git rm --cached file`, then the rule applies.

### What is a good pull request?
One purpose, under about 400 changed lines, a description of why, tests included, evidence such as a report link, and green checks before asking for a review.

### How do you handle large test files?
Not in Git, because every version stays in the history forever. Generate them, or keep them in object storage with a version number, or use Git LFS.

### `HEAD~2` and `HEAD^2`: what is the difference?
`HEAD~2` is two steps back along the first parents. `HEAD^2` is the **second parent** of a merge commit.

## Traps
- `git push --force` on a shared branch. If needed on your own, use `--force-with-lease`.
- `reset --hard` with uncommitted work.
- "Deleted from the repository, so the secret is safe."
- Long-lived branches with a painful merge at the end.

## Lead angle
Look at the age of open branches and the time a pull request waits for review. Both predict merge problems and late defects better than any test metric.
