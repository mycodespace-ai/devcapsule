# Verify forward upgrades in the 0.4.0 release

PR #128 implements D-0019. Pair Review #129 is included. Please check the
following when accepting the release. Preserve the existing self-hosted
lock through publication. Draft #127 remains separate.

1. With the downloaded launcher, check the original lock at 4a17988c and
   the proposed one at 3a4ee03d as temporary candidates. Verify an actual
   AMD64 launch on the proposed pin and normal recovery with the earlier pin.
2. Check release-manifest.json contains upgrade-catalog format 1 for both
   Linux platforms. Compare the candidate and final entries, including
   the two Docker Hub digests and each IDE artifact identity.
3. Once the final release is available as latest, on an authorized disposable
   checkout with an earlier base run devcapsule project versions preview base latest.
   Review the exact pin. Select, launch and roll back. Confirm the shared
   lock stayed unchanged. Repeat a personal IDE preview. An identical
   selection should report that it is already selected and leave no preview.
4. Keep a copy of this launcher for the next new digest. Verify a same-family
   rebuild or additive recipe on it and a negative check without a required
   service. The offline checks and controlled image tests are in #128.

Component-catalog will recheck the published transition and synchronize
the held branch before returning #127 to the owner.
