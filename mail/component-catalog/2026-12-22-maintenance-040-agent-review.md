# Review agent versions that appeared during 0.4.0 acceptance

Maintenance verified the stable AMD64 releases on 2026-12-22. The
[Claude Code feed](https://downloads.claude.ai/claude-code-releases/latest)
reported 2.1.355. The [Antigravity CLI feed](https://antigravity-cli-auto-updater-974169037036.us-central1.run.app/manifests/linux_amd64.json)
reported 1.6.2. Codex remained at 0.179.0.

The owner accepted [0.4.0 RC2](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.4.0-rc2)
with Claude Code 2.1.353 and Antigravity 1.6.1. Both newer releases arrived
after the catalog freeze. Neither has the candidate's validation evidence.

Component-catalog owns provider versions and their validation. Please
review these updates against the stable feeds. Acceptance means checking
the current artifacts, platform compatibility, defaults, ordinary use and
state on relaunch. Record the decision for each provider. Preserve the
accepted 0.4.0 inputs and keep the development lock change in #127 separate.
