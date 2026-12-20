# Research and control map

Research snapshot · 20 December 2026. This is a selection of defensive sources and an original review method. Use the current vendor guidance for the deployed release before recommending exact settings. The [80 controls](controls.md) are grouped for practical review. They do not reproduce a standard or establish conformance.

## What the evidence changes

The [2026 Verizon DBIR overview](https://www.verizon.com/about/news/breach-industry-wide-dbir-finds) attributes 31% of breaches to vulnerability exploitation as the initial entry point and reports third-party involvement in 48%. [Mandiant M-Trends 2026](https://cloud.google.com/security/resources/m-trends-executive-edition) reports exploits as the most common initial infection vector at 32% in its investigations, with voice phishing at 11%. These studies use different populations and definitions. Neither estimates a particular website's probability of compromise. The percentages overlap in meaning and should never be added.

Use these observations to prioritize exposed software updates, supplier boundaries and support-assisted account recovery. Use the [MITRE CWE Top 25 for 2025](https://cwe.mitre.org/top25/archive/2025/2025_top25_list.html) to recognize recurring implementation mistakes and [CISA product security guidance](https://www.cisa.gov/sites/default/files/2025-01/joint-guidance-product-security-bad-practices-508c_0.pdf) to address unsafe defaults upstream. Review consequences independently of attack frequency.

| Harm or incident | Questions that change priority | Control families |
| --- | --- | --- |
| Account takeover, credential reuse, phishing or session theft | Can support undo MFA? Can a former member retain access? | ID01–09, AB01, WEB02, SAFE03–05 |
| Tenant data disclosure, insider abuse or public files | Is the data deliberately public? Are downloads, caches and exports subject to the same policy? | ID08–10, WEB07, DATA05–10 |
| Site defacement, malicious script insertion or checkout skimming | Who can publish scripts or edit content? Where is customer input rendered? | IN04–07, WEB05–10, OPS06–10 |
| Injection or unintended server operations | Are data, executable instructions, query syntax and network authority separated? | IN01–10, INT01–04 |
| Fraud, duplicate payments or fabricated fulfillment | Which service confirms price, recipient and final state? Can retries repeat the effect? | AB08–10, INT05–06, SAFE07 |
| Bot abuse, denial of service and surprise bills | Does the limit bind to the costly action across all workers? What happens during failure? | AB01–07, INT07–09, SAFE08 |
| Secret disclosure or supply chain compromise | Which privileges and environments can be affected? Can the owner revoke and rebuild? | DATA01–04, OPS03–10 |
| Extortion, deletion or service interruption | Can the team detect changes and restore clean data within an acceptable time? | SAFE01–08 |
| Accidental sharing, tracking, exclusion or lost work | Can people understand, refuse, correct and recover from consequential actions? | DATA08–10, SAFE09–10, AB10 |

## Standards crosswalk

Use [OWASP ASVS 5.0.0](https://asvs.owasp.org/) for deeper requirements and versioned verification. The [OWASP Top 10 for 2025](https://top10.owasp.org/2025/) and [API Security Top 10 for 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/) identify risk categories. The two halves of each row below are independent indexes. Numbers are not risk scores or one-to-one equivalences.

| Web risk | Review IDs | API risk | Review IDs |
| --- | --- | --- | --- |
| A01 Access control | ID08–10, WEB03, INT03 | API1 Object access | ID09, DATA05–06 |
| A02 Misconfiguration | WEB01–07, OPS01–06 | API2 Authentication | ID01–07, AB01 |
| A03 Supply chain | OPS07–10, WEB10 | API3 Property access | ID10, IN01 |
| A04 Cryptographic failures | DATA01–07, WEB01, ID02 | API4 Resource limits | AB01–06, INT07–09 |
| A05 Injection | IN01–10, DATA10 | API5 Function access | ID08, INT07–08 |
| A06 Insecure design | AB01–10, SAFE10 | API6 Business flow abuse | AB04, AB07–10 |
| A07 Authentication | ID01–07, AB01 | API7 Server-side requests | INT03 |
| A08 Software and data integrity | IN05, INT04–06, OPS08–10 | API8 Configuration | WEB01–04, OPS01–05 |
| A09 Logging and alerting | SAFE03–05, SAFE08 | API9 Inventory | INT10, OPS05–07 |
| A10 Exception handling | SAFE01–02, SAFE07, AB06 | API10 Third-party data | INT03–06 |

## Implementation references

### Identity and access

- [NIST SP 800-63B-4](https://csrc.nist.gov/pubs/sp/800/63/b/4/final) informs password, authenticator and throttling decisions. See OWASP on [authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html), [password storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [factor replacement](https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html) and [recovery](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html).
- Review [session lifecycle](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) separately from [authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html). For delegated identity use [OAuth security BCP](https://www.rfc-editor.org/rfc/rfc9700.html) and [JWT BCP](https://www.rfc-editor.org/rfc/rfc8725.html).

### Cost, availability and business rules

- [API4 resource consumption](https://api-security.owasp.org/editions/2023/en/0xa4-unrestricted-resource-consumption/) includes downstream provider charges. Pair [denial-of-service prevention](https://cheatsheetseries.owasp.org/cheatsheets/Denial_of_Service_Cheat_Sheet.html) with [HTTP 429 semantics](https://www.rfc-editor.org/rfc/rfc6585) and the actual [proxy trust configuration](https://expressjs.com/en/guide/behind-proxies.html).
- [OWASP automated threats](https://devguide.owasp.org/en/04-design/01-threat-modeling/08-automated-threats/) and [business logic security](https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html) guide checks for fair use, state transitions and duplicate operations.

### Injection and browser rendering

- [CISA SQL guidance](https://www.cisa.gov/sites/default/files/2024-03/SbD%20Alert%20-%20Eliminating%20SQL%20Injection%20Vulnerabilities%20in%20Software_508c.pdf), [OWASP query construction](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html) and [Python SQLite binding](https://docs.python.org/3/library/sqlite3.html) support the [worked example](decisions.md). Also review [input validation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html), [XML processing](https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html) and [deserialization](https://cheatsheetseries.owasp.org/cheatsheets/Deserialization_Cheat_Sheet.html).
- [CISA XSS guidance](https://www.cisa.gov/sites/default/files/2024-09/Secure%20by%20Design%20Alert_Eliminating%20Cross%20Site%20Scripting%20Vulnerabilities_508c.pdf), [contextual output protection](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html) and [DOM security](https://cheatsheetseries.owasp.org/cheatsheets/DOM_based_XSS_Prevention_Cheat_Sheet.html) inform separate server and client rendering decisions.

### Origin and transport

- Use MDN's [browser security guides](https://developer.mozilla.org/en-US/docs/Web/Security/Practical_implementation_guides), [cookies](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie) and [CORS](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS) alongside OWASP [CSRF](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html), [CSP](https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html) and [TLS](https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html) guidance.
- Check actual proxy policies against [HTTP cache rules](https://www.rfc-editor.org/rfc/rfc9111.html) and [HTTP/1.1 framing](https://www.rfc-editor.org/rfc/rfc9112.html).

### Secrets, storage and privacy

- Trace [secret lifecycle](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) and [leak response](https://docs.github.com/en/code-security/secret-scanning/working-with-secret-scanning-and-push-protection/remediating-a-leaked-secret). Check client substitution in [Vite](https://vite.dev/guide/env-and-mode) and [Next.js](https://nextjs.org/docs/app/guides/environment-variables). Verify actual permissions using provider guidance such as [Supabase API keys](https://supabase.com/docs/guides/api/api-keys).
- Assess [Firebase rules](https://firebase.google.com/docs/rules/insecure-rules), [S3 access policy](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html), [spreadsheet export safety](https://community.owasp.org/attacks/CSV_Injection) and [W3C privacy principles](https://www.w3.org/TR/privacy-principles/) when relevant.

### Files and integrations

- Review [file handling](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html), [outbound request controls](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html), [REST](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html) and [vendor response handling](https://api-security.owasp.org/editions/2023/en/0xaa-unsafe-consumption-of-apis/).
- Consult feature-specific guidance for [Stripe event delivery](https://docs.stripe.com/webhooks), [GraphQL](https://cheatsheetseries.owasp.org/cheatsheets/GraphQL_Cheat_Sheet.html), [WebSockets](https://cheatsheetseries.owasp.org/cheatsheets/WebSocket_Security_Cheat_Sheet.html) and [AI tool authority](https://genai.owasp.org/llm2026/llm032026-excessive-agency/).

### Deployment and software supply chain

- Use [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final), [OWASP supply chain guidance](https://cheatsheetseries.owasp.org/cheatsheets/Software_Supply_Chain_Security_Cheat_Sheet.html), [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use) and [CISA's known exploited vulnerabilities catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) to inform patch and release decisions. Check affected versions and fixes with the vendor.
- Compare production settings to the relevant [Django deployment checklist](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/), [Kubernetes security checklist](https://kubernetes.io/docs/concepts/security/security-checklist/), [infrastructure as code guidance](https://cheatsheetseries.owasp.org/cheatsheets/Infrastructure_as_Code_Security_Cheat_Sheet.html), [subdomain retirement guidance](https://cheatsheetseries.owasp.org/cheatsheets/Subdomain_Takeover_Prevention_Cheat_Sheet.html) and [NCSC email guidance](https://www.ncsc.gov.uk/collection/email-security-and-anti-spoofing).

### Resilience and user safety

- Connect [error handling](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html) and [logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) to [NIST incident response](https://csrc.nist.gov/pubs/sp/800/61/r3/final) and [CISA recovery guidance](https://www.cisa.gov/sites/default/files/2025-03/StopRansomware-Guide%20508.pdf).
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) informs accessible authentication, timing, error identification and prevention for consequential transactions. A focused check does not establish site-wide accessibility.
