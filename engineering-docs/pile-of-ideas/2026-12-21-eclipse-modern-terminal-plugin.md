# Modern xterm-compatible terminal plugin for DevCapsule's Eclipse image

From: Costin Cozianu with Antigravity (Gemini 4 Neon), 2026-12-21, while running Antigravity CLI inside Eclipse's embedded terminal (`devcapsule-java-algos-wrap`).

Ship or build a modern, xterm/VT-compliant embedded terminal plugin (drop-in under `/opt/eclipse/dropins/`) for DevCapsule's Eclipse image so CLI coding agents (Antigravity, Claude Code, Codex) render and behave cleanly inside Eclipse instead of breaking on the stock `org.eclipse.terminal` view.

Why it could be worth doing:

- **Stock Eclipse terminal breaks modern agent TUIs.** Eclipse's built-in `org.eclipse.terminal` (legacy TM Terminal) mangles alternate-screen redraws (`\e[?1049h/l`), Unicode box-drawing tables, OSC background-color probes (leading to white-on-white or black-on-black text), and cursor-repositioning progress indicators.
- **No `Shift+Enter` / extended keyboard support.** `org.eclipse.terminal` does not implement `CSI u`, `modifyOtherKeys`, or the Kitty keyboard protocol, so `Shift+Enter` sends the exact same byte as `Enter` and prematurely submits multi-line agent prompts.
- **Keeps Eclipse's best qualities intact.** Developers who prefer Eclipse's fast incremental JDT compiler and clutter-free Package Explorer/Outline should not have to abandon Eclipse for IntelliJ just to get a usable terminal for CLI agents.

## 1. Fastest path: SWT `Browser` + bundled `xterm.js` + local PTY bridge

Bundle VS Code's MIT-licensed `xterm.js` inside an Eclipse `ViewPart` hosting an SWT `Browser` (WebKitGTK on Linux), wired over a loopback WebSocket to a local PTY (`pty4j` or Eclipse's native PTY helper). Roughly a few hundred lines of Java glue delivers full VS Code terminal fidelity (24-bit color, alt-screen, crisp Unicode tables, `CSI u` / `Shift+Enter`, bracketed paste, smooth scrollback) as a self-contained drop-in JAR for `/opt/eclipse/dropins/`.

## 2. Native alternative: pure Java/SWT VT emulator or upstream patch

Alternatively, evaluate existing Marketplace terminal plugins or write/patch a pure Java/SWT VT parser (`org.eclipse.terminal.control`) implementing Paul Williams' DEC ANSI state machine, 24-bit SGR colors, `1049h/l` alt-screen, and `CSI u` / `modifyOtherKeys`. More engineering work than embedding `xterm.js`, but avoids browser-widget overhead and could potentially be upstreamed to `eclipse-platform`.
