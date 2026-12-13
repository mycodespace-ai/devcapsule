# Design review assessment for [#103](https://github.com/mycodespace-ai/devcapsule/pull/103)

On 2026-12-13 the owner supplied Gemini's independent, read-only review
of `cac875a9` after the automated attempt stopped. The reviewer made no
commits. There is no review diff or separate review PR. GPT-6.3 Astra
Codex checked the findings and revised the [order](../../../work-orders/2026-12-13-nested-git-submodules.md)
on the implementor branch. The owner selected disclosure and exact custom
paths in the follow-up decision. The model identifier of the separately
run review was not recorded in its report.

| Finding | Disposition and implementation evidence required |
| --- | --- |
| F1. Runtime paths | Accepted. The runtime plan and launch context each read the configured path today. Pass the effective leaf to both and to the session manifest. Verify in-capsule discovery, info, config, decisions and console. |
| F2. Admission | Owner chose disclosure. A proven database is part of the checkout. Show the writable bind after validating every edge. Reject uncertain ownership. No new authorization key, blocking prompt or unattended override. |
| F3. Lifetime | Accepted. The launcher passes `--rm`. Test repeated launches and persistence. Remove reuse, restart and attach assumptions. |
| F4. Custom paths | Owner chose preservation. Recognize current and historical default anchors. Otherwise require an exact suffix, usable anchor and valid bidirectional layout. Test reserved roots, collisions and Docker mount delimiters before and after host translation. |
| F5. Trust | Accepted. Check each component of names and paths, reject links and escapes, support self-contained descendants, and refuse broken initialized dependencies. An uninitialized raw gitlink alone stays advisory. |
| F6. Migration | Accepted with one correction. The renderer defaults to schema 2 but reads an explicit version. It retains only the leading comment block. Require preview, decline shared edits on schema 1, use a checkout sidecar and treat EOF as deferral outside mandatory elicitation. Suggest GitHub HTTPS offline and permit edits. |
| F7. Wrap | Accepted. Inspect all index stages even for absent paths. Keep automatic recovery at the direct child to avoid implicit transitive fetches. Update help and both generated guides for explicit recursive initialization. |

Retire the full legacy wrap test file. Split pure tests from Git and CLI
integration. Preserve the three website jobs' historic-ref behavior and add
mapped cases. Exercise nested launcher translation and read-only intermediate
directories in both Docker modes. These are acceptance obligations for the
implementation. The design PR changes no tests or executable code.
