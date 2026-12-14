# Correct local validation guidance for pytest scratch

Please reconcile the validation guidance with the local build assignment
at 0420d950. The owner wants ordinary unit runs to fit in the capsule's
2 GB temporary filesystem. On December 14 the first passing full local
build in the rootless capsule retained about 60 MiB under pytest's default
directory. Sampling the entire /tmp every three seconds showed a peak
increase of 84 MiB over the starting usage. This is one measurement, not
a bound. An unnecessarily long explicit base instead caused 12 Unix
socket failures. An explicit path under the mounted home also exposed a
separate test fixture collision which maintenance is repairing.

Accepting this means correcting the local instructions and companion and
handling any change entry required by the definition. Keep the existing
gate and PR requirements. The patch is against 350ede38, also checked
against main 57b127ee. No source or workflow definition changed for this
proposal. Verify the brief and placement when applying.

```diff
--- a/WORKFLOW-LOCAL.md
+++ b/WORKFLOW-LOCAL.md
@@ -135,9 +135,8 @@
   .venv/bin/python -m pip install -e . --no-deps
   ```
 
-  Inside a capsule `/tmp` is a 2 GB tmpfs that the gate's scratch overflows.
-  Run with `PYTEST_ADDOPTS="--basetemp=/opt/devcapsule-gate/pytest"` or
-  another directory with room.
+  Use pytest's default temporary directory for the local build.
+  If space is short, use a short, dedicated directory with enough room.
 - **Unit tests**: `.venv/bin/python -m nox -s tests`, with coverage. One
   module while working: `.venv/bin/python -m pytest -q tests/<module>.py`.
   See [unit tests](engineering-docs/development/unit-tests.md).
--- a/WORKFLOW-LOCAL-humane.md
+++ b/WORKFLOW-LOCAL-humane.md
@@ -163,10 +163,13 @@
 
 **Motivation.** The definition makes this section required because it is what
 lets a contributor act without asking. The `.venv` is the only place the tools
-live so that a check never depends on what else is installed. The `/tmp`
-remark exists because a capsule's `/tmp` is a 2 GB tmpfs that the gate's
-scratch overflows, which cost a resumed session a failed gate before the cause
-was found.
+live so that a check never depends on what else is installed. Run the build with pytest's default temporary directory.
+The earlier 2 GB warning came from a real overflow. In the December 14
+rootless capsule the unit run retained about 60 MiB of scratch after the
+suite began sharing the build tools' caches. If you need a different
+location, set `PYTEST_ADDOPTS=--basetemp=/short/private/directory` for
+that run. Pytest clears this directory. Keep it short because Unix socket
+paths include the directory, a generated test name and a socket name.
 
 The integration sentences are from 2026-11-06. Until then the guide said an
 integration test crosses a packaging or process boundary without Docker,
```
