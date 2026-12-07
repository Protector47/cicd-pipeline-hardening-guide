<p align="center">
  <img src="assets/banner.svg" alt="CI/CD Pipeline Hardening" width="100%">
</p>

<p align="center">
  <a href="https://github.com/Protector47/cicd-pipeline-hardening-guide/actions/workflows/ci.yml"><img src="https://github.com/Protector47/cicd-pipeline-hardening-guide/actions/workflows/ci.yml/badge.svg" alt="ci"></a>
  <img src="https://img.shields.io/badge/controls-47-1f8a5b" alt="47 controls">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT">
</p>

# CI/CD Pipeline Hardening Guide

Hardening notes for teams that own GitHub Actions or GitLab CI pipelines. Your pipeline holds deploy roles, publish tokens and signing identity. Most real pipeline incidents come down to a short list of mistakes: mutable action tags, `pull_request_target` building fork code, event data pasted into shell, persistent self hosted runners, and cloud trust policies that accept any branch.

This repo gives you:

- **47 controls** in `controls/controls.yaml`, each with rationale, how to implement, and a verify step you can actually run.
- **7 guides** covering the threat model, GitHub Actions, GitLab CI, runners, secrets and OIDC, supply chain and provenance, and monitoring and response.
- **A static workflow checker** (`scripts/check_workflows.py`) for your own `.github/workflows`. It reads files from disk, makes no network calls, and maps every finding to a control ID.
- **Examples** you can copy: a split build and publish release workflow with provenance, Dependabot and CODEOWNERS configs, a GitLab CI layout, a runner config, and scoped OIDC trust for AWS, GCP and Azure.
- **Templates** for a pipeline security review, runner inventory and secret inventory.

## Quick start

```bash
git clone https://github.com/Protector47/cicd-pipeline-hardening-guide.git
cd cicd-pipeline-hardening-guide
pip install -r requirements.txt

# Point the checker at your own repo's workflows.
python scripts/check_workflows.py /path/to/your-repo/.github/workflows
python scripts/check_workflows.py /path/to/your-repo/.github/workflows --json > report.json
```

Sample output:

```
ci.yml: [GHA-03] build: 'actions/checkout@v4' is not pinned to a full commit SHA
ci.yml: [GHA-08] build: actions/checkout@v4: checkout without persist-credentials: false
triage.yml: [GHA-06] triage: Print title: untrusted '${{ github.event.issue.title }}' expanded inside run; pass it via env
3 file(s) checked, 3 finding(s)
```

Exit code is 1 when there are findings, so you can drop it into CI. Use `--no-fail` while you work down the backlog.

## Where to start

If you only have a day, do these. They are the critical controls and most are a settings change.

| ID | Control |
|---|---|
| SRC-01 | Protect the default and release branches |
| GHA-01 | Default GITHUB_TOKEN to read only, org wide |
| GHA-05 | No PR head checkout in `pull_request_target` or `workflow_run` |
| GHA-06 | No untrusted event data inside `run:` |
| GL-01 | GitLab deploy variables protected and masked |
| RUN-01 | No self hosted runners on public repos |
| SEC-02 | OIDC instead of static cloud keys |
| SEC-03 | OIDC trust scoped to repo and environment |

Then work through the high severity controls by family.

## Control families

| Prefix | Area | Count |
|---|---|---|
| SRC | Source control and change approval | 6 |
| GHA | GitHub Actions | 12 |
| GL | GitLab CI | 6 |
| RUN | Runners | 6 |
| SEC | Secrets and credentials | 6 |
| DEP | Dependencies and build integrity | 4 |
| ART | Artifacts and provenance | 4 |
| MON | Monitoring and response | 3 |

## Guides

1. [Pipeline threat model](guides/01-threat-model.md)
2. [GitHub Actions](guides/02-github-actions.md)
3. [GitLab CI](guides/03-gitlab-ci.md)
4. [Runners](guides/04-runners.md)
5. [Secrets and OIDC](guides/05-secrets-and-oidc.md)
6. [Supply chain and provenance](guides/06-supply-chain-and-provenance.md)
7. [Monitoring and response](guides/07-monitoring-and-response.md)

## Workflow checker rules

| Rule | What it flags |
|---|---|
| GHA-02 | Job with no `permissions` at workflow or job level |
| GHA-03 | Action not pinned to a 40 character commit SHA |
| GHA-05 | `pull_request_target` or `workflow_run` job that checks out PR head code |
| GHA-06 | Attacker controlled event fields expanded inside `run:` or `github-script` |
| GHA-08 | `actions/checkout` without `persist-credentials: false` |
| GHA-11 | Job with no `timeout-minutes` |
| GHA-12 | Reusable workflow called by branch or tag instead of SHA |
| DEP-04 | `docker://` step image not pinned by digest |

This is a small, readable checker meant for review and teaching. For wider coverage also run [zizmor](https://github.com/zizmorcore/zizmor) and [actionlint](https://github.com/rhysd/actionlint).

## Layout

```
controls/controls.yaml     control catalog (validated in CI)
guides/                    seven hardening guides
examples/github-actions/   hardened release workflow, dependabot, CODEOWNERS
examples/gitlab/           .gitlab-ci.yml layout, runner config.toml
examples/cloud-oidc/       AWS, GCP and Azure trust scoped to one repo
scripts/                   catalog validator, workflow checker, fixture tests
tests/fixtures/            good and bad workflows with expected findings
templates/                 review template, runner and secret inventories
```

## Scope

Written for people hardening pipelines they own or are responsible for. Nothing here targets third party systems.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under [MIT](LICENSE).

---

Maintained by [Protector47](https://github.com/Protector47) · https://www.protector47.com/
