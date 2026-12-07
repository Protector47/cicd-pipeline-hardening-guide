# 6. Supply chain and provenance

## Inputs

- **Lockfiles and frozen installs** (DEP-01). `npm ci`, `pip install --require-hashes`, `go mod verify`. Fail the build if the lockfile is out of date.
- **Internal proxy** (DEP-02). One place to block a bad version and see who pulled it.
- **Automated updates with review** (DEP-03). Dependabot or Renovate for packages, actions and image digests.
- **Digest pinned images** (DEP-04). `FROM python:3.12-slim@sha256:...`.
- **Disable install scripts where you can.** `npm ci --ignore-scripts` for builds that do not need them.

## Outputs

**Provenance** (ART-01). On GitHub:

```yaml
permissions:
  id-token: write
  attestations: write
steps:
  - uses: actions/attest-build-provenance@7668571508540a607bdfd90a87a560489fe372eb # v2.1.0
    with:
      subject-path: dist/*
```

Verify before you deploy or when a customer asks:

```bash
gh attestation verify dist/app.tar.gz --owner YOUR_ORG
```

**Signing** (ART-02). Keyless cosign in CI:

```bash
cosign sign --yes registry.example.com/app@sha256:DIGEST
cosign verify registry.example.com/app@sha256:DIGEST \
  --certificate-identity-regexp '^https://github.com/YOUR_ORG/REPO/.github/workflows/release.yml@refs/tags/v' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com
```

Enforce verification at admission (Kyverno verifyImages or Sigstore policy-controller). Signing that nobody checks adds nothing.

**SBOM** (ART-03). `syft dir:. -o cyclonedx-json > sbom.json`, attach to the release, attest it.

**Split build and publish** (ART-04). See `examples/github-actions/hardened-release.yml`. The build job has `contents: read` only. The publish job verifies the artifact digest before it signs and releases.

## SLSA

The controls above get you most of SLSA Build L2 on hosted runners, and close to L3 when you use isolated reusable workflows for the build. Do not chase a level for its own sake. Use it as a checklist for where your build can still be tampered with.
