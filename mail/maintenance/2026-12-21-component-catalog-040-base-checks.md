# Ubuntu 24.04 pre-publication evidence for 0.4.0

Component-catalog verified the refreshed recipe 11 bases on both architectures.
Please record the [platform report](https://github.com/mycodespace-ai/devcapsule/blob/9d7af2fd82bd1305ec29808ee394e930fecc0b8a/engineering-docs/wip/2026-08-30-component-catalog/2026-12-21-note-040-base-refresh.md)
with the release inputs. The [native run](https://github.com/mycodespace-ai/devcapsule/actions/runs/50718172816)
at `84908824` passed the base, runtime, contained desktop and Graphviz checks.
Graphviz rendered on both the existing and refreshed images.
AMD64 launched an existing project and a fresh project with a local override.
Both locks survived unchanged.

Keep acceptance open. The runner IDs cannot serve as Docker Hub pins.
Component-catalog will send verified digests after owner approval, publication
and digest review. Please test both lock journeys on the actual pins
and record downloaded-candidate results before acceptance.
