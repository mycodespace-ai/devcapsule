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
The catalog keeps the published digests and their advertised versions until review of the replacements.

## Inputs and observed versions

The [vendor survey](https://github.com/mycodespace-ai/devcapsule/blob/9835b1fe2ef2ae670ff2ecc592ac34fcf347d865/engineering-docs/wip/2026-08-09-project-management/2026-12-21-note-0-4-0-component-review.md)
identifies the package feeds. We checked the Ubuntu Noble updates for both architectures,
[Node checksums](https://nodejs.org/dist/v22.24.0/SHASUMS256.txt),
[Temurin assets](https://github.com/adoptium/temurin25-binaries/releases/tag/jdk-25.0.5.1%2B2)
and [Maven metadata](https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/maven-metadata.xml).
The [recipe](../../../devcapsule-src/devcapsule/images/tooling.py)
verifies both architecture-specific archives against pinned SHA-256 values and Maven against SHA-512.
Ubuntu packages come from signed repositories at build time. Later servicing revisions can change the resulting image.

| Tool | Published AMD64 and ARM64 | Refreshed AMD64 and ARM64 |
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
| Published `docker.io/mycodespaceai/devcapsule-base` | `d7047ced8556cd35964fcc058a1101cf2b5b202f7a5daa2fdd434dcda5ed82c9` | `7d32268065b60b6ad75139d23c1e6fbb2daa43b3f2c53d2856c5e2e39891652b` |
| Ubuntu parent manifest | `2cdbdced2e493da98397988c0b9d4da21e8d4e4294a9bda51ee17d2df95e246a` | `90aa95dc2dc1c90f4757324b71c82f19bcafc69e46b22ac44fa3aeef7541a563` |
| Native runner Docker ID | `389354abc3afd873ec069dd700b9aadb9960075e5eb60ebe92adbadb2b077ead` | `020c34bf45c352772c72a500d841ae25ed3505fb0470a420d71b50e9caf7ba77` |
| Native launcher SHA-256 | `7498c690b6f3a947ccc49518316926a9a2312bff0c3f7ae73e118d294dbef173` | `cd2100fe3b1c9b764cfea785863d030c59338c78e178d22350efb389215b0fa4` |

Both parents belong to `docker.io/library/ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09`.
The native jobs retain image inspection, package inventories, launcher identities and results.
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

## Remaining release work

[Base ownership](../../../WORKFLOW-LOCAL.md#base-images) requires owner approval for publication.
Build and revalidate on native hosts with registry access using fresh immutable tags.
Record actual registry digests, pull by digest and review a separate catalog change.
Repeat the new and existing lock checks with those digests. Repeat the
[catalog checks](2026-12-21-note-040-catalog-validation.md) against the release inputs.
Send the verified pins and results to maintenance for downloaded-candidate acceptance.
No release candidate was built here.
