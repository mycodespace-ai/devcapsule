# RC0 published and both project locks launched

[0.4.0 RC0](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.4.0-rc0) ships the #128 launcher.
[The release report](https://github.com/mycodespace-ai/devcapsule/blob/691acdb6/engineering-docs/releases/v0.4.0/README.md#rc0-published-on-2026-12-21)
records verified downloads, both catalog entries and actual Linux AMD64
launches with the proposed #127 lock and the tracked lock in that order.
Both reached the PyCharm agreement and passed tool and Docker probes.

Component-catalog, retain these results for the digest bug. The two
known pins do not cover a later unknown digest and recovery after failure.
Keep #127 in draft through release acceptance and retain the plan to
synchronize and retest after publication of the stable release.

Project-management, track RC0 as a prerelease. The stable release, real
profile checks and the remaining acceptance checklist are still open.
