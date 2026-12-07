# 3. GitLab CI

## Variables

- Every credential is **Protected** and **Masked and hidden**. Protected variables reach only protected branches and tags (GL-01).
- Prefer group level variables for shared credentials only when every project in the group needs them. Otherwise keep them per project.
- Use `id_tokens` with cloud OIDC instead of storing keys (SEC-02).

Check with the API:

```bash
curl -s --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "https://gitlab.example.com/api/v4/projects/PROJECT_ID/variables" \
  | jq '.[] | {key, protected, masked}'
```

Any secret with `protected: false` is a finding.

## Job token scope

Turn on "Limit access to this project" and list the projects that may use a job token against this one (GL-02). Review the list when projects are archived.

## Protected branches, tags and environments

- Protect `main` and release tag patterns such as `v*`. Only Maintainers may push or create tags.
- Protect the `production` environment. Allow deploy only to a named group. Require approvals (GL-03).
- Gate deploy jobs with `rules: - if: $CI_COMMIT_REF_PROTECTED == "true"` so a feature branch never schedules them.

## Includes and components

`include: project` with no `ref`, or with a branch, pulls the current tip every run. Pin to a commit SHA or a protected tag (GL-04). For CI/CD catalog components, pin an exact version.

## Fork merge requests

Fork MR pipelines run in the fork by default, which is what you want. Running them in the parent project should be a maintainer action after reading the diff (GL-05).

## Runners

See `examples/gitlab/runner-config.toml`. Keep `privileged = false`, never mount the Docker socket, and use the docker-autoscaler or Kubernetes executor so each job gets a fresh environment (RUN-02, RUN-04).

Example layout: `examples/gitlab/.gitlab-ci.yml`.
