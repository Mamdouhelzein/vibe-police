# Website Security Review

A Codex skill for reviewing a website before launch, checking a pull request or planning security fixes. It works from your project files and sanitized deployment evidence. Each finding explains who could be affected, what to change and how to verify the fix.

**80 controls** · **8 review areas** · **70 linked sources**

[Review checklist](skills/website-security-review/references/controls.md) · [Worked decisions](skills/website-security-review/references/decisions.md) · [Research and OWASP maps](skills/website-security-review/references/research.md) · [Skill instructions](skills/website-security-review/SKILL.md)

## Install

Download the repository and copy the entire `skills/website-security-review` directory into your website project's `.agents/skills/` directory. The result should include `.agents/skills/website-security-review/SKILL.md` with its sibling folders. Keep any existing local customization when updating. See [Codex skill discovery](https://developers.openai.com/codex/skills/) for other installation locations.

Open the project in Codex and try one of these prompts.

```text
Use $website-security-review for a full prelaunch review. Keep it read-only.
Give me a prioritized fix list, coverage by control ID and anything I need
to confirm with my hosting provider.
```

```text
Use $website-security-review on this checkout change. Check payment
confirmation, duplicate submissions, authorization and private data.
Explain any release blockers in plain language.
```

```text
Use $website-security-review to check sign-in and password reset limits,
API key handling, SQL parameter binding and XSS defenses. Add local
regression tests for the fixes we agreed on.
```

## What gets reviewed

| Area | Examples |
| --- | --- |
| Identity and access | Passwords, MFA recovery, sessions, OAuth, role and tenant boundaries |
| Abuse and business rules | Rate limits across replicas, bot abuse, spend caps, duplicate orders |
| Input and rendering | SQL and NoSQL, XSS, templates, command handling, unsafe imports |
| Browser and transport | HTTPS, cookies, CORS, CSRF, security headers, shared caches |
| Secrets and privacy | Public versus privileged keys, storage policies, logs, retention, exports |
| Integrations | Uploads, server requests, webhooks, GraphQL, WebSockets, AI tools |
| Deployment | Debug flags, previews, DNS, containers, dependencies, CI permissions |
| Resilience and user safety | Error handling, alerts, backups, rollback, accessible recovery, lost work |

## What a finding looks like

> **High · Recovery email limits apply separately on each server**
>
> Four workers can each send three emails to the same recipient in an hour. The service promises three in total. The backend owner should reserve each send against one shared, atomic limit before contacting the mail provider.
>
> **Evidence** — Fictional production design, AB01 and AB03, high confidence.
>
> **Verify** — Use four simulated workers, a fake clock and a mock mailer. Expect at most three sends across all workers in any rolling hour.

A public project identifier can be intentional. A missing gateway configuration leaves an open question. A real secret in a browser bundle needs immediate private handling. The skill distinguishes these cases and records what the evidence supports.

## Scope and privacy

Codex performs the review. It does not probe a deployed website. Supply the intended environment, relevant configuration and sanitized provider settings when available. Never paste credentials or customer records. Keep findings, test evidence and worksheets private. Follow your organization's rules for sharing code with an AI service.

Source review alone cannot confirm deployed controls, detect every defect, establish a past breach or certify compliance. A review can identify areas that need operational evidence, accessibility testing or specialist review. The source map is a dated research snapshot.

## Optional worksheet

The Python helper uses only the standard library. It creates a worksheet and checks that each control has a status and a note. It does not inspect application files, judge the evidence or assign a security score. A completed worksheet can still contain serious gaps.

From the downloaded repository, run these commands in a POSIX shell with Python 3.10 or newer.

```sh
review_dir="$(mktemp -d)"
python3 skills/website-security-review/scripts/coverage.py init > "$review_dir/review.json"
echo "$review_dir/review.json"
```

Edit that private file. Set the scope, then give each ID a status of `supported`, `gap`, `unknown` or `na` and a redacted note explaining the decision. In the same shell, run the check.

```sh
python3 skills/website-security-review/scripts/coverage.py check "$review_dir/review.json"
```

## Test the package

```sh
python3 -B -m unittest discover -s tests -v
```

The offline tests cover worksheet validation, note privacy, relative documentation links and the SQLite query pattern. They do not evaluate a production website.
