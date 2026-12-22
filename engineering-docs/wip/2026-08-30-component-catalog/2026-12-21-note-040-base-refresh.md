# Ubuntu 24.04 base refresh for DevCapsule 0.4.0

```dot
digraph refresh {
    rankdir=LR
    "Published digests" -> "Existing lock"
    "Pinned inputs" -> "Native builds" -> "Owner approval" -> "Publish" -> "Review new pins"
    "Native builds" -> "Local override"
    "Review new pins" -> "Candidate acceptance"
}
```

On 2026-12-21 component-catalog inspected both published images and built replacement bases.
Recipe 11 still supplies the same services, desktop and console. The launcher supplies the runtime.
The catalog now selects the replacements for new locks and retains the earlier pins.

Both replacements are now [published and verified](#docker-hub-publication).
The first tables describe the comparison before publication.

## Inputs and observed versions

The [vendor survey](https://github.com/mycodespace-ai/devcapsule/blob/9835b1fe2ef2ae670ff2ecc592ac34fcf347d865/engineering-docs/wip/2026-08-09-project-management/2026-12-21-note-0-4-0-component-review.md)
identifies the package feeds. We checked the Ubuntu Noble updates for both architectures,
[Node checksums](https://nodejs.org/dist/v22.24.0/SHASUMS256.txt),
[Temurin assets](https://github.com/adoptium/temurin25-binaries/releases/tag/jdk-25.0.5.1%2B2)
and [Maven metadata](https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/maven-metadata.xml).
The [recipe](../../../devcapsule-src/devcapsule/images/tooling.py)
verifies both architecture-specific archives against pinned SHA-256 values and Maven against SHA-512.
Ubuntu packages come from signed repositories at build time. Later servicing revisions can change the resulting image.

| Tool | Earlier AMD64 and ARM64 | Refreshed AMD64 and ARM64 |
|---|---|---|
| Temurin JDK | 25.0.4+7 | 25.0.5.1+2 |
| Node.js | 22.23.1 | 22.24.0 |
| python3.12 | 3.12.3-1ubuntu0.17 | 3.12.3-1ubuntu0.19 |
| postgresql-client-16 | 16.15-0ubuntu0.24.04.1 | 16.16-0ubuntu0.24.04.1 |
| Maven | 3.9.16 | 3.9.16 |
| docker.io | 29.1.3-0ubuntu3~24.04.2 | 29.1.3-0ubuntu3~24.04.2 |

We inspected package records and tool metadata from each existing image by digest.
We extracted the ARM64 files on AMD64 without starting the ARM64 image.
The native runs below execute each platform's programs.

| Image | AMD64 SHA-256 | ARM64 SHA-256 |
|---|---|---|
| Earlier `docker.io/mycodespaceai/devcapsule-base` | `d7047ced8556cd35964fcc058a1101cf2b5b202f7a5daa2fdd434dcda5ed82c9` | `7d32268065b60b6ad75139d23c1e6fbb2daa43b3f2c53d2856c5e2e39891652b` |
| Ubuntu parent manifest | `2cdbdced2e493da98397988c0b9d4da21e8d4e4294a9bda51ee17d2df95e246a` | `90aa95dc2dc1c90f4757324b71c82f19bcafc69e46b22ac44fa3aeef7541a563` |
| Native runner Docker ID | `389354abc3afd873ec069dd700b9aadb9960075e5eb60ebe92adbadb2b077ead` | `020c34bf45c352772c72a500d841ae25ed3505fb0470a420d71b50e9caf7ba77` |
| Native launcher SHA-256 | `7498c690b6f3a947ccc49518316926a9a2312bff0c3f7ae73e118d294dbef173` | `cd2100fe3b1c9b764cfea785863d030c59338c78e178d22350efb389215b0fa4` |

Both parents belong to `docker.io/library/ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09`.
The initial native jobs retain image inspection, package inventories, launcher identities and results.
The runners discard image layers. The local image IDs cannot serve as Docker Hub pins.

## Reproduce the checks

Use [source 84908824](https://github.com/mycodespace-ai/devcapsule/commit/849088248daa6cc9a24a30d623f3c359fc54a874).
The [native checks](https://github.com/mycodespace-ai/devcapsule/actions/runs/50718172816)
run the [workflow](../../../.github/workflows/base-images.yml) with the public revision.
Build the matching launcher with `scripts/build-pex.sh --source-revision "$rev"`.
Run `devcapsule.pex images build --type base --platform "$platform" --tag "$tag" --source-revision "$rev"`.
Use `--network host` for the local build in this capsule.

Both native jobs passed the built-base and runtime-image tests.
We checked architecture, revision, labels, package versions and the two passing tests per report.
They cover the launcher-supplied runtime, actual Java and Node versions, PostgreSQL,
desktop tools and console. Neither base embeds the DevCapsule executable.
The [standalone Graphviz run](https://github.com/mycodespace-ai/devcapsule/actions/runs/50718258078)
also passed on both published pins. We checked the recorded source hashes,
base identifiers, non-root renders and library checks for both generations.

## Graphviz and Ubuntu servicing

A combined launch on the first replacement failed during the offline Graphviz build.
Pinned development packages required older revisions of Pango, HarfBuzz, ICU, util-linux and Xrender.
Configuring these packages with dpkg failed even though the base itself passed its checks.

The isolated build now checks the architecture and unpacks each verified archive without running package scripts.
It preserves Ubuntu's `/lib` link to `usr/lib`. Only `/opt/graphviz` reaches the final image.
Existing locks keep their source, build inputs and checksums.
The native workflow runs `scripts/graphviz-component-smoke.py` with the newly built base and the published pin.
It checks plugin linkage, license notices, isolation of build inputs and five offline renders as UID 1000.
Graphviz remains at 16.1.3 on AMD64 and 16.1.1 on ARM64.

## Local AMD64 checks

The launcher SHA-256 was `3eb092efec156ec1439f9bc5b0e024f25e2979ac79c6d2afef9eabd692b59fee`.
The local Docker ID was `sha256:b2187718aec108e0930945a41b81deee193722bdb9d3f6f90e0f22433749947d`.

The built-base and runtime tests passed on rootless Docker.
An earlier Eclipse smoke on `d4f9d1f3` also checked that the console admitted
a valid token and returned HTTP 403 without one.

For the combined check we used the IDE session helpers and probes from
[all-components instantiation](../../../devcapsule-src/tests/integration/test_all_components_instantiation.py).
We initialized a disposable Eclipse project with the earlier catalog launcher.
The new launcher honored its published AMD64 digest and ran the old Java, Node and PostgreSQL versions.
We created a second project with `project init --unverified` and authorized the
new local image with `project config authorize base-image`. It ran the refreshed tools.
Each launch preserved its own lock byte for byte. The override tests a local build
before the new registry digest exists. It does not test a newly published default.

Both sessions opened an Eclipse window and answered desktop and console requests.
They ran the agent, SDK, cloud, GitHub, Graphviz and base tool version probes.
Playwright launched Chromium and read a test page in each session.
We removed both projects and containers. No developer project files changed.

The local nox build passed with 4,193 core tests, one expected failure and one unexpected pass.
The web console passed 511 tests. The website contract skipped locally because the submodule was absent.
We also ran 232 project, resolution and capability cases and 51 image planning and rendering cases.
Diff coverage measured all nine changed executable lines in its report.

## Docker Hub publication

The owner approved both fresh tags on 2026-12-21. We rebuilt public
revision `849088248daa6cc9a24a30d623f3c359fc54a874` with the approved names.
The repository is `docker.io/mycodespaceai/devcapsule-base`.
The table below gives the registry digests to review for the catalog.

| Platform | Tag | Registry SHA-256 | Tested configuration |
|---|---|---|---|
| AMD64 | `linux-amd64-recipe-11-20261221` | `be0337ebf88cad8be2bda1e5219547da8182c82067134c217c4d60f69a2799b1` | `sha256:fae8ddad821396c2572286fdf51f3608122577f1a5e1d72e71f0e81b0aad6e1c` |
| ARM64 | `linux-arm64-recipe-11-20261221` | `97fa04e301db0213d08937cc4c293e824355e0293907e5c8473c0fb372308142` | `sha256:3eae7b95b8a97aeca5c13e8d9c7c5872ffae21c061fac77fa0d754404ed167f9` |

The [staging workflow](https://github.com/mycodespace-ai/devcapsule/actions/runs/50719900928)
verified the source against its history. Its AMD64 job hit a GitHub API rate limit
when fetching Python metadata. We rebuilt locally on native AMD64 with the
public launcher identified above. Both runtime tests and all five offline renders passed.

The ARM64 runner rebuilt and tested the image natively.
It also rendered with Graphviz on both base generations.
The compressed archive SHA-256 was `f797e54419d0e1e1255af0425cf126efdcd59e92062df02de7dfd6c1462e8864`.
We checked its checksum, embedded image configuration and layer identities before use.
The publisher loaded the tested artifact without executing ARM64 code on AMD64.

For each platform we checked that the tag was unused before running `docker push`.
We read the registry manifest with `docker buildx imagetools inspect`, verified its checksum
and compared the configuration digest with the tested image. After pulling each digest
we checked its platform, labels and all six layer identities.

The current catalog refused a direct override to the new registry digest.
For a disposable AMD64 test we gave the pulled image a local name and
authorized its exact image ID. Eclipse, the tool checks, web console and
Chromium all passed. The project lock remained byte-identical.
This local override leaves the default-pin journey for the catalog review.

The ARM64 publishing launcher SHA-256 was
`3949bbc69a072411b50b192bd8dfd8dea1c24d5f33b51d7d4e5f317979f24bb0`.
Use builder mnemonics `v0.3.2.dev0-local-linux-x86_64` and `v0.3.2.dev0-local-linux-aarch64`
when reviewing the AMD64 and ARM64 pins respectively.

## Default pins and dogfood

The owner selected both new defaults on December 21. The catalog commit
`cae7b8ab` selects the published digests above in `embedded-42` and
retains previous pins. The integration tests resolve Java and Node on
each platform and check the versions reported for each previous digest.
The 12 golden locks changed only in matrix and base metadata.

DevCapsule tracks one project lock, for Linux AMD64.
The CLI regenerated it at `320cae26`. The manifest, requirements, IDE
recommendation and workflow version stayed byte-identical.
The updated lock SHA-256 is `5184e7fde097e225da534289b32096de563445f286ce5ebf949e2f47257f5389`.
The shared tools moved with the catalog.

| Component | Existing lock | Regenerated lock |
|---|---|---|
| Antigravity CLI | 1.5.32 | 1.6.1 |
| Claude Code | 2.1.348 | 2.1.353 |
| Codex | 0.178.0 | 0.179.0 |
| GitHub CLI | 2.107.0 | 2.108.0 |

### Launcher transition

The running launcher was `/usr/local/bin/devcapsule0`. Its `version --json` returned

```json
{
  "build_mnemonic": "v0.3.1-rc9",
  "schema_version": 2,
  "source_repository": "https://github.com/mycodespace-ai/devcapsule",
  "source_revision": "7093544f8715db090d741b8a59c298eac953a21b",
  "source_url": "https://github.com/mycodespace-ai/devcapsule/commit/7093544f8715db090d741b8a59c298eac953a21b",
  "version": "0.3.1rc9"
}
```

The writing launcher was a standalone Linux AMD64 build from `cae7b8ab`.
It remains available at `~/.local/share/devcapsule/dogfood/cae7b8ab/devcapsule.pex`
in the persistent capsule home. Its SHA-256 is
`47caa9551764272ca66769f416e1c07e35e5540fbf3725599621b1abfa0de604`.
Its `version --json` returned

```json
{
  "build_mnemonic": "v0.3.2.dev0-local-linux-x86_64",
  "schema_version": 2,
  "source_repository": "https://github.com/mycodespace-ai/devcapsule",
  "source_revision": "cae7b8ab35b1b167918c8720384105aaf172eac6",
  "source_url": "https://github.com/mycodespace-ai/devcapsule/commit/cae7b8ab35b1b167918c8720384105aaf172eac6",
  "version": "0.3.2.dev0"
}
```

We used `project init --regenerate` in a disposable copy with a separate
configuration home. Both the development CLI and the built launcher
produced identical locks. We checked the proposed file before using the
standalone launcher to run the same command in the workstream checkout.
The writer used a separate configuration home to avoid changing personal choices.

| Check | RC9 | Development launcher |
|---|---|---|
| `project config check --lock .devcapsule/devcapsule.linux-amd64.lock` before regeneration | Passed | Passed |
| `project config check --lock "$candidate"` | Exit 2 | Passed |
| Same explicit check on the written project lock | Exit 2 | Passed |
| `project config check` with the disposable checkout configured | Exit 2 | Passed with no pending decisions |

RC9 cannot establish that the new base supplies the mandatory Docker CLI.
Before regeneration its full check in the workstream checkout exited 3 for
three pending permissions. After regeneration the development build reports
those same permissions there. The shared lock check passes independently.
This uses the [managed self-hosting exception](../../../WORKFLOW-LOCAL.md#keep-the-development-checkout-launchable).
The original host launcher and running checkout remain untouched.
See [restart and recovery](../../development/developer-environment.md#starting-the-refreshed-dogfood-project).

### Live AMD64 results

We exported the tracked project from `cae7b8ab` to a host-backed test
directory. We initialized it with the recommended PyCharm IDE and allowed
the project's network, Docker socket, development sudo and agent downloads
in disposable checkout state. We ran `project run --authorize network host`
with the tested launcher. The lock matched the committed bytes before and
after launch. We compared the six base layers and the embedded launcher
checksum with the selected inputs.

PyCharm reached the user agreement. We left it untouched. The desktop
and web console answered. The console refused an unauthenticated request.
All four shared tools reported the versions above. Java, Node, Python,
PostgreSQL and Docker matched the refreshed base. The child `devcapsule0`
validated the lock.

After the harness stopped the first container, a stale PyCharm profile
lock blocked restart. We confirmed the container was gone and no running
container used the test profile. We moved only its stale lock aside.
The second launch reused the environment, reached Docker Engine 29.9.3
and compiled 182 project Python modules. Both test containers were removed.

The ARM64 base passed its own native tests. An offline resolution of this
project's full policy on ARM64 still reports unvalidated Antigravity,
Claude Code, Codex and GitHub CLI combinations. We retained the single
AMD64 project lock and made no new ARM64 component validation claims.

## Launcher compatibility and rollout

On December 21, `devcapsule0` 0.3.1rc9 at `7093544f` checked five offline
fixtures with `project config check --lock`. The main lock at `4a17988c`
passed. Changing only `embedded-40` to `embedded-42` also passed. Changing
only the AMD64 image reference to the new digest failed with missing
`docker-cli`. The [proposed lock](https://github.com/mycodespace-ai/devcapsule/blob/3a4ee03d28de909c23a02abd591d51f8b9feb603/.devcapsule/devcapsule.linux-amd64.lock)
failed the same way. Restoring only the old image reference in that fixture
passed with the upgraded tools. Both images declare `ubuntu-24.04@11`.

RC9 [looks up the exact image reference](https://github.com/mycodespace-ai/devcapsule/blob/7093544f8715db090d741b8a59c298eac953a21b/devcapsule-src/devcapsule/resolution_matrix.py#L254-L257)
before it [credits required capabilities](https://github.com/mycodespace-ai/devcapsule/blob/7093544f8715db090d741b8a59c298eac953a21b/devcapsule-src/devcapsule/configuration/capability_selection.py#L351-L376).
It has no entry for the new digest. The updated development launcher
accepted both locks and [launched the proposed AMD64 checkout](https://github.com/mycodespace-ai/devcapsule/blob/3a4ee03d28de909c23a02abd591d51f8b9feb603/engineering-docs/wip/2026-08-30-component-catalog/2026-12-21-note-040-base-refresh.md#default-pins-and-dogfood).
The owner held #127 until a compatible launcher was available.

## Release verification on December 22

Maintenance published [0.4.0](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.4.0)
from the accepted RC2 source. The [release evidence](https://github.com/mycodespace-ai/devcapsule/blob/abc80bc6/engineering-docs/releases/v0.4.0/README.md#040-published-on-2026-12-22)
covers both platforms in the upgrade catalog and both AMD64 project locks.

The merge of main `5ca5e769` left the original generated lock unchanged.
The following readers each passed `project config check --lock PATH` on
the old lock from main and the lock proposed by #127.

| Reader | Version | Source |
|---|---|---|
| `/usr/local/bin/devcapsule0` in the running capsule | `0.4.0rc2` | `8dc7adec735fea6cb12568e17f06f0274c4ef923` |
| Downloaded `devcapsule.pex` | `0.4.0` | `8dc7adec735fea6cb12568e17f06f0274c4ef923` |

The downloaded executable matched the published SHA-256
`08f5407487ee2f1a461a7f2d04c9b0a18dbcaed940c102c9b4f37046f2abe753`.

### Retest after merging main

The final launcher ran `project init --regenerate` in a disposable copy
of main's configuration. It reproduced #127's lock byte for byte and
kept the manifest unchanged. The shared lock in the PR needed no rewrite.

A separate checkout followed the project recommendation with no open
trial. After applying the shared lock, `project versions` reported Codex
0.179.0 instead of 0.178.0. The personal PyCharm selection remained at
2026.3.2. No trial opened.

We exported merge `083b016d` and used isolated checkout settings.
The downloaded 0.4.0 launcher passed the full configuration check.
We launched PyCharm with GitHub CLI, host networking, the Docker socket
and development sudo. The six base layers and mounted PEX matched.
The desktop and protected console answered. The console rejected access
without a token. PyCharm 2026.3.2 reached the agreement screen.

The four shared tools reported the regenerated versions above, including
Codex 0.179.0. The child launcher validated the lock. Docker Engine
29.9.3 responded and Python compiled 184 project modules. The lock stayed
unchanged. The test container was removed. We did not accept a license,
sign in to a provider or migrate a personal profile.
