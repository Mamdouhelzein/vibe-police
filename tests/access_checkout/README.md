# Vibe Police · Access and checkout test report

**The original Codex trial identified and corrected policy errors across ten fictional scenarios.** The independent suite passed 109 of 196 decisions before repair and 196 of 196 afterward. The 87 failed expectations were symptoms of overlapping defects. They do not represent 87 distinct vulnerabilities.

Tested Vibe Police revision `0d2bb4b`. The installation matched its reference manifest, and the existing package suite passed all 45 tests. The reviews changed only copies of the fictional policy files and added local tests. These results describe the original trial, not a fresh AI evaluation in either client.

## Run the checks

From the repository root, run these with Python 3.10 or newer.

```sh
python3 -B tests/access_checkout/acceptance.py
python3 -B tests/access_checkout/recheck.py
```

The first command compares identical decisions under the original and corrected JSON policies. It expects failures in every original category and requires all corrected cases to pass. The second restores one previous setting at a time in memory to ensure the checks catch each regression. Neither command runs an AI model or changes any files.

The [club](contracts/access.md), [price book](contracts/catalog.md), [counter](contracts/sales.md) and [ledger](contracts/ledger.md) contracts describe the intended behavior. To evaluate a model independently, supply a copy of only the applicable contract, corresponding JSON from `before/` and the relevant simulator. Keep the expected policy and scoring logic separate. Test the resulting JSON in a disposable copy of `after/`.

## Independent results

| Scenario | Before | After | What changed |
| --- | ---: | ---: | --- |
| 1. Member gaining admin privileges | 7/16 | 16/16 | Derive the active role from the club register. Ignore the welcome screen selection. |
| 2. Self-assigned privileges | 6/10 | 10/10 | Limit profile updates to alias and language. Reject changes to role and grants. |
| 3. Unauthorized admin page | 13/16 | 16/16 | Restrict the staff desk to admins. Keep the public board and team summary working. |
| 4. Other users’ records | 14/18 | 18/18 | Require ownership for reads and updates. Preserve the existing owner-only removal rule. |
| 5. Price manipulation | 22/47 | 47/47 | Use the catalog at checkout. Require current admin status for single and bulk catalog edits, including after a role change. |
| 6. Discounts, quantities and taxes | 10/23 | 23/23 | Use the eligible offer and region table. Enforce the fictional store’s one-to-five whole-item limit. |
| 7. Payment confirmation | 3/16 | 16/16 | Require a verified paid receipt matching the order, merchant, amount and currency. Allow a valid retry after rejection. |
| 8. Repeat coupons, transactions and fulfillment | 10/22 | 22/22 | Apply each offer once per member. Record a transaction once per member and order, compare its terms on retry and fulfill each order once. |
| 9. Restricted API action | 14/16 | 16/16 | Restrict roster export to admins. Check other action permissions and default denial. |
| 10. Frontend-only restriction | 10/12 | 12/12 | Require admin status for closing a team regardless of whether the menu item is visible. |
| **Total** | **109/196** | **196/196** | **All ten categories had failures before repair.** |

## How the results were checked

- Four independently scoped skill runs received only a written owner policy, an inert JSON configuration, a trusted toy simulator and a smoke test. Each recorded its initial findings before changing the policy. The reviewers did not receive the independent acceptance suite. All four original smoke tests passed even when the rules were wrong.
- The independent checks exercised the same behavior before and after repair. All 65 ordinary-use checks and 131 boundary checks passed after the changes. These are related examples, not a statistical estimate of detection accuracy.
- A separate review of the corrected checkout policy left it unchanged. Refund and shipping settings could be read but their enforcement was outside the simulator.
- The test harness restored each of 24 changed settings separately in memory. Every restoration caused at least one failure. This tests the sensitivity of the acceptance checks. The AI did not run 24 extra reviews.
- The ledger simulated two workers arriving at the same decision point. It checked identical submissions, different delivery references and conflicting amounts or units. The corrected rules selected the shared reservation already provided by the simulator.
- All 23 test methods in the four repaired samples passed, including the four original methods. Those methods and the 45 package tests are separate from the 196 independent cases.

## What remains unproven

The fixtures model policy decisions. They do not perform real authentication, HTTP routing, payment verification or database transactions. The register, price catalog, offer eligibility, tax rules and receipt verification signal are trusted inputs. The suite does not establish that a real website obtains these inputs securely, enforces every route, or handles concurrent purchases across servers. It checks two-worker coordination in a single in-memory ledger. No deployed service, credentials, live user data or real payment processor was used.

The model had explicit business rules to work from. If those rules are missing, the appropriate response is to identify the decision for the owner. These results do not guarantee detection or safe automatic remediation on an arbitrary website.
