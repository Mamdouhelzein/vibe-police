# Worked decisions

Use these to calibrate a review. The examples describe fictitious projects. Test data should be inert. No live requests, load generation, real tokens or exploit demonstrations are needed.

## Rate limiting · AB01–04

Build a small matrix for the actual site. Follow the first expensive or irreversible operation back to the enforcing control. Write down who consumes the budget, what it counts, how far it reaches, and how it recovers.

| Example action | Budget and placement | What establishes protection |
| --- | --- | --- |
| Password recovery | Before generating mail, limit normalized destination and network separately | Shared counters and a generic public response, independent of account existence |
| Search or export | At admission, by tenant, user and work estimate | Page and cost caps, bounded workers and cancellation |
| SMS or AI generation | Before paid work, by recipient or tenant plus global spend | Quota reservation, reconciliation, provider cap and alert owner |
| Login | Before repeated expensive checks, with account and network signals | Graduated delay, safe recovery, no permanent third-party lockout |

Example local check — set a **test-only** policy of two sends per simulated minute. Alternate three calls between two fake workers on one clock. Expect two total sends, no third send, no account disclosure and recovery after the simulated window. Choose production thresholds from traffic, provider cost, accessibility and abuse history. A gateway request limit may protect capacity while leaving per-recipient costs unbounded. A UI countdown provides feedback only.

If a managed gateway is claimed but no policy is supplied, mark the gateway **unknown**. Ask for sanitized route bindings, identity keys and window scope. If a documented global quota is implemented only as independent in-memory counts across multiple workers, report the demonstrated mismatch within that layer.

## Client keys · DATA01–04

1. Determine what the credential authorizes using provider documentation and redacted role metadata. A public project identifier or payment publishable key can be intentional. A service credential with privileged access must stay server-side.
2. Identify what the browser actually receives. Check public build-time substitution such as Vite's VITE_ and Next.js NEXT_PUBLIC_, static JSON, source maps, client props, logs and cacheable responses. An environment file can still feed public JavaScript. A suspicious variable name alone does not prove a secret was shipped.
3. Move privileged operations behind an authenticated server boundary. Authorize each operation, constrain inputs and apply limits. Avoid a generic proxy that forwards arbitrary requests with a privileged key. Scope public keys with available provider controls and data policies.
4. For credible exposure, privately notify the owner promptly. Recommend revocation or coordinated replacement as urgency and continuity require, redeployment and cache cleanup. Preserve sanitized evidence, review relevant usage logs from first possible exposure, assess affected data and verify the old credential's revoked state via owner records. Removing text from Git history alone cannot contain exposure. Never reproduce the value.

**Regression** — in an isolated build with a dummy private marker, verify by boolean assertion that browser artifacts and rendered responses exclude it. A public marker intended for the browser may remain. A clean build does not establish historical safety.

## SQL injection prevention · IN02

Trace user input, imported values and saved filters to the final query boundary. Verify the actual API binds values and that dynamic syntax comes from a fixed server map. ORM model use elsewhere gives no assurance about a custom report. An interpolated placeholder in a documented parameterizing tagged template may be safe.

Illustrative Python SQLite pattern, with tenant_id obtained from the authorized session and sort supplied as a public choice:

```python
columns = {"recent": "created_at", "title": "title"}
if sort not in columns:
    raise ValueError("Unknown sort option")
statement = (
    "SELECT title FROM notes WHERE tenant_id = ? AND author = ? "
    "ORDER BY " + columns[sort]
)
rows = connection.execute(statement, (tenant_id, author)).fetchall()
```

**Regression** — use a local temporary database and an author named O'Neil in two tenants. Expect the correct tenant's rows only. Unknown sort choices must fail validation before database work. Use the placeholder syntax of the actual driver. Escaping quotes manually or relying on a firewall is inadequate.

## Cross-site scripting prevention · IN06–07, WEB05

Separate delivery from rendering. A profile label may be stored once, rendered in a server view, then reused by browser code in a support dashboard. Review all three. A static string assigned to an HTML property does not establish a user-controlled flow.

| Destination | Preferred decision | Inert local check |
| --- | --- | --- |
| Text | Autoescaped template interpolation or element.textContent | The label `<b>Sample</b>` appears literally, with no child element |
| Formatted article | Maintained HTML sanitizer with explicit elements, attributes and URL policy after Markdown conversion | Allowed emphasis survives. A disallowed decorative element is removed |
| Link | Parse and validate intended schemes and origins, then assign through a safe property | An unapproved destination is declined |
| Bootstrap data | Framework-safe JSON serialization, separated from executable code | Quotes, ampersands and angle brackets round-trip as data |

A Content Security Policy limits impact. It does not establish correct rendering. Missing policy alone does not demonstrate XSS.

## Evidence quality

- **Supported in scope** — a reviewed framework default in the installed version applies to this router and no override disables it. Name the version, route and inspected scope. Do not claim production verification.
- **Gap** — the production configuration explicitly enables verbose diagnostic output for a public site. Cite the setting and likely disclosure, disable the flag at the source and check a simulated error returns a safe message.
- **Unknown** — the repository contains a development-only debug flag and no production configuration. Request effective runtime settings. Avoid a high-severity finding based on the example.
- **Not applicable** — a static documentation site with no database or query integrations has no SQL path. State that boundary. Still consider its build, third-party scripts, hosting and deployment access.
