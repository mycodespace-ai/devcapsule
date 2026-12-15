---
status: closed
severity: minor
target: 0.3.1
owner: wrapped-projects
opened: 2026-12-14
closed: 2026-12-14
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

The fix on ws-wrapped-projects/wrap-sources shows the quoted command
and full error output before any advice. It withholds credentials.
On staging failure it compares repository object formats for local
checkouts and asks Git whether the destination is ignored. Additional
probes that exit unsuccessfully cannot replace the original diagnostic.

Validated on 209613b7 with 100 focused unit tests and 109 integration
tests. Both format combinations explained the incompatible pin.
Real ignore rules retained the advice. A locked index preserved Git's
error on both an existing checkout and a clone destination. Refused
batches left the wrapper index and source pins alone. A 35-line
diagnostic survived intact. This closes the reporting defect. The
owner's underlying Git refusal still needs host evidence.
