# Tested Python runners paired with `SKILL.md` for complex workflow sub-processes (starting with Pair Review)

From: Costin Cozianu with Antigravity (Gemini 4 Neon), 2026-12-21, after running a cross-model sibling pair review (`antigravity --model gemini-4-carbon-high/medium`) inside a Java capsule (`devcapsule-java-algos-wrap`).

Implement involved, repeatable sub-workflows of the general DevCapsule workflow (starting with the Pair Review Loop in `WORKFLOW.md`) as deterministic, unit-tested Python subcommands or skill tools paired with concise `SKILL.md` instructions—rather than leaving each LLM session to improvise CLI flags, timeouts, and stream parsing from scratch.

Why it could be worth doing:

- **Eliminates repeated token and time waste on CLI plumbing.** During a real pair review invoking `antigravity -p --model gemini-4-carbon-...`, the implementor agent had to rediscover multiple non-obvious CLI mechanics by trial and error: flag ordering (`--model` before `-p`), closing stdin (`< /dev/null`) to prevent hangs, `--disable-slash-commands` and `--add-dir` so `@Annotation` tokens in Java code are not misparsed, `--print-timeout` acting as a hard total wall-clock cap rather than an idle watchdog, and extracting `conversation_id` from `--output-format stream-json` to resume a timed-out review session without re-reading the codebase. Every future agent (Antigravity, Claude Code/Fable, Codex) will otherwise pay that same discovery tax repeatedly.
- **Progress-aware supervision instead of blind wall-clock timeouts.** Backend protocols (`antigravity -p --output-format stream-json`, `claude -p --output-format stream-json`, `codex exec --json`) emit live NDJSON progress events (`step_update`, tool completions, token deltas). A small tested Python supervisor can distinguish "actively reading files or thinking" from "actually hung", applying an inactivity timeout and clean session resume instead of killing deep reviews mid-flight.
- **Follows a pattern DevCapsule already proved.** `.agents/skills/devcapsule-recorded-e2e/` already pairs a concise `SKILL.md` with tested Python helper code so any agent executes a complex procedure deterministically. Extending that same split—deterministic mechanics in tested Python, judgment and triage in `SKILL.md` + the LLM—serves `WORKFLOW.md`'s portability and low-ceremony principles across all supported agent engines.

## 1. Engine-neutral reviewer invocation runner (Pair Review Loop)

A tested Python runner (under `devcapsule` or a bundled skill kit, unit-tested against mocked NDJSON CLI streams) that accepts a review brief, target files/diff, reviewer engine/model (e.g., `antigravity:gemini-4-carbon-high`, `claude:...`, `codex:...`), and optional session ID for round 2/3 follow-ups. It handles stdin closure, workspace/add-dir flags, NDJSON progress heartbeats with idle-timeout detection, automatic session ID capture for resume, and writes a clean Markdown review report to a predictable path (and optionally returns a WebConsole link).

## 2. Companion `SKILL.md` for any agent

A short, vendor-neutral `SKILL.md` (installed alongside the workflow/skills like `devcapsule-recorded-e2e`) telling any implementor agent when and how to invoke the Python runner, what context to put in the brief, and how to triage findings—keeping judgment with the pair and mechanical reliability in tested code.

## 3. Candidate pattern for other involved workflow sub-processes

Once proven on Pair Review, the same Python-runner + `SKILL.md` pattern can back other multi-step workflow procedures where agents otherwise improvise shell pipelines (such as diff-packet assembly, release-candidate smoke-evidence capture, or multi-round workstream triage).
