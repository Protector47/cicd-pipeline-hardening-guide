#!/usr/bin/env python3
"""Static checks for your own GitHub Actions workflow files.

Reads YAML from disk only. No network calls. Each finding maps to a control
ID in controls/controls.yaml.

Usage:
    python scripts/check_workflows.py [PATH ...] [--json] [--no-fail]

PATH can be a workflow file or a directory (default: .github/workflows).
"""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
EXPR_RE = re.compile(r"\$\{\{\s*([^}]+?)\s*\}\}")
# Event fields an outside user can control. Prefix match on the expression.
UNTRUSTED = (
    "github.event.issue.title",
    "github.event.issue.body",
    "github.event.pull_request.title",
    "github.event.pull_request.body",
    "github.event.pull_request.head.ref",
    "github.event.pull_request.head.label",
    "github.event.pull_request.head.repo.default_branch",
    "github.event.comment.body",
    "github.event.review.body",
    "github.event.review_comment.body",
    "github.event.discussion.title",
    "github.event.discussion.body",
    "github.event.head_commit.message",
    "github.event.head_commit.author.",
    "github.event.commits",
    "github.event.pages",
    "github.event.workflow_run.head_branch",
    "github.event.workflow_run.head_commit.",
    "github.head_ref",
)
PRIVILEGED_TRIGGERS = {"pull_request_target", "workflow_run"}
HEAD_REF_HINTS = (
    "github.event.pull_request.head.sha",
    "github.event.pull_request.head.ref",
    "github.head_ref",
    "github.event.workflow_run.head_sha",
    "github.event.workflow_run.head_branch",
    "refs/pull/",
)


class Finding(dict):
    def __str__(self):
        return f"{self['file']}: [{self['control']}] {self['job']}: {self['message']}"


def triggers(doc):
    # PyYAML (YAML 1.1) reads the bare key 'on' as boolean True.
    on = doc.get("on", doc.get(True))
    if isinstance(on, str):
        return {on}
    if isinstance(on, list):
        return set(on)
    if isinstance(on, dict):
        return set(on.keys())
    return set()


def check_file(path: Path):
    findings = []
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        return [Finding(file=str(path), control="PARSE", job="-", message=str(exc).splitlines()[0])]
    if not isinstance(doc, dict):
        return findings
    jobs = doc.get("jobs") or {}
    events = triggers(doc)
    top_perms = "permissions" in doc

    def add(control, job, message):
        findings.append(Finding(file=str(path), control=control, job=job, message=message))

    for job_id, job in jobs.items():
        if not isinstance(job, dict):
            continue
        if not top_perms and "permissions" not in job:
            add("GHA-02", job_id, "no permissions block at workflow or job level")
        if "uses" in job:
            # Reusable workflow call.
            ref = str(job["uses"])
            if not ref.startswith("./") and "@" in ref and not SHA_RE.match(ref.rsplit("@", 1)[1]):
                add("GHA-12", job_id, f"reusable workflow not pinned to a SHA: {ref}")
            continue
        if "timeout-minutes" not in job:
            add("GHA-11", job_id, "no timeout-minutes")
        for idx, step in enumerate(job.get("steps") or []):
            if not isinstance(step, dict):
                continue
            label = step.get("name") or step.get("uses") or f"step {idx + 1}"
            uses = step.get("uses")
            if uses:
                uses = str(uses)
                if not uses.startswith(("./", "docker://")):
                    ref = uses.rsplit("@", 1)[1] if "@" in uses else ""
                    if not SHA_RE.match(ref):
                        add("GHA-03", job_id, f"'{uses}' is not pinned to a full commit SHA")
                elif uses.startswith("docker://") and "@sha256:" not in uses:
                    add("DEP-04", job_id, f"'{uses}' is not pinned by digest")
                if uses.startswith("actions/checkout@"):
                    with_ = step.get("with") or {}
                    if str(with_.get("persist-credentials", "true")).lower() != "false":
                        add("GHA-08", job_id, f"{label}: checkout without persist-credentials: false")
                    ref_val = str(with_.get("ref", "")) + str(with_.get("repository", ""))
                    if events & PRIVILEGED_TRIGGERS and any(h in ref_val for h in HEAD_REF_HINTS):
                        add("GHA-05", job_id,
                            f"{label}: checks out PR head code under {sorted(events & PRIVILEGED_TRIGGERS)}")
            run = step.get("run")
            if run:
                for expr in EXPR_RE.findall(str(run)):
                    if any(expr.startswith(u) for u in UNTRUSTED):
                        add("GHA-06", job_id,
                            f"{label}: untrusted '${{{{ {expr} }}}}' expanded inside run; pass it via env")
            script = (step.get("with") or {}).get("script") if uses and "github-script" in uses else None
            if script:
                for expr in EXPR_RE.findall(str(script)):
                    if any(expr.startswith(u) for u in UNTRUSTED):
                        add("GHA-06", job_id,
                            f"{label}: untrusted '${{{{ {expr} }}}}' expanded inside github-script")
    return findings


def collect(paths):
    files = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            files += sorted(list(p.rglob("*.yml")) + list(p.rglob("*.yaml")))
        elif p.exists():
            files.append(p)
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", default=[".github/workflows"])
    ap.add_argument("--json", action="store_true", help="print findings as JSON")
    ap.add_argument("--no-fail", action="store_true", help="exit 0 even with findings")
    args = ap.parse_args(argv)
    files = collect(args.paths)
    if not files:
        print("no workflow files found", file=sys.stderr)
        return 2
    findings = [f for path in files for f in check_file(path)]
    if args.json:
        print(json.dumps(findings, indent=2))
    else:
        for f in findings:
            print(f)
        print(f"{len(files)} file(s) checked, {len(findings)} finding(s)")
    return 1 if findings and not args.no_fail else 0


if __name__ == "__main__":
    sys.exit(main())
