# Default pins and dogfood transition for 0.4.0

The owner selected both December 21 registry digests for new projects.
[PR #127](https://github.com/mycodespace-ai/devcapsule/pull/127)
follows the publication merge `4a17988c`. Please confirm its merge before
selecting the 0.4.0 inputs. The [dogfood report](https://github.com/mycodespace-ai/devcapsule/blob/3a4ee03d28de909c23a02abd591d51f8b9feb603/engineering-docs/wip/2026-08-30-component-catalog/2026-12-21-note-040-base-refresh.md#default-pins-and-dogfood)
records validation and the self-hosting exception.

The Linux AMD64 project lock requires a launcher that recognizes the new base.
RC9 rejects its mandatory Docker CLI. Keep RC9 with the earlier checkout for recovery.
The tested development launcher opened PyCharm to the agreement, validated
the new lock inside the child, ran the shared tools, contacted Docker and
compiled the project sources. Check the transition again with the downloaded
candidate, including a working earlier lock, the new defaults and a renewed
base authorization when needed. Do not treat the ARM64 base checks as
validation of the full ARM64 dogfood agent combination.
