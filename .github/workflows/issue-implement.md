---
description: |
  Implements an issue when it gets the "agent" label. The agent makes the
  change on the feature branch, adds tests and opens a pull request with
  auto-merge on. Copilot code review then reviews the PR; its approval is the
  one required approval, so GitHub merges it into the feature branch.

on:
  issues:
    types: [labeled]
  reaction: eyes

if: github.event.label.name == 'agent'

permissions:
  contents: read
  issues: read
  copilot-requests: write

engine: copilot
model: claude-sonnet-5

checkout:
  ref: feature/pricing-v2

steps:
  - uses: actions/setup-python@v7
    with:
      python-version: "3.12"
  - run: pip install pytest==8.3.3

tools:
  edit:
  bash: ["python -m pytest -q", "python -m pytest*", "python3 -m pytest*", "pytest*", "cd*", "tail*", "ls*", "cat*", "which*", "git status", "git diff*"]
  github:
    toolsets: [repos, issues]

safe-outputs:
  # PAT: the bot can't request a Copilot review, and its PRs don't trigger CI or ruleset auto-review
  github-token: ${{ secrets.GH_AW_PR_TOKEN }}
  create-pull-request:
    base-branch: feature/pricing-v2
    allowed-branches: ["agent/*"]  # the feature/** ruleset blocks direct pushes, so work branches use agent/*
    allow-full-history-fetch: true  # the feature branch can move while the agent works (parallel PRs)
    draft: false          # Copilot review and auto-merge skip drafts
    auto-merge: true      # GitHub merges once the required approval is in
    title-prefix: "[agent] "
    labels: [agent]
    reviewers: [copilot]  # rulesets don't auto-request Copilot on bot-created PRs
  add-comment:
    max: 1

timeout-minutes: 15
---

# Implement the issue

Implement issue #${{ github.event.issue.number }} in ${{ github.repository }}.

## 1. Understand
- Read the issue title, body and comments with the GitHub tools.
- Read the code in `src/` and the tests in `tests/`.
- If the issue is unclear or too big for one small PR, do not change code.
  Post one comment with `add_comment` that says what is missing, and stop.

## 2. Change
- Make the smallest change that fully solves the issue. Follow the existing style.
- Add or update tests in `tests/` for the new behaviour, including edge cases.
- Validate inputs the same way the existing functions do.
- Run exactly `python -m pytest -q` (you are already in the repo root; no `cd`, pipes or `tail`) and fix failures until all tests pass.

## 3. Open the pull request
Call `create_pull_request` with:
- branch `agent/<short-kebab-topic>` (for example `agent/add-vat-helper`). Never use `feature/...`: that prefix is protected.
- a short title that says what changed,
- a body with: what changed, how it was tested (the pytest result), and `Closes #${{ github.event.issue.number }}`.
