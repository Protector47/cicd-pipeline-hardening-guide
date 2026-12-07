# 2. GitHub Actions

Start with org settings, then fix workflows. Org settings cover every repo at once.

## Org settings (do these first)

| Setting | Value | Control |
|---|---|---|
| Workflow permissions | Read repository contents and packages | GHA-01 |
| Allow Actions to create and approve PRs | Off | GHA-01 |
| Actions policy | Selected actions and reusable workflows | GHA-04 |
| Require SHA pinning (where offered) | On | GHA-03 |
| Fork PR approval | Require approval for all outside collaborators | GHA-07 |
| Runner groups | No group allows public repositories | RUN-01 |

Check from the CLI:

```bash
gh api orgs/YOUR_ORG/actions/permissions
gh api orgs/YOUR_ORG/actions/permissions/workflow
gh api orgs/YOUR_ORG/actions/runner-groups --jq '.runner_groups[] | {name, visibility, allows_public_repositories}'
```

## Workflow rules

**Permissions.** Start every workflow with `permissions: {}` or `contents: read`. Grant per job:

```yaml
permissions: {}
jobs:
  publish:
    permissions:
      contents: read
      packages: write
```

**Pinning.** `uses: actions/checkout@v4` trusts whoever controls that tag. Pin:

```yaml
- uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
```

Dependabot with the `github-actions` ecosystem updates the SHA and the comment together.

**Untrusted input.** Never put event fields straight into `run:`.

```yaml
# Wrong: the title is pasted into the script before bash parses it.
- run: echo "${{ github.event.issue.title }}"

# Right: bash receives the title as data.
- env:
    TITLE: ${{ github.event.issue.title }}
  run: printf '%s\n' "$TITLE"
```

The same applies to `actions/github-script`. Read from `context.payload` inside the script instead of templating.

**pull_request_target and workflow_run.** They run in the context of the base repo with secrets. Use them only for jobs that never execute PR code: labeling, posting a comment from a stored artifact, assigning reviewers. If you need to test fork code, use `pull_request`, which runs without secrets and with a read token.

If you must process results from a fork build, split it: `pull_request` builds and uploads an artifact, `workflow_run` downloads it and treats its contents as untrusted data (no execution, validate before use).

**Checkout.** Set `persist-credentials: false` unless the job pushes.

**Environments.** Put production secrets in an environment with required reviewers and a branch policy. Repo level secrets are visible to every workflow on every branch.

**Caches.** Do not restore caches in release jobs. Cache keys are not a trust boundary.

## Check your workflows

```bash
pip install -r requirements.txt
python scripts/check_workflows.py .github/workflows
```

Rules implemented: GHA-02, GHA-03, GHA-05, GHA-06, GHA-08, GHA-11, GHA-12, DEP-04. For deeper analysis, run zizmor or actionlint as well. They cover more cases than this script and are maintained by people who do this full time.
