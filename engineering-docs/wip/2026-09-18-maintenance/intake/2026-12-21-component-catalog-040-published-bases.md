# Verified Docker Hub digests for DevCapsule 0.4.0

Component-catalog published both owner-approved Ubuntu 24.04 recipe 11 bases
from `849088248daa6cc9a24a30d623f3c359fc54a874`.
Please record the [native evidence and verified publication](https://github.com/mycodespace-ai/devcapsule/blob/ba58714c67397b8183f741421a3ec9f0399881df/engineering-docs/wip/2026-08-30-component-catalog/2026-12-21-note-040-base-refresh.md#docker-hub-publication)
in the release inputs. These replace the provisional build IDs in the preflight report.

- AMD64 `docker.io/mycodespaceai/devcapsule-base@sha256:be0337ebf88cad8be2bda1e5219547da8182c82067134c217c4d60f69a2799b1`
- ARM64 `docker.io/mycodespaceai/devcapsule-base@sha256:97fa04e301db0213d08937cc4c293e824355e0293907e5c8473c0fb372308142`

Both native builds passed the runtime, desktop and Graphviz checks.
Docker Hub manifests, configurations, layers and platform labels matched after pull.
AMD64 also opened Eclipse and Chromium using a local override of the pulled image.
The catalog still recommends the previous pins. Keep acceptance open until digest
review, then test downloaded candidates with fresh and existing locks.
