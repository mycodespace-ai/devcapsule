# DevCapsule 0.3.1 — Release Work

Updated 2026-12-17. RC10 preflight passed. The owner must merge the release into main before tagging. [RC9](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc9) remains the published candidate.
Driver: **maintenance**. Product owner: Costin Cozianu.

[Changelog since 0.3.0](changelog.md) ·
[Bug table](bugs.md) ·
[Scope and cut decision](../../wip/2026-09-18-maintenance/2026-11-07-decision-release-0-3-1-scope-and-cut.md) ·
[Runbook](../../implementation-notes/devcapsule/2026-09-01-release-and-validation-process.md) ·
[0.3.0 release work](../v0.3.0/README.md)

Update this file as decisions and evidence arrive. Chat highlights changes
and questions; the bug records remain authoritative for individual status,
ownership and technical evidence; the maintenance status file links here
for resumption.

## RC10 preflight — 2026-12-17

The intended tag `v0.3.1-rc10` belongs on `c73bc3bdc39d29e37b0077dbdf0b920d1caec6de`,
the merge of [#119](https://github.com/mycodespace-ai/devcapsule/pull/119).
[#118](https://github.com/mycodespace-ai/devcapsule/pull/118) refreshed
this repository's setup and offered GitHub CLI. The owner tried the agent
updates from #119 in this checkout and authenticated gh. That session kept
the developer's personal PyCharm 2026.2.4 selection.

- Clean source, `nox -s tests` — 4194 passed, 783 deselected, 1 xfailed, 1 xpassed in 115.54s.
- Clean source, `nox -s integration` — 749 passed, 10 skipped in 257.59s.
  See the [Docker record](test-runs.json) and the [merged checkout check](../../bugs/devcapsule/2026-11-13-repository-project-configuration-predates-0.3.md).
- Propagate the release tip including this evidence through
  `4PR-14-release-0.3.1`. Verify both commits on main before tagging
  the tested source. Keep main's development version at `0.3.2.dev0`.

## Remaining before final 0.3.1 — 2026-12-17

This list updates the December 5 table. The Graphviz row is
done: PR #56 merged into the release and has shipped since `v0.3.1-rc4`.

| Work | Current evidence / next action |
|---|---|
| [Repository project configuration](../../bugs/devcapsule/2026-11-13-repository-project-configuration-predates-0.3.md) | The merged checkout passed local validation with `embedded-40`. Verify the downloaded RC10 launcher and hosted tests before closing. |
| [Locked Ubuntu packages](../../bugs/devcapsule/2026-12-14-ubuntu-archive-downloads-return-404.md) | Acquire Eclipse with an empty cache and an existing project lock on downloaded RC10. Confirm the lock stays unchanged. |
| Two release rulings | Published Mac/ARM executable scope; and compatibility-feed hosting ([two-part decision](../../wip/2026-09-18-maintenance/2026-12-09-decision-components-promise-and-published-information.md) merged to `main` in #100: 0.3.1 ships without waiting for the live feed, and its notes say so). |
| Candidate acceptance and bug verification | The owner verified `v0.3.1-rc7` on the rootless host, closing both December 7 records. Downloaded `v0.3.1-rc8` (`827e53e4…`) passed five real-life `project wrap` and nested Git submodule journeys on live rootless Docker (`test-runs.json`). Run at least one named `tests/e2e/` suite on the accepted candidate bytes with checksum and selection rationale in `test-runs.json` (*Release Policy* rule 10). |
| Wrapped projects and nested Git submodules | **Verified on `v0.3.1-rc8`:** [PR #103](https://github.com/mycodespace-ai/devcapsule/pull/103) and [PR #104](https://github.com/mycodespace-ai/devcapsule/pull/104) (reviewed in [PR #105](https://github.com/mycodespace-ai/devcapsule/pull/105)) shipped in `v0.3.1-rc8` (`4a52d1b6`, `D-0018`) and reached `main` via [PR #107](https://github.com/mycodespace-ai/devcapsule/pull/107) (`57b127ee`). Downloaded `v0.3.1-rc8` verified native submodule layout, recursive clone and reruns (`L1 -> L2 -> L3 -> L4`), two-bind `L3` live capsule launch with ancestor isolation, nested `L4` commits and new `L5` submodule across relaunch, untrusted-alternates refusal, interactive PTY raw-gitlink repair, and anonymous HTTPS recursive clone of `v0.3.1-rc8` (`website` at `eb253238…`). |
| `project config` grammar as data | Owner direction of December 8. Slices 1, 2 ([PR #92](https://github.com/mycodespace-ai/devcapsule/pull/92), `3329b410`, reviewed in #93 and #95) and 3 ([PR #96](https://github.com/mycodespace-ai/devcapsule/pull/96), `8c4b295c`, reviewed in #97) are merged in `release-0.3.1` and propagated to `main` in #99. The owner's ruling remains open on the listed behavior changes (refusing repeated options, `authorize ACCESS none --recommended`, one-row-per-use advanced help, and `--unverified` after `require|offer|drop env`). |
| `workflow brief` on a release branch | Filed December 5 and targeted at 0.3.1 by the owner; `workflow-improvements` owns it and has not rated it. |
| Release-dependent test fixtures | Confirmed minor. The owner can keep this in the cycle or retarget it. It does not gate the candidate. |
| Component acceptance | Check freshness before final acceptance. The development checkout review below covers the previous Antigravity hold. ARM validation and the remaining component decisions are open. The RC9 source includes gcloud and gh in `embedded-39`. The [selectable Java provider](../../work-orders/2026-12-14-java-component.md) is still pending. Testing the base JDK does not verify provider selection. |
| Documentation and publication | Write `notes.md` with the rendered E2E section, promote the documented version and `docs-0.3.1`, validate documentation, obtain final acceptance, publish/verify final assets, and perform the website candidate/production handoff. |

On December 14 the owner moved [local Nox build optimization](bugs.md#moved-to-the-first-release-after-031)
to the first release after 0.3.1. The full local build remains required.

On December 14 the owner [retired the submodule path issue](../../bugs/devcapsule/2026-12-14-submodule-changes-project-path.md).
Keep the automatic `/workspace` symlink. Tools may treat the physical path
as a new project.

[Nineteen records](bugs.md) target 0.3.1. Thirteen are closed and one is
retired. Two issues are confirmed and three fixes await verification, including the blocking checkout refresh.
The [nested-user fix](../../bugs/devcapsule/2026-12-09-nested-user-variable-stays-in-the-session-environment.md)
needs a fresh rootless session on downloaded RC10. Check the user IDs,
the child environment and the local build without overrides.

## Development checkout refresh — 2026-12-16

The Linux amd64 catalog `embedded-40` keeps existing pins available.
The shared lock changes three agent pins. PyCharm is a personal selection.
The base, shared capabilities, acquisition decisions and ARM versions stay
as they were. RC9 remains published with its original catalog.

| Component and stable source checked December 16 | Previous | Candidate | Disposition |
|---|---|---|---|
| [Codex](https://registry.npmjs.org/@openai%2Fcodex) | 0.172.0 | 0.178.0 | Both npm tarballs verified against registry integrity. In the shared lock. |
| [Claude Code](https://downloads.claude.ai/claude-code-releases/latest) | 2.1.332 | 2.1.348 | Verified the Linux binary against Anthropic's manifest. In the shared lock. |
| [Antigravity CLI](https://antigravity-cli-auto-updater-974169037036.us-central1.run.app/manifests/linux_amd64.json) | 1.5.20 | 1.5.32 | Verified Google's SHA-512. In the shared lock. The old 1.5.3 fixture hold was overtaken by PR #79. The refusal checks now use the captured lock. |
| [PyCharm](https://data.services.jetbrains.com/products/releases?code=PY&latest=true&type=release) | 2026.3.0.2 | 2026.3.1 | Verified JetBrains' archive checksum. For new IDE selections. |
| [GitHub CLI](https://github.com/cli/cli/releases/latest) | 2.107.0 | 2.107.0 | Current. Keep the optional provider. |

Two runs of the candidate PEX in an isolated checkout reached the PyCharm
2026.3.1 agreement window and HTTP 200 on the contained desktop. The three
agent CLIs and gh reported the expected versions and handled help commands.
Checked the initial agent settings and four state markers across containers.
An immediate forced stop left a PyCharm profile lock. After confirming the
container was gone, the test moved the stale lock aside. Closing the
agreement window instead allowed the next launch without manual cleanup.
The owner still needs to exercise the editor and signed-in tools with
existing state. These checks make no claim about model access.

The other component feeds were checked on the same date. VSCodium
`1.143.17232` and Xfce Terminal `1.1.3` have no newer channel candidate.
PostgreSQL client 16 follows the base's supported major. The remaining
updates need separate validation before the release decision. They are
outside this checkout's setup and remain open for the all-component review.

| Remaining component | Current | Candidate |
|---|---|---|
| VS Code | 1.148.0 | 1.151.0 |
| IntelliJ IDEA | 2026.3.0.1 | 2026.3.1 |
| Rider | 2026.3.0.2 | 2026.3.1 |
| Eclipse | 2026-09-R | 2026-12-R |
| Playwright | 1.65.2 | 1.66.0 |
| .NET SDK | 11.0.100 | 11.0.101 |
| Google Cloud CLI | 595.0.0 | 596.0.0 |
| Graphviz | 16.1.2 | 16.1.3 |

Recheck feeds at acceptance and record a follow-up bug for any update
deferred to the next release.

## RC9 published — 2026-12-16

[PR #117](https://github.com/mycodespace-ai/devcapsule/pull/117) merged at `3fc33541`. This brought the tested source
`7093544f8715db090d741b8a59c298eac953a21b` and the Docker record at `44f548b1`
onto main. The release protocol verified ancestry without an exception.

[Publication run 49759511955, attempt 2](https://github.com/mycodespace-ai/devcapsule/actions/runs/49759511955/attempts/2) passed. Hosted packaging integration
reported 737 passed, 19 skipped, 3 deselected in 296.22s. The downloaded [v0.3.1-rc9](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc9) PEX identifies
itself as `0.3.1rc9` at that source. Its SHA-256 is
`af13bd18854d24149e758b1b5396312659dde6ab489d0197f2031d15d0cf8e6c`. The checksum and complete
manifest, including frozen inputs, verified.

The downloaded executable passed the help checks and wrapped three local Git
checkouts with Java and Eclipse. All three staged pins matched their original
commits. Local edits survived. Both host grants were present and the reason
was attached only to the browser. This checked registration. Cold Eclipse
acquisition and a fresh rootless launch remain open for acceptance.

## RC9 publication attempt 1 — 2026-12-16

[Run 49759511955, attempt 1](https://github.com/mycodespace-ai/devcapsule/actions/runs/49759511955/attempts/1)
verified the tag, source tests and type checks. During packaging, Science
exhausted its download retries with `httpx.ReadTimeout` while building
the Linux x86-64 executable for CPython 3.12.14. Packaging integration
did not start and no assets were staged. The recovery procedure for
unchanged inputs calls for rerunning the failed job on the existing tag.

### Which download timed out

The final traceback identifies a GET for the native build helper,
[scie-jump-gnu-linux-x86_64](https://github.com/a-scie/jump/releases/latest/download/scie-jump-gnu-linux-x86_64).
This is the reconstructed starting URL. The log does not establish which
HTTP hop timed out or the release version behind `latest` at that moment.

In Science 0.19.0, `commands/build.py:42` calls `a_scie.jump()` without
a version. The native helper uses `latest/download` even though PEX pins
the jump binary it embeds separately. The URL's SHA-256 matches the local
Science download cache key `5ad3c05027ad…`. The last failure at
`fetcher.py:383` was opening the binary stream after the checksum request.
Science prints the URL on standard output. PEX 2.97.1 directs that stream
to `os.devnull` in `pex/scie/science.py:765` and reports standard error.
Future diagnostics should preserve the original public URL on failure
and omit credentials and signed redirect query strings.

## RC9 preflight — 2026-12-15

The release includes [#108](https://github.com/mycodespace-ai/devcapsule/pull/108)
for launcher and base image compatibility, [#110](https://github.com/mycodespace-ai/devcapsule/pull/110)
and [#115](https://github.com/mycodespace-ai/devcapsule/pull/115) for Google Cloud
and GitHub CLIs, [#116](https://github.com/mycodespace-ai/devcapsule/pull/116)
for Ubuntu downloads and early diagnostics, and
[#111](https://github.com/mycodespace-ai/devcapsule/pull/111) for multiple
wrap sources and CLI grammar checks. The release also includes the workspace
alias and nested-user environment fixes.

The [integration record](test-runs.json) includes the three failures on
`7ea85c2c` and the corrected run on `7093544f` (749 passed, 10 skipped in 247.86s).
The all-components probe now uses the identity that the launcher gave Docker.
The standalone CLI tests default to the checked artifact cache. The changes
leave the capsule's private state permissions intact. The website submodule
is clean at `eb253238` locally and on GitHub.

[PR #117](https://github.com/mycodespace-ai/devcapsule/pull/117) merged at
`3fc33541`. This brought the tested revision and integration record onto
main. The annotated tag `v0.3.1-rc9` points to `7093544f`.

## RC8 published — 2026-12-13

[PR #107](https://github.com/mycodespace-ai/devcapsule/pull/107) (`4PR-12-release-0.3.1`, reconciled at `a068a0c0`) merged into `main` at `57b127ee`, preserving `0.3.2.dev0` and verifying GitHub's `website` submodule link on `main`. `scripts/release-protocol.py v0.3.1-rc8` passed on a checkout of the tag (`mainline`, `0` unintegrated commits, `0.3.1rc8`). Tag `v0.3.1-rc8` points to `4a52d1b661d94034b0cd35539c0610d037c4737e`.

- [Publication run 49143483296](https://github.com/mycodespace-ai/devcapsule/actions/runs/49143483296) succeeded in `10m19s` (`3,853` hosted unit passes; `637 passed, 18 skipped, 1 deselected` hosted packaging integration passes) and published [prerelease `v0.3.1-rc8`](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc8).
- Downloaded `devcapsule.pex` into `/home/devcapsule/.cache/devcapsule-releases/v0.3.1-rc8`, SHA-256 `827e53e40ad9701bf110ffa2a419d10969bf53c13908c401afb8be31b576e1c9`: checksum file, manifest, and `version --json` (`0.3.1rc8` / `v0.3.1-rc8` / `4a52d1b6`) agree.
- Verified five real-life `project wrap` and nested Git submodule journeys on the downloaded `v0.3.1-rc8` executable against isolated `DEVCAPSULE_CONFIG_HOME`, real PTYs, live rootless Docker `29.9.3`, and public GitHub HTTPS (recorded in [test-runs.json](test-runs.json)): (1) `project wrap` native Gitfile layout (`D-0018`), clean foreign tree, recursive collaborator clone (`L1 -> L2 -> L3 -> L4`), clean and dirty `wrap` reruns, and live `L1` capsule launch; (2) live capsule launch at absorbed intermediate submodule `L1/L2/L3` with two host-translated binds (`L3` tree and `.git/modules/L2/modules/alt-L3`), verified ancestor isolation, scoped web console `/api/project/tree`, `project info` / `config show`, nested `L4` commit and new `L5` submodule surviving relaunch, and clean host Git status with unchanged parent pins; (3) refusal of external `objects/info/alternates` before Docker (`exit 2`); (4) interactive PTY raw-gitlink repair writing `.gitmodules` without touching the index or pin and staying quiet on repeat launch; (5) anonymous credential-free HTTPS `git clone --recurse-submodules` of `v0.3.1-rc8` populating `website` at `eb25323894966a240c2d4391bfb0be1cffc5bccc`.

## RC8 preflight — 2026-12-13

Since `v0.3.1-rc7` (`702dc6a2`), five pull requests merged into `release-0.3.1`:
- [PR #92](https://github.com/mycodespace-ai/devcapsule/pull/92) (`3329b410`, reviewed in [PR #93](https://github.com/mycodespace-ai/devcapsule/pull/93) and [PR #95](https://github.com/mycodespace-ai/devcapsule/pull/95)) and [PR #96](https://github.com/mycodespace-ai/devcapsule/pull/96) (`8c4b295c`, reviewed in [PR #97](https://github.com/mycodespace-ai/devcapsule/pull/97)): parse all ordinary and advanced `project config` commands from typed grammar values (`CONFIG` and `ADVANCED`) and compute help and the syntax diagram from them.
- [PR #98](https://github.com/mycodespace-ai/devcapsule/pull/98) (`93ee6c1c`, propagated to `main` via [PR #99](https://github.com/mycodespace-ai/devcapsule/pull/99) at `b8cf1e24`): records the railroad-diagram documentation idea.
- [PR #103](https://github.com/mycodespace-ai/devcapsule/pull/103) and [PR #104](https://github.com/mycodespace-ai/devcapsule/pull/104) (`4a52d1b661d94034b0cd35539c0610d037c4737e`, reviewed in [PR #105](https://github.com/mycodespace-ai/devcapsule/pull/105)): preserve Git's native submodule layout in `project wrap` (`D-0018`), mount verified nested Git directories when launching a capsule at an absorbed submodule, offer interactive raw-gitlink migration during `project run`, and restore the public `.gitmodules` mapping for `website` at `eb25323894966a240c2d4391bfb0be1cffc5bccc`.

**Pre-candidate verification.** On release commit `4a52d1b661d94034b0cd35539c0610d037c4737e`, `git submodule status` is clean at `eb253238…`, GitHub's contents API resolves `website` as `type: submodule` pointing to `devcapsule-website` at `eb253238…`, and `nox -s integration` passed (`638 passed, 18 skipped in 202.25s`), including live Docker `test_all_supported_components_instantiate_live_capsule`, `test_wrap.py` (26), and `test_nested_git.py` (38), recorded in [test-runs.json](test-runs.json). Full `nox -s build` on the preflight tree passed (`3,853 passed, 680 deselected, 1 xfailed, 1 xpassed`, `mypy` clean over 401 source files and 9 web console files, 0 convention breaches, 250 documentation contract pages, web console `511 passed`). Merging into `origin/main` (`74f17355`) has mechanical conflicts only (`test_ci_workflow.py`, `review-partner-loop.md`, and `maintenance/CURRENT-STATUS.md`). Once `4PR-12-release-0.3.1` merges into `main`, tag `4a52d1b661d94034b0cd35539c0610d037c4737e` as `v0.3.1-rc8` and verify `project wrap` and nested Git submodules in real life on the downloaded `v0.3.1-rc8` executable.

## RC7 published — 2026-12-08

[PR #91](https://github.com/mycodespace-ai/devcapsule/pull/91) (`4PR-10-release-0.3.1`) merged into `main` at `906f0123`. `scripts/release-protocol.py v0.3.1-rc7` passed on a checkout of the tag: method `mainline`, no unintegrated commits, version `0.3.1rc7`. The tag `v0.3.1-rc7` is on `702dc6a2d0eef6e7f91c3cb4c47a616182e68a73`.

- [Publication run 48046509197](https://github.com/mycodespace-ai/devcapsule/actions/runs/48046509197) succeeded: 3,604 hosted unit passes; `652 passed, 17 skipped, 1 deselected` hosted packaging integration. It published [prerelease `v0.3.1-rc7`](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc7).
- Downloaded `devcapsule.pex`, SHA-256 `f029abab96d9a36f3438c207e48864a3347531b16c1bacdd3c60eb25c3010b2c`: checksum file, manifest and `version --json` (`0.3.1rc7` / `v0.3.1-rc7` / `702dc6a2`) agree.
- Not verified on these bytes: a launch on a rootless host, with the terminal and with PyCharm. That is the owner's acceptance test of this candidate.

## RC7 preflight — 2026-12-08

Since `v0.3.1-rc6` (`12ed099c`), two pull requests merged into `release-0.3.1`: [PR #88](https://github.com/mycodespace-ai/devcapsule/pull/88), records only, and [PR #89](https://github.com/mycodespace-ai/devcapsule/pull/89) (`702dc6a2d0eef6e7f91c3cb4c47a616182e68a73`, reviewed in [PR #90](https://github.com/mycodespace-ai/devcapsule/pull/90)). PR #89 fixes two bugs: [the capsule's session as root under rootless Docker](../../bugs/devcapsule/2026-12-07-rootless-docker-capsule-root-breaks-claude-code-default.md) and [the terminal surface using PyCharm's state and lock](../../bugs/devcapsule/2026-12-07-terminal-surface-uses-pycharm-state-and-lock.md).

**Pre-candidate verification.** On release commit `702dc6a2d0eef6e7f91c3cb4c47a616182e68a73`, `nox -s integration` passed (`644 passed, 26 skipped in 208.62s`), the tests marked `docker` included, recorded in [test-runs.json](test-runs.json). No integration test enters the nested user namespace. The throwaway copy `4PR-10-release-0.3.1` merges into `main` (`93a05cbe`) without conflict. Once the owner merges it, tag `702dc6a2d0eef6e7f91c3cb4c47a616182e68a73` as `v0.3.1-rc7`.

## RC6 preflight — 2026-12-03

Since `v0.3.1-rc5` (`b0eeb374`), [PR #84](https://github.com/mycodespace-ai/devcapsule/pull/84) (`12ed099cc02d45fcd895252ef28b24d523d5917f`, reviewed in [PR #85](https://github.com/mycodespace-ai/devcapsule/pull/85) and [PR #86](https://github.com/mycodespace-ai/devcapsule/pull/86)) merged into `release-0.3.1`, reorganizing `devcapsule project config` into eleven purpose-grouped commands (`show --choices`, `forget`, `add` / `remove`, and `--required` / `--offered` / `--recommended` scope flags) with a rendered syntax diagram in `docs/reference/project-config-syntax.svg` (alongside the post-RC5 [Debian base and package-channel idea](../../pile-of-ideas/2026-12-02-debian-base-and-redistributed-package-channel.md) at `b62ffdeb`).

**Pre-candidate verification.** On release commit `12ed099cc02d45fcd895252ef28b24d523d5917f`, `nox -s integration` passed (`644 passed, 26 skipped in 249.00s`), including `test_project_config_cli.py`, `test_config_syntax_diagram_script.py`, and live Docker `test_all_supported_components_instantiate_live_capsule` (recorded in [test-runs.json](test-runs.json)). [PR #87](https://github.com/mycodespace-ai/devcapsule/pull/87) (`4PR-9-release-0.3.1`) merged cleanly into `main` at `93a05cbe` without reconciliation commits while preserving `main`'s `0.3.2.dev0` version. The candidate history below records `v0.3.1-rc6` publication.

## RC5 preflight — 2026-12-01

Since `v0.3.1-rc4` (`b32ab2fa`), three pull requests merged into `release-0.3.1`:
- [PR #79](https://github.com/mycodespace-ai/devcapsule/pull/79) (`c226c47d`): refreshes Antigravity CLI to `1.5.20` on `linux-amd64` (`embedded-37`).
- [PR #80](https://github.com/mycodespace-ai/devcapsule/pull/80) (`4e837df4`, reviewed in [PR #81](https://github.com/mycodespace-ai/devcapsule/pull/81)): adds `devcapsule project init --profile static-web` and `project init` slot value queries (`help`, `list`, `?`).
- [PR #82](https://github.com/mycodespace-ai/devcapsule/pull/82) (`b0eeb374a2aadbe3deb0e2fecc6059614d1a31ea`): sends `User-Agent: DevCapsule-artifact-acquisition` in `acquire_artifact`, fixing `HTTP Error 403: Forbidden` on clean-cache Ubuntu archive `.deb` downloads (`xfce4-terminal`, `graphviz`; see [bug record](../../bugs/devcapsule/2026-12-01-ubuntu-archive-downloads-return-403.md)).

**Pre-candidate verification.** On release commit `b0eeb374a2aadbe3deb0e2fecc6059614d1a31ea`, `nox -s integration` passed (`471 passed, 19 skipped in 144.54s`), including `test_all_supported_components_instantiate_live_capsule` (live Docker Xfce Terminal, Graphviz `16.1.1`, Antigravity CLI `1.5.20`, .NET SDK `11.0.100`, and Playwright; recorded in [test-runs.json](test-runs.json)). [PR #83](https://github.com/mycodespace-ai/devcapsule/pull/83) (`4PR-8-release-0.3.1`) merged cleanly into `main` at `6377f785` without reconciliation commits while preserving `main`'s `0.3.2.dev0` version. The candidate history below records `v0.3.1-rc5` publication.

## RC4 preflight — 2026-11-27

**Pre-publication verification.** PR #78 merged into `release-0.3.1` at `b32ab2fad7e56717143c980c05016ccadf66d9c5`. The full build and 460 integration tests passed on that revision, including the live Docker test. Thirteen integration tests skipped. [PR #77](https://github.com/mycodespace-ai/devcapsule/pull/77) carries the candidate and its evidence into main. The owner merged #77 at `86008370`. The candidate history below records publication.

**Initial preflight.** The build at `17f31669` passed, including the documentation contract. Integration had one failure in the live all-components test. Correcting its IDE consent exposed an incompatible symbolic link in the official .NET SDK archive. Component-catalog received the fixture patch and evidence. See the [bug](../../bugs/devcapsule/2026-11-27-dotnet-sdk-archive-blocks-rc4.md) and [test-run record](test-runs.json).

Release source through `19e677c7` includes the recording kit and CLI changes (#50–52, #55), Graphviz and recursive Docker-group correction (#56–57), Xfce Terminal (#62), the Snap Docker guide and project configuration refresh (#69–70), updated website pointer (#73), amd64 catalog upgrades (#74) and host key selection for the SSH proxy (#75). The open host IDE PR #65 is outside this source.

RC4 requires integration on main and a Docker integration run on the candidate revision. The remote main at preflight is `f47c1627`. Release-to-main integration has conflicts in the root README, workstream list, index, maintenance status, release overview and changelog. On November 27 the owner authorized the reconciliation commit on the temporary RC4 PR branch. The conflicts were resolved on the PR copy before #77 merged.

## RC3 preflight and remaining work — 2026-11-17

Tag `v0.3.1-rc3` points at release commit
`918f9fc7239526109c639d40bab2bd8d51d0461a`. The owner merged
[PR #49](https://github.com/mycodespace-ai/devcapsule/pull/49) into main at
`0baf70bd6d02365b594cd73501c2ad338de9a50b`. Before the tag push, verified
release ancestry in main and the candidate gate (`mainline`, no unintegrated
commits). Main retains version `0.3.2.dev0`, its docs manifest and all three
main-only documents. The owner authorized the preservation commit on the
PR copy. The release stays at `0.3.1`; main was not merged into it.

The preflight correction merged through #48. After presentations #43 merged,
local integration passed with 158 passed and 13 skipped. Main PR #49's final
hosted checks all passed. The local build still has two inherited gid-0 unit
failures; those were disclosed, not waived. Syntax, types, conventions,
smoke, PEX, documentation contract and web console checks passed separately.

The [candidate workflow](https://github.com/mycodespace-ai/devcapsule/actions/runs/44004959133)
passed on attempt 2. The public prerelease assets were downloaded; checksum,
manifest and executable identity all match the tag. Candidate E2E acceptance
and the final release remain outstanding.

### Remaining before final 0.3.1

| Work | Current evidence / next action |
|---|---|
| Graphviz component, owner-added to 0.3.1 | PR #56 adds pinned Graphviz 16.1.1 under `/opt/graphviz` on amd64 and arm64. Native offline builds and unprivileged rendering pass on both platforms (Actions `44207529778`); the release merge is recorded at `5c222388`. See maintenance's Graphviz implementation record. |
| Presentations authoring delivery | **Done:** [PR #43](https://github.com/mycodespace-ai/devcapsule/pull/43) merged at `c8b56a07` with hosted checks green; included in release `918f9fc7` and the main propagation PR. |
| One blocking bug: this repository's project configuration | Host-side `project init --regenerate` and `config check`, then commit the refreshed manifest/lock before final. The capsule cannot perform the supported host-only write. |
| All-component freshness review | The owner's November 17 decision extends the review from three agent CLIs to every existing component, for this release too. Record upgraded with evidence, no update needed with reason, or a deferred-update bug targeted at the next release. The old Antigravity hold remains unresolved; the November 9 agent table is not the full sweep. |
| Two release rulings | Published Mac/ARM executable scope; and compatibility-feed hosting. The configured website URL returned HTTP 404 again on November 17. Cache/built-in fallback works by contract, but it does not supply a live feed. Development draft binaries do not settle release scope. |
| Candidate acceptance and bug verification | Resolve the outstanding validation findings; test downloaded candidate bytes, including at least one actual E2E with checksum and selection rationale in `test-runs.json`. Verify the fixed Files-page video behavior in Chrome on a shipped executable before closing that record. Earlier local PEX/feature tests do not substitute for candidate acceptance. |
| Two remaining test-work records | Release-dependent fixtures is confirmed/minor and explicitly not a candidate gate; its target needs reconciliation with the cut's exclusion. Markdown-only gate routing is fixing/major: hosted route/guard merged via #25, local routing and docs-scan debt remain. Do not claim either closed. |
| Documentation and publication | Write `notes.md` with the rendered E2E section, promote the documented version and `docs-0.3.1`, validate documentation, obtain final acceptance, publish/verify final assets, and perform the website candidate/production handoff. |

**Bug tally:** nine records target 0.3.1: five closed and four unresolved
(one confirmed/blocking, one fixing/major, one confirmed/minor, one
fixed/untriaged awaiting verification). The table in [bugs.md](bugs.md)
contains all nine. Feature PRs, scope decisions and publication tasks are
additional work, not extra bugs.

**Not 0.3.1 blockers:** the full upgrade experience is committed to the first
release after 0.3.1, whether 0.3.2 or 0.4.0. Sample-project release-gate work
is accepted, but its first enforcing release and criteria remain undecided.
The completed intake questionnaire does not create 18 new 0.3.1 tasks.

## Headline

DevCapsule runs on an Apple Silicon Mac, built from source, with capsules
native on `linux-arm64` on a published arm64 base; and `project wrap`
brings someone else's repository into a project.

## Scope And Owner Decisions

- **Cut now**, decided 2026-11-07 by the owner in the maintenance session:
  a minor release of what `main` carries. The release branch starts at
  `31e8fec71f2901f5e2e9893d35a6481215471ba9`, the merge of PR #7; version
  0.3.1 at `bf833849`, the branch's first commit, by `nox -s bump -- 0.3.1`.
  `main` reopens at `0.3.2.dev0` by a pull request at the cut.
- **In scope:** everything under *What `main` Carried At The Cut*. The
  remaining wrapped-projects slices stay on `main`'s side unless the owner
  directs a slice into the release during the cycle, as in 0.3.0.
- **Rulings the owner is asked for before candidate 0:**
  1. *Executables for the Mac.* The candidate workflow builds and publishes
     the Linux x86-64 executable alone. The macOS guide says so and tells a
     Mac user to build three executables from a published commit. PR #338
     left to the owner whether a macOS executable, an arm64 executable or
     both are published. Publishing either is a change to
     `.github/workflows/release-pex.yml` and to the final-tag checks, a
     slice of the cycle if ruled in; otherwise 0.3.1 ships the Mac as the
     guide describes it, experimental and built from source.
  2. *The compatibility feed's home.* The launcher reads
     `https://devcapsule.mycodespace.ai/status/compatibility-v1.json` since
     PR #3, and the path does not exist. The maintenance status of
     2026-11-05 names two ways and asks for the ruling before the first
     0.3.1 candidate. Until one exists a 0.3.1 launcher falls back to its
     cache, then to its built-in snapshot, on every check, and starts
     regardless.
  3. *Eclipse on amd64.* Found by PR #338 and confirmed at the cut: the two
     libsoup package URLs in the amd64 Eclipse closure return 404 since
     Ubuntu replaced the build, so Eclipse cannot be acquired from scratch
     on amd64. The bug record is in the table; the owner ruled the repin
     the cycle's first slice on 2026-11-07, and it is done on the release
     branch, so candidate 1 carries it.
- **Out of 0.3.1 unless the owner pulls them in:** the 0.3.1 preparation
  queue of 2026-10-31 in the maintenance status: release-independent test
  fixtures; parts A and B of the October 25 documentation order; C17, the
  generic project-operation instructions, with `workflow-improvements`; the
  nine September 28 documentation proposals, item by item; image and cache
  cleanup. The seventeen tests expected to fail inside a capsule, their
  repair queued on 2026-11-04 and diagnosed on 2026-11-06, are test work on
  `main`, not release work.
- **Stopping points where the owner is consulted:** before each candidate
  tag; before the final tag.
- Routine release-fix propagation to `main` follows the runbook's *Release
  Fixes And Main* under the owner's standing direction of 2026-09-22.

## Found At The Cut

- **Three integration tests failed on `main` since PR #3.** `scripts/build-pex.sh`
  embeds the compatibility snapshot from `component-status/policy-v1.json`
  and refuses to build without it; the fixture repository of
  `test_clean_revision_build_and_tag_derived_version` copied everything
  but the policy. The integration tests left the build gate in PR #2 and
  the candidate workflow, which runs them on the hosted runner, had not
  run since, so nobody saw it: candidate 0 would have failed its gate. The
  first integration run of the cycle, rule 9's, found it; fixed on the
  release branch at `7570b14e`, and the test moved at `3aa21dc0` to a
  module of its own, `test_build_pex.py`, when the conventions gate refused
  the change to a legacy file; test-only changes that reach `main` with
  the pre-candidate merge (*Release Fixes And Main*, ancestry).
- **Eclipse cannot be acquired from scratch on amd64**, the bug record in
  the table, confirmed against the archive; repinned on the release branch
  the same day as the cycle's first slice.

## What `main` Carried At The Cut

Integrated between `v0.3.0` (final 2026-10-31, source `475427da`) and the
cut commit, by the merges on `main`'s first parent:

- The macOS launcher and `linux-arm64` capsules (#338, #340, from the
  `macos-launcher` and `linux-arm64` workstreams): the host's differences
  as properties of `HostOs`; one lock per capsule platform; `init`'s
  platform question and `--platform`; the arm64 base published as
  `mycodespaceai/devcapsule-base:linux-arm64-recipe-11-20261104` and
  pinned; the macOS guide.
- Wrapped projects, slice 1 (#333, reviewed by #334): `project wrap`, the
  `[sources."<path>"]` table of schema 2, the guidance files, the guide
  *Someone else's repository*.
- The compatibility feed read from the website's domain, with the
  command-line override, the cache in the cache home and the snapshot
  built into the launcher (#3).
- The repository's move to `mycodespace-ai/devcapsule` (#1), the website
  and samples decisions (#4, #5, #6): releases are published under the
  organization from this version on.
- Testing: the unit-test conventions and the gate (#335), coverage numbers
  in pull requests (#336), the base-consent test from constructed locks
  (#337), seventeen capsule-reading tests expected to fail (#341), the
  integration tests out of the build gate (#2), the isolation criterion,
  the integration and end-to-end definitions and Release Policy rules 9
  and 10 (#7). None of these changes the product.

## Agent Freshness Review

Owner direction of 2026-09-27, applied to every release: try to upgrade the
supported agent CLIs to their current generally available versions. The
vendor pointers were read at the cut on 2026-11-07 (`0.167.0`, `2.1.319`,
`1.5.3`) and rechecked on 2026-11-09 (`0.167.0`, `2.1.321`, `1.5.3`).

| Agent | Prior pin | Vendor current (2026-11-09) | Source consulted | Disposition |
|---|---|---|---|---|
| Codex | 0.166.0 | 0.167.0 | [OpenAI npm latest](https://registry.npmjs.org/@openai/codex/latest) | **adopted (`embedded-33`)**: `linux-amd64` and `linux-arm64` tarballs verified against npm SHA-512 SRI; offline npm materialization, `--version` (`codex-cli 0.167.0`), `--help`, and seeded `config.toml` smoke passed on `mycodespaceai/devcapsule-base:v0.3.0-base-20261031` |
| Claude Code | 2.1.314 | 2.1.321 | [Vendor latest channel](https://downloads.claude.ai/claude-code-releases/latest) | **adopted (`embedded-33`)**: `linux-x64` and `linux-arm64` binaries verified against `2.1.321/manifest.json` SHA-256 checksums; offline `--version` (`2.1.321 (Claude Code)`), `--help`, and seeded `settings.json` smoke passed on `mycodespaceai/devcapsule-base:v0.3.0-base-20261031` |
| Antigravity CLI | 1.4.12 | 1.5.3 | [Vendor Linux amd64 manifest](https://antigravity-cli-auto-updater-974169037036.us-central1.run.app/manifests/linux_amd64.json) | **held at `1.4.12` (pending owner ruling)**: `1.5.3` alters four literal `"1.4.12"` expectations in `1,396`-line legacy `tests/test_project_init.py` (tracked under [`2026-10-31-release-dependent-test-fixtures.md`](../../bugs/devcapsule/2026-10-31-release-dependent-test-fixtures.md)), which *Unit Tests* rule 5 requires refurbishing whole |

Every vendor is ahead of the pin. The attempt follows the 0.3.0 method on
a slice branch for a pull request into the release branch: artifacts
checked against the vendors' integrity values, laid out and started on the
pinned base, the matrix advanced with the old pins kept, the golden locks
regenerated, this repository's lock regenerated by the owner's command on
the host. Since 0.3.1 has two capsule platforms, the attempt covers the
`linux-arm64` pins as well. The pointers are rechecked before final
acceptance; a version that appears meanwhile gets an adopt-or-hold
decision here, never a silent replacement.

## Preparation And Publication

- Release branch `release-0.3.1` starts at the preparation baseline
  `31e8fec71f2901f5e2e9893d35a6481215471ba9`, `main` at the merge of PR
  #7, selected by the driver: nothing of maintenance was unmerged, and the
  owner's decision of the day is recorded beside the branch. Version 0.3.1
  at `bf833849`, the branch's first commit.
- [x] Cut, version, the content contract satisfied on the branch, the
  decision record, this overview, the bug table and the changelog, the
  registry row and the status file.
- [x] Full gate on the release branch at the cut, `nox -s build` on
  `c449342f` from the scratchpad worktree: distribution version 0.3.1,
  syntax, mypy clean over 323 files, 2825 unit tests passed, 41
  deselected, 14 xfailed, 7 xpassed, the conventions gate without a
  breach, the CLI smoke of every command's help, the local PEX built and
  smoked, the web console session mypy clean over 9 files with its tests
  passed, the content contract at 249 pages with devel reading 0.3.1:
  passed in four minutes.
- [x] Integration tests run before candidate 0 and recorded in
  [`test-runs.json`](test-runs.json) beside this file, Release Policy
  rule 9: `nox -s integration`, 26 passed and 1 skipped by design on
  `3aa21dc0`. The rule is new
  with PR #7 and the gate does not read the record yet; the record is kept
  by hand until the check exists. The first run found three of the
  eighteen failing on `main` since PR #3, see *Found at the cut*.
- [x] `main` reopened at `0.3.2.dev0` by PR #8, merged by the owner at `41289b9e`.
- [x] The release branch merged into `main` through the throwaway copy
  `4PR-1-release-0.3.1`, PR #9, merged by the owner at `f30903c3`;
  `v0.3.1-rc0` tagged on the release tip on the owner's word of
  2026-11-07; the three assets downloaded, checksum and version verified.
  See *Candidates*.
- [x] The cycle's slices through candidate 2, each merged to `main` before the
  next candidate tag; all three candidate-gating bug records closed on
  candidates. Slices 1 and 2 reached `main` through PR #14 (`8c5a4723`) and
  shipped in candidate 1 (`v0.3.1-rc1`, closing the Eclipse libsoup bug, PR #10,
  and adding the web console's Files page, PR #12 / PR #13). Slices 3 to 6 —
  whole-file legacy test retirement and 4-file refurbishment (PR #18 / PR #19,
  `b84b06e9`), launcher-delivered `devcapsule_webconsole` and source-or-opt-in
  self-hosting override (`D-0017`, PR #16 / PR #17, `f2bae5cb`), Codex npm
  abbreviated metadata (PR #20, `eb8ff8cf`), and Codex `0.167.0` + Claude Code
  `2.1.321` freshness (`embedded-33`, PR #21, `3ea05e68`) — reached `main`
  through PR #22 (`aabace3c`) and shipped in candidate 2 (`v0.3.1-rc2`, closing
  both the web-console delivery bug and the Codex npm cap bug).
- [ ] The gates before the final tag: the blocking record of 2026-11-10,
  [unit tests read the capsule's mounted launcher settings](../../bugs/devcapsule/2026-11-10-unit-tests-read-the-capsules-mounted-launcher-settings.md),
  closed; any slice from the remaining owner
  rulings; the documentation describing the accepted candidate; `notes.md` with
  the *End-to-end tests run* section, Release Policy rule 10;
  `release-docs.py promote 0.3.1` and `docs-0.3.1`; the acceptance record; the
  final tag; delivery verified.

## Candidates

### RC8 — published 2026-12-13

[RC8 prerelease](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc8) · [Publication workflow](https://github.com/mycodespace-ai/devcapsule/actions/runs/49143483296).

The annotated tag `v0.3.1-rc8` points to `4a52d1b661d94034b0cd35539c0610d037c4737e`, validated locally with 638 integration passes and 18 skips (live Docker included). Remote `main` at `57b127ee` ([PR #107](https://github.com/mycodespace-ai/devcapsule/pull/107)) contains the candidate and the matching passing run; the release gate reported zero unintegrated commits. Hosted source tests passed `3,853 passed, 680 deselected, 1 xfailed, 1 xpassed`, and hosted packaging integration passed `637 passed, 18 skipped, 1 deselected` against the built PEX.

All three public assets were downloaded into `/home/devcapsule/.cache/devcapsule-releases/v0.3.1-rc8`. `devcapsule.pex.sha256` and `release-manifest.json` match executable SHA-256 `827e53e40ad9701bf110ffa2a419d10969bf53c13908c401afb8be31b576e1c9`, reporting `0.3.1rc8`, build `v0.3.1-rc8`, and source `4a52d1b6…`. Against isolated `DEVCAPSULE_CONFIG_HOME`, real PTYs, live rootless Docker `29.9.3`, and public GitHub HTTPS, the downloaded executable passed all five real-life `project wrap` and nested Git submodule journeys (`L1 -> L2 -> L3 -> L4` native layout and reruns, two-bind `L3` capsule launch with ancestor isolation and nested `L4`/`L5` commits surviving relaunch, untrusted-alternates refusal, interactive raw-gitlink repair, and anonymous HTTPS recursive clone of `v0.3.1-rc8`).

### RC7 — published 2026-12-08

[RC7 prerelease](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc7) · [Publication workflow](https://github.com/mycodespace-ai/devcapsule/actions/runs/48046509197).

The annotated tag `v0.3.1-rc7` points to `702dc6a2d0eef6e7f91c3cb4c47a616182e68a73`, validated locally with 644 integration passes and 26 skips. Remote `main` at `906f0123` ([PR #91](https://github.com/mycodespace-ai/devcapsule/pull/91)) contains the candidate and the matching passing run; the release gate reported zero unintegrated commits. Hosted source tests passed `3,604 passed, 694 deselected, 2 xfailed`, and hosted packaging integration passed `652 passed, 17 skipped, 1 deselected`. Downloaded `devcapsule.pex` (`SHA-256: f029abab96d9a36f3438c207e48864a3347531b16c1bacdd3c60eb25c3010b2c`) was verified by the owner on the rootless host with terminal and PyCharm, closing both December 7 rootless bug records.

### RC6 — published 2026-12-03

[RC6 prerelease](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc6) · [Publication workflow](https://github.com/mycodespace-ai/devcapsule/actions/runs/47110839042).

The annotated tag `v0.3.1-rc6` points to `12ed099cc02d45fcd895252ef28b24d523d5917f`, validated locally with 644 integration passes and 26 skips. Remote `main` at `93a05cbe` ([PR #87](https://github.com/mycodespace-ai/devcapsule/pull/87)) contains the candidate and the matching passing run; the release gate reported zero unintegrated commits. Hosted source tests passed `3,562 passed, 694 deselected, 1 xfailed, 1 xpassed`, and hosted packaging integration passed `652 passed, 17 skipped, 1 deselected` against the built PEX.

All three public assets were downloaded into `/home/devcapsule/.cache/devcapsule-releases/v0.3.1-rc6`. `devcapsule.pex.sha256` and `release-manifest.json` match executable SHA-256 `792e87bf8988709742f2ceba870f9d4dcf0c8827b7a09dc857fd7da9f255df3b`, reporting `0.3.1rc6`, build `v0.3.1-rc6`, and source `12ed099c…`. With an empty `DEVCAPSULE_CONFIG_HOME`, the downloaded executable verified `project config --help` (11 purpose-grouped commands), `config show --choices network`, `config add graphviz --offered`, `config set memory 6G --recommended`, and `config forget memory --recommended`.

### RC5 — published 2026-12-02

[RC5 prerelease](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc5) · [Publication workflow](https://github.com/mycodespace-ai/devcapsule/actions/runs/46779985363).

The annotated tag `v0.3.1-rc5` points to `b0eeb374a2aadbe3deb0e2fecc6059614d1a31ea`, validated locally with 471 integration passes and 19 skips. Remote `main` at `6377f785` ([PR #83](https://github.com/mycodespace-ai/devcapsule/pull/83)) contains the candidate and the matching passing run; the release gate reported zero unintegrated commits. Hosted source tests passed `3,472 passed, 514 deselected, 1 xfailed, 1 xpassed`, and hosted packaging integration passed `479 passed, 10 skipped, 1 deselected` against the built PEX.

All three public assets were downloaded into `/home/devcapsule/.cache/devcapsule-releases/v0.3.1-rc5`. `devcapsule.pex.sha256` and `release-manifest.json` match executable SHA-256 `3599117c19be673006f40f3dab7474960665dce0ac460436639977c6112bb34f`, reporting `0.3.1rc5`, build `v0.3.1-rc5`, and source `b0eeb374…`. With an empty `DEVCAPSULE_CONFIG_HOME`, the downloaded executable initialized a `static-web` starter project (`--profile static-web` and `--profile '?'`) and downloaded all 13 `xfce4-terminal` Ubuntu archive `.deb` packages from scratch to build `devcapsule-local-xfce4-terminal:c6b6f7c74c8439217cd4`, closing [the Ubuntu archive HTTP 403 bug](../../bugs/devcapsule/2026-12-01-ubuntu-archive-downloads-return-403.md).

### RC4 — published 2026-11-28

[RC4 prerelease](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc4) · [Publication workflow](https://github.com/mycodespace-ai/devcapsule/actions/runs/46090756293).

The annotated tag points to `b32ab2fad7e56717143c980c05016ccadf66d9c5`, the release commit validated with 460 integration passes and 13 skips. Remote main at `86008370` contains the candidate and the matching passing run. The release gate reported zero unintegrated commits.

All three public assets were downloaded. The checksum file and manifest agree on executable SHA-256 `18984595fb64ca4966046104dec66575c1526275690ac47ac99795e96065241e`. In an empty directory the executable reported `0.3.1rc4`, build `v0.3.1-rc4` and the tagged source revision. The CLI help smoke passed. The downloaded executable also launched the all-components Xfce Terminal capsule, including the .NET 11.0.100 and Chromium probes. The [test-run record](test-runs.json) identifies the exact artifact. Final acceptance and promotion remain open.

### RC3 — tagged 2026-11-17

- Tag `v0.3.1-rc3` on `918f9fc7239526109c639d40bab2bd8d51d0461a`;
  main propagation through PR #49 verified before pushing the tag.
- [Build 44004959133](https://github.com/mycodespace-ai/devcapsule/actions/runs/44004959133)
  attempt 1 passed 3370 unit tests (194 deselected, 1 xfailed, 1 xpassed)
  and type checks over 360 files, then failed fetching Python standalone
  release metadata with HTTP 403, GitHub API rate limit exceeded. No assets
  were staged. Retried the same workflow and unchanged tag; attempt 2 passed: 3370 unit
  tests, type checks over 360 files, and packaging integration **167 passed,
  4 skipped** (104.51 s).
- [Public prerelease](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc3)
  verified non-draft with all three assets. Downloaded to
  `/home/devcapsule/.cache/devcapsule-releases/v0.3.1-rc3`; SHA-256
  `e45c30f79ed73fd02aeeb17045a9c71d305b7646811aa48035605024a21b07f8`.
  Checksum file and manifest match. From an empty directory, the executable
  reports `0.3.1rc3`, build `v0.3.1-rc3`, source `918f9fc7…`; the manifest
  records `release-0.3.1` and mainline integration with no exceptions.
  This verifies delivery, not an end-to-end capsule acceptance campaign.


### RC2 — tagged 2026-11-10

- Tag `v0.3.1-rc2` on `be0140ca19b426cc9eea4dafa1a8958826d20c56`, the release
  branch's tip at the pre-candidate merge (PR #22 from the throwaway copy
  `4PR-3-release-0.3.1`, merged by the owner at
  `aabace3cce7e3560e302e1cc04ee2b0987e08847`). Carries whole-file legacy test
  retirement and 4-file refurbishment (PR #18, reviewed by PR #19),
  launcher-delivered `devcapsule_webconsole` and source-only/opt-in self-hosting
  override (`D-0017`, PR #16, reviewed by PR #17), Codex npm abbreviated
  metadata (`Accept: application/vnd.npm.install-v1+json` on `NpmChannel.check()`,
  PR #20), and Codex `0.167.0` + Claude Code `2.1.321` freshness across
  `linux-amd64` and `linux-arm64` (`embedded-33`, PR #21).
- Pre-candidate integration run on `3ea05e68` (`40` passed, `3` skipped in
  `39.65s`, recorded in [`test-runs.json`](test-runs.json)); candidate gate
  before the push: method `mainline`, no unintegrated commits, version
  `0.3.1rc2`.
- Backend run [42734994462](https://github.com/mycodespace-ai/devcapsule/actions/runs/42734994462)
  passed in `5m57s`: `2929` unit tests passed, `66` deselected, `1` xfailed,
  `1` xpassed on the hosted runner; packaging integration `40` passed, `3`
  skipped in `54.14s` against the built PEX (recorded in
  [`test-runs.json`](test-runs.json)). The
  [prerelease](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc2)
  is public, non-draft, with the three assets.
- Downloaded over HTTPS into `/home/devcapsule/.cache/devcapsule-releases/v0.3.1-rc2`:
  the checksum file verifies `devcapsule.pex`, SHA-256
  `2c3ace0f2f5b94ef4dfce9f568a09cf00ce045964fbbf6bf90ff06b1fe54a5d4`; the
  manifest records tag `v0.3.1-rc2`, branch `release-0.3.1`, source revision
  `be0140ca19b426cc9eea4dafa1a8958826d20c56`, `mainline` disposition, CPython
  `3.12.14` and recipe-11 `linux-amd64` base `d7047ced…`; `devcapsule.pex
  version --json` from an empty directory reports `0.3.1rc2`, build
  `v0.3.1-rc2`, at `be0140ca…`.
- **Codex npm metadata bug and `embedded-33` agent pins verified**, closing
  [`2026-11-08-codex-npm-metadata-exceeds-16-mib.md`](../../bugs/devcapsule/2026-11-08-codex-npm-metadata-exceeds-16-mib.md):
  `origin/component-status` (`0bc31c64`, generated `2026-11-10T00:58:45Z` from
  `aabace3c`) reports `codex / codex-v1` with `"result": "ok"`,
  `"consecutive_failures": 0`, and `"candidates": ["0.167.0"]` (resetting 45
  consecutive `inconclusive` runs since `2026-10-01`). With the downloaded
  `v0.3.1-rc2` executable and an empty `DEVCAPSULE_CONFIG_HOME`, `project init
  --ide python-ide --require python --require codex-agent --require
  claude-code-agent` on a fresh repository locked `codex 0.167.0` and
  `claude-code 2.1.321` (`embedded-33`), and `project versions check` succeeded
  live (`codex 0.167.0: available`, `claude-code 2.1.321: available`).
- **Launcher-delivered web console and self-hosting override verified**, closing
  [`2026-11-08-webconsole-changes-do-not-ship-without-a-base-rebuild.md`](../../bugs/devcapsule/2026-11-08-webconsole-changes-do-not-ship-without-a-base-rebuild.md):
  extracting `_webconsole_bundle.zip` from the downloaded `v0.3.1-rc2`
  `devcapsule.pex` and serving it on the pre-PR-#12 base interpreter
  (`/opt/devcapsule-webconsole/venv/bin/python -m devcapsule_webconsole`)
  against that non-DevCapsule project answered `200 OK` on `GET /files`,
  `GET /api/project/tree`, and `GET /api/project/raw?path=hello.txt`, and `307`
  (`Location: /files`) on `GET /filetree`; `is_built_distribution()` inside the
  downloaded PEX returned `True`, leaving `console_development_source()` empty
  by default on a DevCapsule checkout and honoring
  `DEVCAPSULE_DEV_WEBCONSOLE=1`.
- Not in rc2: a macOS or arm64 published executable and the compatibility
  feed's website path, both waiting for the owner's ruling; Antigravity CLI
  held at `1.4.12` (vendor `1.5.3` blocked on whole-file refurbishment of
  legacy `tests/test_project_init.py`, surfaced to the owner).
- Next: the owner's rulings; end-to-end test run on the accepted candidate
  (*Release Policy* rule 10); the documentation round, `notes.md`,
  `release-docs.py promote 0.3.1`, and the final `v0.3.1` tag.

### RC1 — tagged 2026-11-08

- Tag `v0.3.1-rc1` on `accdec5bb36626875b0564afbcbf20f67f9d961b`, the release
  branch's tip at the pre-candidate merge (PR #14 from the throwaway copy
  `4PR-2-release-0.3.1`, merged by the owner at `8c5a4723`). Carries slice 1,
  the Eclipse amd64 libsoup repin (PR #10), and slice 2, the web console's
  Files page (PR #12 with its review PR #13).
- Candidate gate from the release worktree before the push: method
  `mainline`, no unintegrated commits, version `0.3.1rc1`.
- Backend run [42436425955](https://github.com/mycodespace-ai/devcapsule/actions/runs/42436425955)
  passed: 2844 unit tests passed, 50 deselected, 1 xfailed, 1 xpassed on
  the hosted runner; packaging integration 26 passed, 1 skipped against the
  built PEX. The [prerelease](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc1)
  is public, non-draft, with the three assets.
- Downloaded over HTTPS into `/home/devcapsule/.cache/devcapsule-releases/v0.3.1-rc1`:
  the checksum file verifies the executable, SHA-256 `711d239c0809f892…`;
  the manifest records the tag, the branch, the source revision, the
  `mainline` disposition, CPython 3.12.14 and the recipe-11 linux x86-64
  base `d7047ced…`; `devcapsule version --json` from an empty directory
  reports `0.3.1rc1`, build `v0.3.1-rc1`, at `accdec5b…`.
- **Eclipse acquired from scratch on amd64**, closing the libsoup bug: with
  the downloaded executable and an empty configuration home
  (`DEVCAPSULE_CONFIG_HOME` on a fresh directory), `project init --ide
  eclipse-ide --require java --platform linux-amd64` on a scratch
  repository, then `images build --type environment --network host`: the
  closure downloaded in full, the two libsoup files landed in the home's
  artifact cache under their hashes (`c2acdf20…`, 292,272 bytes;
  `89f066fe…`, 12,882 bytes), the image build set up
  `libsoup-3.0-0:amd64 (3.4.4-5ubuntu0.10)` and WebKitGTK, and the
  environment image `devcapsule-local-eclipse:39671f01…` was built in
  13 minutes 41 seconds on the maintenance capsule's host daemon with
  the base already present. No container was launched. Log kept at
  `/home/devcapsule/.cache/devcapsule-releases/acceptance-rc1/acceptance.log`.
- **Blocking finding on `v0.3.1-rc1` (2026-11-08):** `/files`, `/filetree`,
  and `/api/project/tree` return `404` in capsules launched by `v0.3.1-rc1`.
  `devcapsule.pex` does not carry `devcapsule-webconsole/`, both pinned
  recipe-11 bases (`d7047ced…` and `7d322680…`) predate PR #12, and
  `console_development_source()` unconditionally overrides the console on
  DevCapsule checkouts. Filed as
  [blocking for 0.3.1](../../bugs/devcapsule/2026-11-08-webconsole-changes-do-not-ship-without-a-base-rebuild.md);
  fixed via PRs #18/#16 and closed on candidate 2.
- Not in rc1: a macOS or arm64 executable and the compatibility feed's
  home, both waiting for the owner's ruling; the agent and IDE freshness
  upgrade; the Files-page proposals left by the review.
- Next: the rulings; the freshness slice; the documentation round, the
  notes and the promotion before the last candidate.

### RC0 — tagged 2026-11-07

- Tag `v0.3.1-rc0` on `8bcee1d04ce80e29853692e745476de4d8862386`, the release
  branch's tip at the pre-candidate merge (PR #9 from the throwaway copy
  `4PR-1-release-0.3.1`, merged by the owner at `f30903c3`, after PR #8
  reopened `main` at `0.3.2.dev0`). The copy carried one commit keeping
  `main`'s version files, as the 0.3.0 copies did; both merge orders gave
  the same tree.
- Candidate gate from the release worktree before the push: method
  `mainline`, no unintegrated commits, version `0.3.1rc0`.
- Backend run [42424847709](https://github.com/mycodespace-ai/devcapsule/actions/runs/42424847709)
  passed: 2844 unit tests passed, 50 deselected, 1 xfailed, 1 xpassed on
  the hosted runner; packaging integration 26 passed, 1 skipped against the
  built PEX. The [prerelease](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc0)
  is public, non-draft, with the three assets.
- Downloaded over HTTPS into `/home/devcapsule/.cache/devcapsule-releases/v0.3.1-rc0`:
  the checksum file verifies the executable, SHA-256
  `8c29a15e2fa4ecf61bd67c59ba9c0421a2f662a8f50a9d89e7625eab1d269925`; the
  manifest records the tag, the branch, the source revision, the
  `mainline` disposition, the embedded CPython 3.12.14 and, as its base
  reference, the recipe-11 linux x86-64 base `d7047ced…`; `devcapsule
  version --json` from an empty directory reports `0.3.1rc0`, build
  `v0.3.1-rc0`, at `8bcee1d0…` under the organization's repository URL.
- The hosted runner reports 1 xfailed where the maintenance capsule
  reports 14: the tests expected to fail depend on the environment. Noted
  for the repair slices queued on `main`; not a candidate defect.
- Not in rc0: the Eclipse amd64 libsoup repin (bug record of 2026-11-07),
  the agent and IDE freshness upgrade, a macOS or arm64 executable, the
  compatibility feed's home on the website. Each waits for the owner's
  ruling listed under *Scope And Owner Decisions*; each that is ruled in
  is a slice merged to `main` before the next candidate tag.
- Next: the local acceptance proofs on the downloaded executable where
  the candidate changed behavior (none yet beyond the cut's content), the
  rulings, the slices, candidate 1.

## Release Notes Preparation

Write `notes.md` beside this file before the final tag: plain Markdown for
adopters, what changed for them, compatibility exceptions with remedies,
the tested agent versions and holdbacks from the freshness review, the
deferred items, and the end-to-end tests run on the accepted candidate with
the argument for the subset, rendered from the test-run record once the
renderer exists and written by hand until then. The changelog is its
source.
