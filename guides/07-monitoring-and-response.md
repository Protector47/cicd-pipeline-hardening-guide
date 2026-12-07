# 7. Monitoring and response

## What to collect (MON-01)

- GitHub: enterprise or org audit log streaming to your SIEM. Include Git events if your plan supports it.
- GitLab: audit event streaming at the group or instance level.
- Cloud: CloudTrail, Azure sign-in and activity logs, GCP audit logs for the federated roles.

## Alerts (MON-02)

GitHub audit log actions worth alerting on:

| Action | Why |
|---|---|
| `repository_ruleset.destroy`, `repository_ruleset.update`, `protected_branch.destroy`, `protected_branch.policy_override` | Branch protection weakened or bypassed |
| `org.update_actions_settings`, `repo.update_actions_settings` | Actions policy or token defaults changed |
| `org.register_self_hosted_runner`, `repo.register_self_hosted_runner` | New runner, possibly attacker controlled |
| `org.update_actions_secret`, `org.create_actions_secret` | New or changed org secret |
| `public_key.create`, `repo.add_deploy_key` style events | New persistent write credential |
| `environment.update_protection_rule`, `environment.remove_protection_rule` | Production gate changed |
| `repo.access` (to public) | Private repo made public |

Event names change over time. Confirm them against the current GitHub audit log docs for your plan before you build the rule.

Content based alert: a push to the default branch that adds `pull_request_target` or `workflow_run` to any workflow file. Run `scripts/check_workflows.py` in a scheduled job across your repos and alert on new GHA-05 or GHA-06 findings.

## OIDC usage review (MON-03)

AWS Athena over CloudTrail, grouped by subject:

```sql
SELECT
  json_extract_scalar(requestparameters, '$.roleArn') AS role,
  useridentity.username AS subject,
  count(*) AS calls
FROM cloudtrail_logs
WHERE eventname = 'AssumeRoleWithWebIdentity'
  AND eventtime > date_format(current_timestamp - interval '7' day, '%Y-%m-%dT%H:%i:%sZ')
GROUP BY 1, 2
ORDER BY calls DESC;
```

Any subject not on your expected list is a trust policy to tighten or an incident.

## When a pipeline is compromised

1. **Contain.** Disable the affected workflow (`gh workflow disable`) or pause the GitLab project's pipelines. Take self hosted runners in the affected pool offline.
2. **Scope.** List every secret, token scope, and OIDC role the affected jobs could reach. Use the inventory from SEC-01.
3. **Rotate** (SEC-06). Rotate in order of blast radius: cloud roles and registry tokens first, then package publish tokens, then the rest. Revoke active cloud sessions for federated roles.
4. **Check outputs.** Compare published artifacts and images against provenance. Anything without a valid attestation from the expected workflow is suspect. Pull it.
5. **Review history.** Audit log for settings changes, new runners, new deploy keys. Git history for workflow changes. Logs and artifacts for leaked secrets.
6. **Fix the root cause** and add a check so it cannot come back quietly.
