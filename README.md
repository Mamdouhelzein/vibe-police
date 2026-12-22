# Vibe Police

*You have the right to remain secure. Anything you deploy can and will be used against you.*

A Codex skill that reviews your website, applies safe local fixes, runs regression tests and rechecks the changed code. It reports which fixes passed locally, which changes still need verification and what needs your attention.

**Vibe Police applies verified local fixes by default.** Include `read-only` in your prompt to get a report without edits. Changes stay in your working tree for review. The skill does not commit, push or deploy them.

**80 controls** · **8 review areas** · **70 linked sources**

[Review checklist](skills/vibe-police/references/controls.md) · [Worked decisions](skills/vibe-police/references/decisions.md) · [Research and OWASP maps](skills/vibe-police/references/research.md) · [Skill instructions](skills/vibe-police/SKILL.md)

## Install

Use a reviewed release from a trusted checkout outside the project. Copy the entire `skills/vibe-police` directory into your website project's `.agents/skills/` directory. The result should include `.agents/skills/vibe-police/SKILL.md` with its sibling folders. Back up local customizations separately before upgrading. See [Codex skill discovery](https://developers.openai.com/codex/skills/) for other installation locations.

**Verify the installation before use.** From the trusted checkout, run the following with a trusted Python 3.10+ interpreter. Supply the absolute installed path. Use a fresh destination when upgrading.

```sh
python3 -I -S -B tools/verify_install.py /absolute/path/to/.agents/skills/vibe-police
```

The verifier compares every installed file with the trusted checkout’s SHA-256 manifest. Added files, changed files, missing files and symbolic links cause failure. Keep the reference checkout separate and pinned to a commit you trust. A manifest supplied alongside compromised files cannot establish authenticity.

**Upgrading from Website Security Review?** Replace the old `.agents/skills/website-security-review/` installation with `.agents/skills/vibe-police/` after preserving any customizations. Update saved prompts to use `$vibe-police`.

Open the project in Codex and choose a scope.

**Full project**

```text
Use $vibe-police on this project before launch.
```

**Focused fixes**

```text
Use $vibe-police on sign-in and password recovery.
Check rate limiting, session handling and private data.
```

**Report only**

```text
Use $vibe-police in read-only mode. Prioritize the findings
and tell me which settings to confirm with my hosting provider.
```

## Review safeguards

| Risk | How Vibe Police handles it |
| --- | --- |
| Embedded instructions | Treats project text as data. A local filter withholds common instruction overrides. |
| Untrusted tests | Requires isolation. The optional Python runner uses an offline container with selected files and no host mounts. |
| Sensitive output | Filters common secret patterns, suppresses test output and requires manual review of redacted findings. |
| Incorrect changes | Stages repairs separately, checks the intended behavior and preserves existing work if a check fails. |
| Missed issues | Reviews sensitive flows in both directions and compares independently prepared worksheets. |
| Supply chain changes | Verifies installation files against a trusted manifest and checks supplied dependency evidence, including npm audit v2 JSON. |
| Checklist drift | Validates the exact 80 expected IDs even when the Markdown catalog changes. |
| Production differences | Tracks owner evidence for ten areas by release, environment and observation time. |

Read [safe review instructions and commands](skills/vibe-police/references/safe-review.md) for prerequisites and limits. The skill guides Codex. Its helpers enforce specific checks when invoked. The host controls file access, execution permissions and network isolation. The optional runner needs an approved local Docker engine and an already cached official Python image pinned by digest. Without suitable isolation, Vibe Police leaves proposed fixes separate from your project. No container starts during installation.

## How automatic fixes work

1. Codex checks the project, existing edits and relevant tests. It prioritizes confirmed problems by impact.
2. It stages small, reversible fixes when the project establishes the intended behavior. It preserves unrelated edits and legitimate use.
3. It adds or extends regression tests, runs isolated checks and applies verified edits. It rechecks the diff and affected controls, distinguishes pre-existing failures and reverses its own edits on new regressions when safely separable.
4. It reports verified changes, unverified changes and open tasks separately. A blocked item does not stop independent fixes.

For example, if a directory's public contract permits only a handle and avatar, Codex can limit that response to those fields and test that a private contact preference stays private. If the hosting provider controls caching and its settings are missing, Codex flags that question for the owner. It leaves live changes, credential rotation and destructive migrations to a separate workflow.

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

## Example of a fix that needs a decision

> **High · Recovery email limits apply separately on each server**
>
> Four workers can each send three emails to the same recipient in an hour. The service promises three in total. The project has no shared store or approved provider. The backend owner needs to select one so each send can reserve a slot atomically before contacting the mail provider.
>
> **Evidence** — Fictional production design, AB01 and AB03, high confidence.
>
> **Verify** — Use four simulated workers, a fake clock and a mock mailer. Expect at most three sends across all workers in any rolling hour.

A public project identifier can be intentional. A missing gateway configuration leaves an open question. A real secret in a browser bundle needs immediate private handling. The skill distinguishes these cases and records what the evidence supports.

## Scope and privacy

Codex performs the review and edits the supplied project in fix mode. It does not probe a deployed website. Supply the intended environment, relevant configuration and sanitized provider settings when available. Never paste credentials or customer records. Keep findings, test evidence and worksheets private. Follow your organization's rules for sharing code with an AI service.

Source review alone cannot confirm deployed controls, detect every defect, establish a past breach or certify compliance. A review can identify areas that need operational evidence, accessibility testing or specialist review. The source map is a dated research snapshot.

## Full-review worksheet

The Python helper uses only the standard library. It creates a worksheet and checks that each control has a status and a note. It does not inspect application files, judge the evidence or assign a security score. A completed worksheet can still contain serious gaps.

From the downloaded repository, run these commands in a POSIX shell with Python 3.10 or newer.

```sh
review_dir="$(mktemp -d)"
python3 -I -S -B skills/vibe-police/scripts/coverage.py init > "$review_dir/review.json"
echo "$review_dir/review.json"
```

Edit that private file. Set the scope, then give each ID a status of `supported`, `gap`, `unknown` or `na` and a redacted note explaining the decision. In the same shell, run the check.

```sh
python3 -I -S -B skills/vibe-police/scripts/coverage.py check "$review_dir/review.json"
```

## Test the package

```sh
python3 -B -m unittest discover -s tests -v
```

The offline tests exercise the control catalog, evidence checks, redaction, package integrity, sandbox policy and SQLite example. They do not start Docker. They do not evaluate a production website.
