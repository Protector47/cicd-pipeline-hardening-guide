# 4. Runners

Hosted runners are the safe default. Every job gets a fresh VM that is destroyed afterwards. Move to self hosted only for a reason you can write down (network access, hardware, cost at scale) and then apply the controls below.

## Rules

1. **No self hosted runners on public repos** (RUN-01). Anyone can open a PR.
2. **Ephemeral only** (RUN-02). One job, then destroy. On GitHub use `--ephemeral` or Actions Runner Controller. On GitLab use docker-autoscaler, fleeting, or the Kubernetes executor.
3. **Pools by trust** (RUN-03). At minimum:

   | Pool | Runs | Network | Cloud identity |
   |---|---|---|---|
   | pr | PR and branch builds | Package mirror and SCM only | None |
   | main | Builds from protected branches | Mirror, SCM, artifact registry | Read only artifact access |
   | deploy | Deploy jobs from protected environments | Target environment | Per job OIDC role |

4. **No privileged mode, no Docker socket** (RUN-04). Use rootless BuildKit, kaniko or buildah.
5. **Egress allow list** (RUN-05). Log denied connections. They are high signal.
6. **No standing credentials on the host** (RUN-06). Block or limit the metadata service. On AWS set IMDSv2 required with hop limit 1 so containers cannot reach it.

## Verify

```bash
# GitHub: list runner groups and what they allow.
gh api orgs/YOUR_ORG/actions/runner-groups \
  --jq '.runner_groups[] | [.name, .visibility, .allows_public_repositories] | @tsv'

# GitHub: runners and how long they have been around (persistent runners stand out).
gh api orgs/YOUR_ORG/actions/runners --jq '.runners[] | [.name, .status, .os] | @tsv'
```

From a test job in the pr pool, these should all fail:

```bash
curl -s -m 3 http://169.254.169.254/latest/meta-data/iam/security-credentials/ || echo "metadata blocked"
curl -s -m 3 https://example.com || echo "egress blocked"
ls -l /var/run/docker.sock 2>/dev/null || echo "no docker socket"
```

Keep the inventory in `templates/runner-inventory.csv`.
