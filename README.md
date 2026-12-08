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
7. **Secret `GH_AW_PR_TOKEN`:** a fine-grained PAT for this repo, with *Contents* R/W, *Pull requests* R/W and *Issues* R/W. The `github-actions` bot can't request a Copilot review (no Copilot license, and GitHub drops the request without an error), and its PRs don't trigger CI or ruleset auto-review. With the PAT, the PR comes from you and Copilot approves it.
8. `gh label create agent`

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
| PR created by `github-actions[bot]` gets no Copilot review: the review request is dropped without an error and ruleset auto-review doesn't fire | `safe-outputs.github-token: ${{ secrets.GH_AW_PR_TOKEN }}` plus `reviewers: [copilot]` |
| PRs created with `GITHUB_TOKEN` don't trigger `ci.yml` | Solved by the same PAT. You could now also make `test` a required check |
| Copilot leaves comments instead of approving | No merge. The PR waits for a human, which is what you want |
| gh-aw marks the PR *caution* (threat detection or protected files) | Auto-merge stays off |
| The agent names its work branch `feature/...` and the `feature/**` ruleset blocks the push. gh-aw then falls back to an issue | `allowed-branches: ["agent/*"]` plus a prompt rule: work branches are `agent/<topic>` |
| `Closes #N` doesn't close the issue, because GitHub only closes issues on merges into the default branch | The issue closes when `feature/pricing-v2` merges into `main` |
| The agent can't run the tests: Copilot CLI matches shell permissions on the first word, so `python -m pytest` never matches | Allow `pytest*` (becomes `shell(pytest:*)`) plus `cd`/`tail`, add `pythonpath` in `pyproject.toml`, and have the agent run `pytest -q` |
| Another agent PR merges while this agent works: "Bundle prerequisites are unavailable" | `allow-full-history-fetch: true` |
| Changes to `.github/` count as protected files | The agent only changes `src/` and `tests/` |
