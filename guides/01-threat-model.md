# 1. Pipeline threat model

Treat the pipeline as a production system. It holds deploy credentials, signs artifacts, and pushes to registries. Whoever controls a job controls whatever that job can reach.

## Assets

| Asset | Where it lives | Why it matters |
|---|---|---|
| Cloud deploy roles | OIDC trust or CI secrets | Direct path to production |
| Registry and package publish tokens | CI secrets, environment secrets | Lets someone ship code under your name |
| Signing identity | Keyless OIDC or a KMS key | Makes a malicious artifact look trusted |
| GITHUB_TOKEN / CI_JOB_TOKEN | Injected per job | Push code, approve PRs, read other projects |
| Runner hosts | Self hosted VMs or pods | Persistence and lateral movement |
| Build cache | Platform cache, shared volumes | Poisoning carries into later builds |

## Entry points to review

1. **Contributor code.** Fork PRs, dependency updates, and any branch a developer can push. This code runs in your jobs.
2. **Pipeline definitions.** Workflow files, included templates, reusable workflows, composite actions.
3. **Third party actions and images.** Code you did not write that runs with your token.
4. **Event data.** Issue titles, PR bodies, branch names, commit messages. Attacker controlled strings.
5. **Platform settings.** Branch rules, runner groups, secrets, Actions policy. Usually changed by admins with no review.
6. **Dependencies.** Packages pulled at build time, including install scripts.

## Questions for each pipeline

- Which jobs run on code that has not been reviewed?
- Which secrets and token scopes are available to those jobs?
- Can a feature branch reach production credentials?
- What runs between checkout and publish that we did not write?
- If this job is compromised, what do we rotate and how long does it take?

Record the answers in `templates/pipeline-security-review.md`. Map each gap to a control ID.

## Incidents worth reading as a team

These are public and well documented. Read them for the root cause, not the technique.

| Incident | Root cause | Controls that would have helped |
|---|---|---|
| Codecov Bash Uploader (2021) | Modified script pulled at build time with no integrity check | DEP-01, RUN-05, SEC-06 |
| SolarWinds Orion (2020) | Build system compromise inserted code after source review | RUN-02, ART-01, MON-01 |
| tj-actions/changed-files (2025) | Mutable tags repointed to code that dumped secrets to logs | GHA-03, GHA-04, SEC-04 |
| PyTorch self hosted runner research (2024) | Persistent runners reachable from fork PRs | RUN-01, RUN-02, GHA-07 |
| Ultralytics (2024) | pull_request_target plus branch name injection and cache poisoning | GHA-05, GHA-06, GHA-10 |
