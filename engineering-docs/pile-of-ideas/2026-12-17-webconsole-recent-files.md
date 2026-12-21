# Recent Files view in the WebConsole file browser

From: Costin Cozianu with Antigravity (Gemini 4 Neon), 2026-12-17, while working in an Eclipse + Java capsule (`devcapsule-java-algos-wrap`).

Add a Recent Files view (or tab/sort mode) to the WebConsole file browser that lists workspace files ordered by most recent modification or creation time, newest first, so a user can jump straight to a newly created or edited file in one click instead of drilling down from the project root one directory at a time.

Why it could be worth doing:

- **Bridges IDE preview gaps.** Some IDEs (such as Eclipse) render Markdown poorly or lack built-in previews for other rich files (images, HTML, reports, media). The WebConsole file browser already renders these well in the host browser, but retracing a long path directory by directory breaks flow.
- **Deep project trees.** In ecosystems like Java (`AOC2026/java/src/main/java/home/...`), authored files routinely sit 7 to 10 directories deep.
- **Agent-generated files.** When coding agents write comparison reports, design notes, or preview artifacts into the workspace, the file the user wants to inspect next is almost always one of the most recently modified files. While `devcapsule instance --get-link <path>` works from the CLI once you know the path, a Recent Files view makes discovery immediate right inside the browser.

## 1. Reverse-chronological listing

Show the most recently modified/created files first (capped to a sensible limit, e.g. top 50–100), displaying the file name, its relative path from the project root, and a relative timestamp (e.g. "2m ago"), clicking straight into the existing file viewer.

## 2. Noise filtering and quick filters

Exclude common VCS, build, and cache directories (`.git/`, `target/`, `node_modules/`, `.venv/`, `__pycache__/`, and ideally `.gitignore`d build outputs) so compiler churn does not drown out authored files. Optional lightweight filters (e.g. All / Markdown / Media, or a filename substring filter) would make it even faster to pick out previewable artifacts.
