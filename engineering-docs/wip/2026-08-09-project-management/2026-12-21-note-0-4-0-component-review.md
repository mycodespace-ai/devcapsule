# What to update for DevCapsule 0.4.0

Review date 2026-12-21 UTC. [Release decision](../../decisions/product/d-0019-release-0-4-0-and-upgrade-scope.md).
The baseline is [main at 0e858612](https://github.com/mycodespace-ai/devcapsule/blob/0e85861287b71195d053bd5b3855346f2f1eb0d8/devcapsule-src/devcapsule/resolution_matrix.py),
matrix `embedded-40`. It includes changes after the published 0.3.1 RC9.
The table covers all 16 entries in the [catalog](../../../devcapsule-src/devcapsule/components/catalog.py).

**Recommendation.** Test the 13 newer AMD64 components below for 0.4.0.
Start with Eclipse and PyCharm because users already encounter these updates.
Give the three agent CLIs the same release priority. Review the base separately.
Keep existing locks usable and preserve local choices.

The columns show the newest recorded pin per architecture. An asterisk marks
an ARM64 pin without a verified combination on the current base. Require
native evidence for each replacement. A successful AMD64 launch covers only AMD64.
Links identify the vendor sources consulted. Live feeds can change.

## IDEs and terminal

| Component and source | AMD64 | ARM64 | Candidate | Evidence and action |
|---|---|---|---|---|
| [Eclipse IDE for Java Developers](https://www.eclipse.org/downloads/packages/release/2026-12/r/eclipse-ide-java-developers) | 2026-09-R | 2026-09-R | **2026-12-R** | Both Linux GTK archives respond. [x86-64](https://download.eclipse.org/technology/epp/downloads/release/2026-12/R/eclipse-java-2026-12-R-linux-gtk-x86_64.tar.gz.sha512) and [ARM64](https://download.eclipse.org/technology/epp/downloads/release/2026-12/R/eclipse-java-2026-12-R-linux-gtk-aarch64.tar.gz.sha512) SHA-512 files published. Test cold installation, Java import, build, debug and reopen. |
| [PyCharm](https://data.services.jetbrains.com/products/releases?code=PY&latest=true&type=release) | 2026.3.1 | 2026.2.4 | **2026.3.2** | December 17 stable build. Check the existing profile case below. |
| [IntelliJ IDEA](https://data.services.jetbrains.com/products/releases?code=IIU&latest=true&type=release) | 2026.3.0.1 | 2026.2.4 | **2026.3.2** | December 17 release. Build and debug a Java project. |
| [Rider](https://data.services.jetbrains.com/products/releases?code=RD&latest=true&type=release) | 2026.3.0.2 | 2026.2.4 | **2026.3.2** | December 17 release. Check IDE startup and a .NET build together. |
| [VS Code](https://update.code.visualstudio.com/api/update/linux-x64/stable/latest) | 1.148.0 | 1.144.0 | **1.151.1** | Stable [ARM64](https://update.code.visualstudio.com/api/update/linux-arm64/stable/latest) and x64 feeds supply SHA-256. Test extensions and saved edits. |
| [VSCodium](https://github.com/VSCodium/vscodium/releases/tag/1.143.17232) | 1.143.17232 | 1.143.17232 | Keep | Latest non-prerelease with both Linux archives. Its numbering differs from VS Code. |
| [Xfce Terminal](https://api.launchpad.net/1.0/ubuntu/+archive/primary?ws.op=getPublishedBinaries&binary_name=xfce4-terminal&exact_match=true&status=Published&distro_arch_series=https://api.launchpad.net/1.0/ubuntu/noble/amd64) | 1.1.3 | 1.1.3* | Keep | Ubuntu Noble publishes 1.1.3-1build1 on both architectures. |

**Existing PyCharm checkout.** The owner reports recurring update prompts and difficulty applying the update inside the IDE.
The installation manifest and `devcapsule project versions show` both report 2026.2.4.
The next launch still selects 2026.2.4. JetBrains also published
[2026.2.7](https://data.services.jetbrains.com/products/releases?code=PY&type=release)
for users staying on the 2026.2 line. Prefer testing 2026.3.2 first.

The [PyCharm adapter](../../../devcapsule-src/devcapsule/components/pycharm.py)
reports available releases. Only Codex currently supports individual
[preview and selection](../../../docs/updates/component-upgrades.md).
A catalog refresh leaves the existing selection intact. Applying the whole
project lock would clear local overrides. Do not prescribe that as an IDE update.
The IDE updater failure itself was not reproduced.

Test a fresh project and a copy of the existing 2026.2.4 profile.
Verify the selected build after restart and recreation, settings, plugins,
an unrelated local agent pin and recovery after a failed change. Check for
repeated prompts. Back up the profile before migration. Rolling back a binary
does not undo a profile migration. Document any missing supported path.
Keep the general upgrade workflow with the next feature release.

## Agents and development tools

| Component and source | AMD64 | ARM64 | Candidate | Evidence and action |
|---|---|---|---|---|
| [Codex](https://registry.npmjs.org/@openai%2Fcodex/latest) | 0.178.0 | 0.167.0* | **0.179.0** | npm latest names matching [Linux x64](https://registry.npmjs.org/@openai%2Fcodex/0.179.0-linux-x64) and [ARM64](https://registry.npmjs.org/@openai%2Fcodex/0.179.0-linux-arm64) packages with integrity metadata. Verify wrapper and platform package together. |
| [Claude Code](https://downloads.claude.ai/claude-code-releases/2.1.353/manifest.json) | 2.1.348 | 2.1.321* | **2.1.353** | The project's [latest](https://downloads.claude.ai/claude-code-releases/latest) channel names this release. The separate [stable](https://downloads.claude.ai/claude-code-releases/stable) pointer reports 2.1.352. Both Linux checksums are in the latest manifest. |
| [Antigravity CLI](https://antigravity-cli-auto-updater-974169037036.us-central1.run.app/manifests/linux_amd64.json) | 1.5.32 | 1.4.12* | **1.6.1** | AMD64 and [ARM64](https://antigravity-cli-auto-updater-974169037036.us-central1.run.app/manifests/linux_arm64.json) manifests include SHA-512. Check CLI flags and retained sign-in across the minor update. |
| [GitHub CLI](https://github.com/cli/cli/releases/tag/v2.108.0) | 2.107.0 | 2.107.0* | **2.108.0** | Both Linux archive digests in the release API match the [checksum list](https://github.com/cli/cli/releases/download/v2.108.0/gh_2.108.0_checksums.txt). |
| [Google Cloud CLI](https://dl.google.com/dl/cloudsdk/channels/rapid/components-2.json) | 595.0.0 | 595.0.0* | **596.0.1** | Both versioned Linux archives respond. Verify their bytes against the matching [published checksums](https://cloud.google.com/sdk/docs/install). |
| [.NET SDK](https://builds.dotnet.microsoft.com/dotnet/release-metadata/releases-index.json) | 11.0.100 | 10.0.401* | **11.0.101 and 10.0.405** | [11](https://builds.dotnet.microsoft.com/dotnet/release-metadata/11.0/releases.json) and [10](https://builds.dotnet.microsoft.com/dotnet/release-metadata/10.0/releases.json) have December servicing releases. Keep 10 available for projects on 10. Test each major separately. |
| [Playwright Python](https://pypi.org/project/playwright/1.66.1/) | 1.65.2 | 1.63.0* | **1.66.1** | Both Linux wheels listed. Match [Chromium and headless shell 161.0.8219.4, revision 1260, FFmpeg 1013](https://github.com/microsoft/playwright/blob/v1.66.1/packages/playwright-core/browsers.json). Check actual platform downloads and record a scenario. |
| [Graphviz](https://gitlab.com/graphviz/graphviz/-/releases/16.1.3) | 16.1.2 | 16.1.1 | **16.1.3** | [Source tar.gz checksum](https://gitlab.com/api/v4/projects/4207231/packages/generic/graphviz-releases/16.1.3/graphviz-16.1.3.tar.gz.sha256) available. Repeat offline native build and rendering checks. |
| [PostgreSQL client](https://www.postgresql.org/versions.json) | 16 | 16* | **16.16 in base** | Keep major 16. The lock omits the installed minor. See the base comparison below. |

## Base image review

The [base tool pins](../../../devcapsule-src/devcapsule/images/tooling.py)
and package versions observed in this AMD64 capsule give four update candidates.
Package observations describe this instance only. Inspect the published base
on each architecture before deciding on a rebuild.

| Component | Baseline | Same-line target and vendor evidence |
|---|---|---|
| Temurin JDK | 25.0.4+7 | [25.0.5.1+2](https://github.com/adoptium/temurin25-binaries/releases/tag/jdk-25.0.5.1%2B2). Linux x64 and AArch64 archives listed. A selectable JDK 17 would be separate product work. |
| Node.js | 22.23.1 | [22.24.0](https://nodejs.org/dist/v22.24.0/SHASUMS256.txt). Both Linux archives listed. |
| PostgreSQL client | 16.15-0ubuntu0.24.04.1 locally | [16.16-0ubuntu0.24.04.1](https://api.launchpad.net/1.0/ubuntu/+archive/primary?ws.op=getPublishedBinaries&binary_name=postgresql-client-16&exact_match=true&status=Published&distro_arch_series=https://api.launchpad.net/1.0/ubuntu/noble/amd64) in Noble Updates and Security on both architectures. |
| Python | 3.12.3-1ubuntu0.17 locally | [3.12.3-1ubuntu0.19](https://api.launchpad.net/1.0/ubuntu/+archive/primary?ws.op=getPublishedBinaries&binary_name=python3.12&exact_match=true&status=Published&distro_arch_series=https://api.launchpad.net/1.0/ubuntu/noble/amd64) in the same pockets on both architectures. |
| Maven | 3.9.16 | Keep. [Maven Central](https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/maven-metadata.xml) lists no newer stable 3.9 release. |
| Ubuntu docker.io | 29.1.3-0ubuntu3~24.04.2 locally | Keep. [Noble](https://api.launchpad.net/1.0/ubuntu/+archive/primary?ws.op=getPublishedBinaries&binary_name=docker.io&exact_match=true&status=Published&distro_arch_series=https://api.launchpad.net/1.0/ubuntu/noble/amd64) published the same package on both architectures. |

## What remains before acceptance

This survey checked public release metadata, selected archive responses and
vendor checksum records. It did not download and execute the new packages.
No pin, lock, image, permission or user selection changed.

Component-catalog should verify downloaded bytes, preserve older pins and run
the relevant live checks. For each agent, check configuration defaults, an
ordinary tool action and state after restart and recreation. Verify that old
locks still launch. Check Eclipse with an empty cache as well as an existing lock.
Recheck upstream before final acceptance. The release driver records each
outcome under the [all-component review rule](../../implementation-notes/devcapsule/2026-09-01-release-and-validation-process.md#review-every-component).
Track any deferred update in an open bug for the next release. This survey makes no deferral decision.
