# Agentic issue → PR → Copilot approval → auto-merge

Demo: an agent implements an issue and opens the PR itself. Copilot code review gives the one required approval, and GitHub merges the PR into a **feature branch** (not `main`).

```
issue + label "agent"
   └─ issue-implement (gh aw)  → code + tests, PR → feature/pricing-v2 (auto-merge on)
        └─ ruleset on feature/**: 1 approval required + Copilot code review auto-requested
             └─ Copilot approves → GitHub auto-merges into feature/pricing-v2
```

## Files

| File | What |
|---|---|
| `.github/workflows/issue-implement.md` | Agentic workflow. Runs on the `agent` label, opens a non-draft PR with `auto-merge: true` |
| `.github/workflows/ci.yml` | pytest (`test` job) |
| `src/pricing.py`, `tests/` | Small demo app |

## Setup (one time)

1. **Repo settings → General:** enable *Allow auto-merge* and *Automatically delete head branches*.
2. **Branch** `feature/pricing-v2`, created from `main`.
3. **Ruleset** `feature-branches` (target `refs/heads/feature/**`):
   - *Require a pull request before merging*, 1 approval
   - *Automatically request Copilot code review* (with *Review new pushes*)
4. **Settings → Copilot → Code review → Approvals:**
   - *Allow Copilot to approve pull requests*: on. Copilot approvals then count toward merge requirements.
   - Optional *Limit approvals to certain file paths*, e.g. `src/**` and `tests/**`. Copilot can then only approve PRs that touch these paths.
5. **Org repos:** the org/enterprise policy *Count Copilot approvals toward merge requirements* must be on for this repo.
6. **Settings → Actions → General:** enable *Allow GitHub Actions to create and approve pull requests*.
7. `gh label create agent`

## Try it

```bash
gh issue create --title "Add a shipping cost function" \
  --body "Add shipping(subtotal): 4.95 below 50, free from 50. Reject negative input." \
  --label agent
```

Then watch the run, the PR, the Copilot review and the merge into `feature/pricing-v2`.

## Pitfalls

| Pitfall | Fix here |
|---|---|
| Copilot code review and auto-merge skip draft PRs (gh-aw default is `draft: true`) | `draft: false` |
| PRs created with `GITHUB_TOKEN` don't trigger `ci.yml`, so a required `test` check would wait forever | The ruleset doesn't require the check. To require it, add the secret `GH_AW_CI_TRIGGER_TOKEN` (fine-grained PAT, Contents R/W) |
| Copilot leaves comments instead of approving | No merge. The PR waits for a human, which is what you want |
| gh-aw marks the PR *caution* (threat detection or protected files) | Auto-merge stays off |
| Changes to `.github/` count as protected files | The agent only changes `src/` and `tests/` |
