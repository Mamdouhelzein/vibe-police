# Vibe Police

A website security skill for **Claude Code** and **Codex**. It reviews your code and configuration, explains the risks, and tests fixes before applying them locally.

> **Start with `read-only` if you want a report without edits.** By default, Vibe Police can change your files. It never commits, pushes, or deploys those changes.

## Quick start

New here? Install Vibe Police using one of the methods below. Then open your website project and type the command in your assistant’s chat.

| Installation | Report only | Review and apply verified fixes |
| --- | --- | --- |
| Claude Code plugin | `/vibe-police:vibe-police read-only` | `/vibe-police:vibe-police` |
| Claude Code standalone | `/vibe-police read-only` | `/vibe-police` |
| Codex | `$vibe-police read-only` | `$vibe-police` |

By default, the review covers the whole project. To focus on one feature, add a question or task.

```text
/vibe-police:vibe-police read-only Can a customer change a price at checkout?
```

```text
$vibe-police Review admin permissions and fix any unauthorized access.
```

## Install

Choose one method. Verify your copy before running the bundled helpers.

### Claude Code plugin

Run this in **Claude Code**, then start a new session in the project you want to review.

```text
/plugin install vibe-police --marketplace Mamdouhelzein/vibe-police
```

In `/vibe-police:vibe-police`, the first name identifies the plugin and the second identifies the skill.

<details>
<summary>If Claude Code does not recognize the one-step install</summary>

Run these commands one at a time in Claude Code, then start a new session.

```text
/plugin marketplace add Mamdouhelzein/vibe-police
/plugin install vibe-police@vibe-police-tools
```

See [Claude Code plugin marketplaces](https://code.claude.com/docs/en/plugin-marketplaces) for more help.

</details>

### Codex or Claude Code standalone

1. [Download the repository ZIP](https://github.com/Mamdouhelzein/vibe-police/archive/refs/heads/main.zip) and extract it outside your website project.
2. Copy the **entire** `skills/vibe-police` folder into your website project. Create the parent folders if needed.
   - **Codex** — copy it into `.agents/skills/`.
   - **Claude Code** — copy it into `.claude/skills/`.
3. Reopen your project. You should now have `.agents/skills/vibe-police/SKILL.md` or `.claude/skills/vibe-police/SKILL.md`, with the scripts and references alongside it.

For all Claude Code projects, you can use `~/.claude/skills/vibe-police/` instead. See [Claude Code skills](https://code.claude.com/docs/en/skills) or [Codex skills](https://developers.openai.com/codex/skills/) for other installation options.

<details>
<summary>Verify an installation or upgrade an older copy</summary>

Use a separate, trusted checkout of the same version. From its root, run the following in a **terminal** with Python 3.10 or newer. Replace the example path with the installed folder containing `SKILL.md`. For the plugin, use the `skills/vibe-police` folder inside the installed plugin.

```sh
python3 -I -S -B tools/verify_install.py "/absolute/path/to/skills/vibe-police"
```

The verifier compares files against the trusted checkout’s SHA-256 manifest. If it finds added, missing, changed, or linked files, investigate before continuing. A manifest from the same untrusted copy cannot establish authenticity.

When upgrading, back up customizations separately and install into a clean folder. If you used the old Website Security Review skill, replace `.agents/skills/website-security-review/` with `.agents/skills/vibe-police/` and update your prompts to use `$vibe-police`.

</details>

## What it checks

The [full checklist](skills/vibe-police/references/controls.md) covers **80 controls across eight areas**.

| Area | Questions the review asks |
| --- | --- |
| Accounts and access | Can a member become an admin or read someone else’s records? |
| Business rules and abuse | Can a customer change prices, reuse coupons, or bypass rate limits? |
| Input and rendering | Are database queries protected against SQL injection? Can user content cause cross-site scripting (XSS)? |
| Browser and transport | Are cookies, HTTPS, cross-origin requests, and shared caches configured safely? |
| Secrets and privacy | Could private API keys or customer data appear in browser code, logs, or exports? |
| Payments and integrations | Does the server confirm payment before fulfillment? Can duplicate notifications repeat an order? |
| Deployment | Are debug settings, dependencies, cloud permissions, and release workflows safe? |
| Recovery and user safety | Can the team restore backups? Can users recover accounts without losing work? |

## What you get back

The report ranks findings by impact, identifies the affected code, and lists the checks that ran. Here’s an example from a fictional store.

| Result | Example |
| --- | --- |
| **Fixed and verified locally** | Checkout now uses the catalog price. Tests confirmed that changing the displayed price leaves the amount due unchanged. |
| **Still open** | Each server allows three recovery emails per hour. The team needs a shared counter to enforce the limit across all servers. |
| **Needs deployment evidence** | The hosting provider controls caching. Supply redacted production settings to confirm that private order pages stay out of shared caches. |

In fix mode, the assistant tests both allowed and denied actions. If a fix breaks existing behavior, it rolls back its edits when it can preserve your work.

## Safety and limits

- **Review scope.** Vibe Police reviews files and evidence you provide. It does not probe a live site. A local review cannot guarantee security or certify compliance.
- **Privacy.** Never paste credentials or customer records. Share redacted settings and keep reports private. The built-in filter can miss sensitive data.
- **Test isolation.** Project code requires an approved isolated environment. Without one, Vibe Police can still review files and propose fixes. The optional Python runner requires Docker and a preapproved local image. Installation does not start Docker.

See [how the safeguards work](skills/vibe-police/references/safe-review.md), [worked examples](skills/vibe-police/references/decisions.md), and [research and OWASP mappings](skills/vibe-police/references/research.md).

## Optional tools and tests

<details>
<summary>Track coverage for all 80 controls</summary>

From the downloaded repository root, run these commands in a POSIX terminal with Python 3.10 or newer.

```sh
review_dir="$(mktemp -d)"
python3 -I -S -B skills/vibe-police/scripts/coverage.py init > "$review_dir/review.json"
echo "$review_dir/review.json"
```

Edit the private JSON file at the printed path. Set the scope and give each control a redacted note and a status of `supported`, `gap`, `unknown`, or `na`. In the same terminal, check the completed worksheet.

```sh
python3 -I -S -B skills/vibe-police/scripts/coverage.py check "$review_dir/review.json"
```

The helper checks that every control is accounted for. It cannot judge the evidence or give a security score.

</details>

<details>
<summary>Run the package tests and validate the Claude Code plugin</summary>

From the repository root, run the offline test suite.

```sh
python3 -B -m unittest discover -s tests -v
```

The suite includes [196 access and checkout cases](tests/access_checkout/README.md) across ten fictional scenarios. It also restores each of 24 incorrect settings individually to confirm the checks catch it. These tests do not call an AI model, start Docker, or evaluate a live website.

With the Claude Code CLI installed, validate both manifests.

```sh
claude plugin validate --strict .claude-plugin/plugin.json
claude plugin validate --strict .claude-plugin/marketplace.json
```

</details>

*You have the right to remain secure. Anything you deploy can and will be used against you.*
