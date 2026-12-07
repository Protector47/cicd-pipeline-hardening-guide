#!/usr/bin/env bash
# Workload Identity Federation for GitHub Actions, scoped to one repo (SEC-02, SEC-03).
# Run as a project owner on your own GCP project.
set -euo pipefail
PROJECT_ID="your-project"
POOL="github-pool"
PROVIDER="github-provider"
REPO="your-org/your-repo"
SA="deployer@${PROJECT_ID}.iam.gserviceaccount.com"

gcloud iam workload-identity-pools create "$POOL" \
  --project="$PROJECT_ID" --location=global --display-name="GitHub Actions"

gcloud iam workload-identity-pools providers create-oidc "$PROVIDER" \
  --project="$PROJECT_ID" --location=global --workload-identity-pool="$POOL" \
  --issuer-uri="https://token.actions.githubusercontent.com" \
  --attribute-mapping="google.subject=assertion.sub,attribute.repository=assertion.repository,attribute.ref=assertion.ref,attribute.environment=assertion.environment" \
  --attribute-condition="assertion.repository=='${REPO}' && assertion.environment=='production'"

POOL_ID=$(gcloud iam workload-identity-pools describe "$POOL" \
  --project="$PROJECT_ID" --location=global --format='value(name)')

gcloud iam service-accounts add-iam-policy-binding "$SA" \
  --project="$PROJECT_ID" --role=roles/iam.workloadIdentityUser \
  --member="principalSet://iam.googleapis.com/${POOL_ID}/attribute.repository/${REPO}"
