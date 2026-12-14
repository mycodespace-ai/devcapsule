---
status: fixed
severity: minor
target: 0.3.1
owner: wrapped-projects
opened: 2026-12-14
requirements: [R-WRAP-001]
---

# Wrap blames ignore rules for unrelated Git failures

The owner ran wrap with three existing checkouts and two authorizations.
Git reported that the third directory had no commit checked out. Wrap
advised checking the wrapper's ignore rules even though it had already
verified the checkout's HEAD. The owner's host repositories are outside
the development capsule. The underlying host cause remains unconfirmed.

With Git 2.43.0 on Linux, create a fresh SHA-1 wrapper with three nested
repositories. Give each a commit and an origin. Use SHA-256 for the
third checkout only. Running wrap on all three reproduces the reported
diagnostic. Reversing the formats reproduces it too. An existing wrapper
index lock also led to incorrect ignore advice. All three new regression
cases failed before the change.

On ws-wrapped-projects/wrap-sources, check object formats when Git
refuses to stage a local source and ask Git whether the path is ignored.
The owner requested the exact invocation and full error output. Show
the quoted command and preserve both streams, withholding credentials.
Close once the tests show that both format combinations explain the
incompatible pin, an unrelated failure preserves Git's reason, a real
ignore rule retains its advice and the batch leaves all pins and the
wrapper index alone. This change never rewrites repositories.
