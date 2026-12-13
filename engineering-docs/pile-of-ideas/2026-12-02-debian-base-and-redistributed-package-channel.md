# Move the capsule base to Debian and serve Debian packages through a DevCapsule-controlled channel

From: the product owner with Antigravity (Gemini 4 Carbon), 2026-12-02, after `v0.3.1-rc5`.

Replace the `ubuntu-24.04` capsule base family with Debian (`debian:trixie`, Debian 13) at a next major release boundary—dropping `ubuntu-24.04` rather than maintaining two OS families in parallel—and serve OS-package component closures through an immutable redistribution channel that DevCapsule controls.

Why it could be worth doing:

- **Governance and predictable packaging.** Debian is maintained by a non-profit organization under the Debian Social Contract and the Debian Free Software Guidelines (DFSG), without commercial incentives to replace APT packages with Snap wrapper stubs (`chromium-browser`, `firefox`, Snap `docker`), gate updates behind commercial tiers, or alter archive CDN rules without notice. Native `chromium` and `firefox-esr` `.deb` packages live directly in Debian `main`, and `amd64` and `arm64` share one archive layout (`deb.debian.org/debian`) rather than splitting `archive.ubuntu.com` and `ports.ubuntu.com`.
- **Clean major-release cut (~1 week of implementation and multi-arch validation).** Dropping `ubuntu-24.04` at a major release boundary alongside the project upgrade flow avoids maintaining a dual-OS resolution matrix. Distro-agnostic vendor archives (VSCodium, VS Code, PyCharm, IntelliJ IDEA, Rider, Node.js, Eclipse Temurin JDK, Maven, .NET SDK, Codex, Claude Code, Antigravity CLI) need no re-pinning; Playwright officially supports Debian 12 and Debian 13 on both `x86-64` and `arm64`.
- **Eliminating mirror `404` churn and `403` blocks.** Even on Debian, `deb.debian.org/debian/pool/...` removes superseded `.deb` builds after point releases and security updates, and `snapshot.debian.org` rate-limits concurrent multi-file downloads. Hosting DFSG-compliant bundles on our own immutable channel turns 13–94 fragile mirror URLs per component into single SHA-256-addressed downloads under our control.

## 1. Replace `ubuntu-24.04` with `debian-13` (`trixie`) in Place

Switch `DEFAULT_ROOT_IMAGE` and `DEFAULT_BASE_RECIPE` in `devcapsule/images/base.py` to `debian:trixie` / `"debian-13"`, adjust the few differing package names in `BASE_APT_PACKAGES`, re-lock `devcapsule-webconsole` wheels for Debian 13's Python `3.13`, and publish `linux-amd64` and `linux-arm64` base images. Regenerate the five OS-coupled pin modules in place (`eclipse_native_pin.py`, `graphviz_pin.py`, `xfce_terminal_pin.py`, `linux_arm64_pins.py`, and the CPython wheel ABI in `playwright_pin.py`) and run multi-arch `nox -s integration`, `ide-smoke`, and native Graphviz verification.

## 2. Redistribute Debian `main` Component Closures From Our Own Channel

Every package in Debian `main` permits unrestricted binary and source redistribution under the DFSG. Pre-pack component `.deb` closures (`eclipse` native runtime, `xfce4-terminal`, and either `graphviz` build inputs or prebuilt `/opt/graphviz`) as content-addressed bundles on a `mycodespace-ai` channel (GitHub Releases, GHCR, or object storage), archiving the matching Debian source packages (`.dsc`, `.orig.tar.*`, `.debian.tar.*` via `apt-get source --download-only`) alongside GPL/LGPL/MPL binaries and preserving `/usr/share/doc/*/copyright`. Keep `snapshot.debian.org` as an optional throttled fallback for raw `.deb` references.

## 3. NVIDIA GPU and CUDA Support on Debian 13

Checked against `https://developer.download.nvidia.com/compute/cuda/repos/` on 2026-12-02 (`NVIDIA_CUDA_BASE_RECIPE` in `devcapsule/images/base.py` is currently `status="wip"`):

- **Runtime GPU passthrough and Python ML stacks:** `nvidia-container-toolkit` (`--gpus all`) mounts the host driver into `debian:trixie` (`glibc`) containers regardless of host distro (Ubuntu, Debian, Fedora, WSL2). PyPI `manylinux` wheels (PyTorch, JAX, TensorFlow) bundle their own CUDA/cuDNN/NCCL libraries and need no system CUDA packages.
- **First-party NVIDIA APT repositories:** NVIDIA serves official `debian12` and `debian13` repositories for both `x86_64` and `sbsa` (`arm64`). As of 2026-12-02, `debian13/x86_64` ships `cuda-toolkit-13-1` through `cuda-toolkit-13-5`, `libcudnn9-cuda-13`, and `libcudnn9-cuda-12` (native `cuda-toolkit-12-*` `nvcc` packages remain in `debian12`, while `debian13` starts native toolkits at CUDA `13.1+`).
- **Licensing boundary:** Unlike Debian `main`, NVIDIA's CUDA EULA restricts redistributing full compiler toolkits (`nvcc`). Model native CUDA as a user-consented `local-materialization` component fetched from `developer.download.nvidia.com` rather than mirroring it in our redistributed Debian channel.

## Not Checked

- Hosting home, storage/egress budget, and CI automation for publishing Debian binary + source bundles under `mycodespace-ai`.
- Live `--gpus all` + `nvcc` + PyTorch container verification on an NVIDIA GPU host running a `debian:trixie` capsule.
- Whether capsule-side Docker CLI / Buildx / Compose on Debian 13 should come from Debian's `docker.io` / `docker-cli` packages or upstream static binaries.
