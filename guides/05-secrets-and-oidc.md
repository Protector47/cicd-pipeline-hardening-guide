# 5. Secrets and OIDC

## Get rid of static cloud keys

Every major cloud accepts the CI platform's OIDC token. The job asks for a short lived credential scoped to one role. Nothing long lived is stored in CI (SEC-02).

| Cloud | Mechanism | Example |
|---|---|---|
| AWS | IAM OIDC provider plus role trust policy | `examples/cloud-oidc/aws-trust-policy.json` |
| GCP | Workload Identity Federation | `examples/cloud-oidc/gcp-wif-provider.sh` |
| Azure | Federated credential on an app registration or managed identity | `examples/cloud-oidc/azure-federated-credential.json` |

## Scope the trust (SEC-03)

The trust policy is the access control. Common mistakes:

- `repo:your-org/*`: any repo in the org can assume the role, including a new one someone creates tomorrow.
- `repo:your-org/app:*`: any branch, including feature branches a developer pushes without review.
- Missing `aud` check.

Use the narrowest subject that works:

| Need | GitHub sub claim |
|---|---|
| Production deploy | `repo:ORG/REPO:environment:production` |
| Publish on tag | `repo:ORG/REPO:ref:refs/tags/v*` (StringLike) |
| Read only from main | `repo:ORG/REPO:ref:refs/heads/main` |

GitLab tokens carry `project_path`, `ref`, `ref_protected` and `environment`. Require `ref_protected` to be `true` for anything that writes.

## Keep secrets out of logs (SEC-04)

- Masking matches the exact string. Encoded forms leak.
- Do not run `env`, `printenv`, `set -x`, or verbose HTTP clients in steps with secrets.
- If a step derives a token (for example, exchanges a secret for a session token), mask it: `echo "::add-mask::$TOKEN"`.
- Keep secrets out of any path you upload as an artifact.

## Inventory and rotation (SEC-01, SEC-06)

```bash
gh secret list --org YOUR_ORG
gh secret list --repo YOUR_ORG/REPO
gh secret list --repo YOUR_ORG/REPO --env production
```

For each secret record the owner, what it unlocks, and how to rotate it. During an incident this table tells you what to rotate in what order.
