# Native Graphviz evidence for both published bases

This supplements the base comparison in
`2026-12-21-component-catalog-base-and-acceptance-checks.md`.
Maintenance collects native evidence for release acceptance.

[Native workflow 50709248972](https://github.com/mycodespace-ai/devcapsule/actions/runs/50709248972)
passed at `46b8140757bc2eb0b7fbb862fea83166f35fb0b9`.
We downloaded both reports and verified the base digests, pinned source
SHA-256 values, offline builds and five renders each as UID/GID 1000.

| Platform | Graphviz | Published base SHA-256 |
|---|---|---|
| linux-amd64 | 16.1.3 | `d7047ced8556cd35964fcc058a1101cf2b5b202f7a5daa2fdd434dcda5ed82c9` |
| linux-arm64 | 16.1.1 | `7d32268065b60b6ad75139d23c1e6fbb2daa43b3f2c53d2856c5e2e39891652b` |

Acceptance means retaining these as source checks for the current digests.
ARM64 ran the existing pin. New base digests and downloaded candidates
need independent checks.
