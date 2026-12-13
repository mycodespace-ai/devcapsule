# Synthesis: `project config` Testing Architecture & Declarative EBNF Grammar

Status: accepted as an experiment for 0.3.1 by the owner, 2026-12-08. The
owner directs that the grammar of `devcapsule project config` becomes data,
one typed structure from which the parser, the help, the discovery
templates, the scope classification and the syntax diagram are derived.
`maintenance` implements it.

Provenance: written on 2026-12-07 by Antigravity, Gemini 4 Carbon, at the
owner's request, as a reflection on the tests of PR #84 and PR #86. Moved
here from the repository root on 2026-12-08 by Claude Code, Claude Fable 5.2.
The text below the rule is unchanged. The verification note at the end is
the mover's.

**Context:** Post-review architectural analysis of PR #84 (`claude-fable-5-2`) and PR #86 (`gpt-6.2-astra`) on `mycodespace-ai/devcapsule` (`ws-maintenance/config-cli`), evaluated through *Software Engineering at Google* (Ch. 11 & Ch. 12), formal language theory (EBNF / Wirth syntax diagrams), and 2025–2026 empirical research on LLM performance under structural complexity.

---

## 1. Unit Testing Benchmark (*Software Engineering at Google*, Ch. 11 & 12)

Google separates **test scope** (how much code is exercised) from **test size** (what compute/I/O resources are permitted):

* **Small tests (Unit tier):** Single process, zero network/disk I/O, zero `sleep()` or PTY polling, deterministic, millisecond-scale feedback. Crucially, Google **allows** sociable in-memory collaboration across modules within the same repository in Small tests, provided execution remains fast, deterministic, and I/O-free.
* **Medium tests (Integration tier):** Localhost multi-process, real filesystem (`tmp_path`), subprocesses (`dot`, `python -m devcapsule`), and pseudo-terminals (`pty`).
* **Anti-brittleness principles (Ch. 12):**
  * Test observable public behavior/state rather than internal implementation details or raw text formatting.
  * Prefer real semantic parsers over brittle regex scraping of serialized outputs.
  * Keep tests DAMP (clear, self-contained setup/assertions) and avoid complex conditional state machines or multi-invariant graph traversals inside a single test function.

---

## 2. Assessment of PR #84 & PR #86

### What Improved Substantially in PR #86
1. **Semantic truth over `argparse`-only checks:** Original unit tests only ran `_parser(cmd).parse_args(...)` with placeholder tokens, missing domain rejections inside `Command.run()` (such as `set NAME VALUE --recommended` only allowing `memory|cpus`, `forget --recommended` only allowing `ide|memory|cpus|ACCESS`, and `--preview` writing nothing). Running expanded command lines against actual command execution exposed and fixed these inaccuracies.
2. **Elimination of brittle DOT regex scraping:** Replaced custom regexes (`_drawn`) over raw DOT source text with Graphviz's own structural JSON layout output (`dot -Tjson0`) and `xml.etree.ElementTree` for SVG verification.
3. **Cryptographic freshness & atomic writes:** Replaced spoofable DOT comment substrings with `sha256(dot + "\0" + svg_rendering)` stamped on the SVG, and buffered `dot -Tsvg` in memory so a failed render never leaves partial/corrupted files on disk.
4. **Readable visual topology (Round 1 recovery):** Preserved left-to-right prefix sharing without suffix merging, ensuring one straight track and dedicated terminal mark per synopsis (`in_degree == 1` for all nodes except root and explicit inline `A|B` joins) and clear orange coloring for `PROJECT_OPTIONS` (`--required`, `--offered`, `--recommended`).

### Actionable Gaps & Friction Points Identified
1. **The CI Gate Blind Spot (High Priority):**
   * Moving all cross-checks between `scripts/config_syntax_diagram.py` (`SYNTAX`) and `devcapsule` (`ConfigGroup`, leaf usage flags, `console_channel.edits_the_project`) out of `tests/unit/` (to satisfy strict solitary-unit-test mirror rules in `WORKFLOW-LOCAL.md`) into `tests/integration/` (`pytestmark = pytest.mark.integration`) removed CLI-to-diagram drift detection from `nox -s build` and hosted CI.
   * Currently, `check_config_syntax_diagram` in `noxfile.py` verifies only `SYNTAX -> .dot/.svg`, **not** `CLI -> SYNTAX`. If a command or flag changes in `project.py` without updating `SYNTAX`, `nox -s build` passes silently.
2. **Zero Small-Test Coverage of `diagram()`:**
   * `diagram(sections) -> str` is a 100% pure in-memory function, yet `tests/unit/scripts/test_config_syntax_diagram.py` never asserts on `diagram()` directly. All structural/escaping tests (`_html`, `_quoted`, `_node_id` collision handling) are gated behind `@needs_dot` in `tests/integration/`.
3. **Testing Pyramid Inversion & Subprocess Multiplication:**
   * Expanding all 20 synopses into 78 command lines and running every combination + `project.given(...)` setup as fresh Python CLI subprocesses inside the diagram test spawns hundreds of interpreter processes and embeds a brittle reverse-engineering state machine (`_example()`) inside the diagram test suite.
   * `test_scope_matches_the_console_for_every_drawn_line` is a pure in-memory Python set comparison with zero I/O, yet sits inside `pytest.mark.integration`.
   * `test_interactive_track_applies_the_confirmed_recommendation` polls `termios.ICANON` with `time.sleep(0.02)` over `pty.openpty()` inside the diagram test file rather than in `test_project_config_cli.py` (and calls `process.kill()` unconditionally in `finally:` even after clean `communicate()`).
4. **Subprocess Environment Stripping (`PATH: os.defpath`):**
   * `_run()` in `test_config_syntax_diagram_script.py` passes `env={"HOME": ..., "PATH": os.defpath}`, stripping locale/fontconfig variables and non-standard binary paths that `dot` helpers may need across developer workstations.

### Immediate Tactical Fixes (Before Any Larger Refactor)
* **Restore fast presubmit contract checking in `nox -s build`:** Add a fast (<50ms), in-process contract test (either in an appropriate contract test location permitted by `WORKFLOW-LOCAL.md` or as a fast non-Docker gate step) verifying `SYNTAX` vs. `ConfigGroup.help_sections()`, leaf parser flags, and `console_channel.edits_the_project`.
* **Add 2–3 Small unit tests for `diagram()`:** Test `_html` / `_quoted` backslash & entity escaping and `_node_id` cross-section disambiguation directly in `tests/unit/scripts/test_config_syntax_diagram.py` without requiring `dot`.
* **Split `test_real_tracks_have_separate_ends...`:** Separate graph topology invariants (root, joins, end-mark count, in-degree) from visual scope/color propagation invariants.

---

## 3. Strategic Architecture: Declarative EBNF Syntax as Data

### The Synchronization Problem ("No Obvious Deficiencies" vs. "Obviously No Deficiencies")
Across PR #84–#86, the `devcapsule project config` grammar is encoded in **seven places**:
1. `argparse` flag declarations in `Command.configure()` (`devcapsule/commands/project.py`)
2. Imperative option co-occurrence & scope guards in `Command.run()` (`_refuse_project_options`, `_check_recommendation_options`, `LAUNCHER_VALUE_NAMES` checks)
3. Grouped help tables in `ConfigGroup.help_sections()` / `advanced_sections()`
4. Discovery command templates in `devcapsule/configuration/choices.py`
5. Launcher console classifier (`devcapsule/configuration/console_channel.py`)
6. Web console classifier (`devcapsule_webconsole/configuration.py`)
7. Hand-written string synopses in `SYNTAX` (`scripts/config_syntax_diagram.py`)

Because `argparse` models a flat bag of flags rather than a sum-of-products grammar, valid flag combinations live in imperative `if` statements inside `run()`, forcing `SYNTAX` to be hand-authored and verified via 78 end-to-end integration tests.

### Pure Tree-Transformation Model (Code-First Static AST)
Representing the CLI grammar once as frozen, `mypy`-checked Python algebraic data types (EBNF combinators—**not** YAML/JSON or stringly-typed DSLs) turns every downstream artifact into a pure structural fold (catamorphism):

```python
@dataclass(frozen=True)
class Lit:
    text: str  # Typed literal word or flag, e.g. "show", "--recommended"

@dataclass(frozen=True)
class Arg:
    metavar: str           # e.g. "NAME", "VALUE", "CAPABILITY", "ACCESS"
    repeatable: bool = False  # True -> "CAPABILITY..."

@dataclass(frozen=True)
class Seq:
    items: tuple[Expr, ...]

@dataclass(frozen=True)
class Alt:
    branches: tuple[Expr, ...]

@dataclass(frozen=True)
class Opt:
    inner: Expr

@dataclass(frozen=True)
class Scoped:
    scope: Literal["project"]  # Marks project-shared mutations/previews
    inner: Expr

Expr = Lit | Arg | Seq | Alt | Opt | Scoped
```

### Pure Projections Over the Single AST
1. **`left_factor(expr) -> Expr`:** Pure tree rewrite (`Alt([Seq([X, A]), Seq([X, B])]) -> Seq([X, Alt([A, B])])`) that shares common command prefixes while **never** merging suffixes or end marks—guaranteeing readable straight tracks and `in_degree == 1` by construction.
2. **`simplify_for_diagram(ast) -> ast`:** Filters out `advanced=True` and `deprecated=True` tracks before rendering.
3. **`to_dot(ast) -> str`:** Thompson/Wirth single-entry single-exit (SESE) graph fold emitting readable DOT with section-prefixed node IDs and automatic orange styling inside `Scoped("project", ...)`.
4. **`parse(ast, argv) -> ParsedTrack | UsageError`:** Validates token structure and option co-occurrence declaratively before `Command.run()`, eliminating per-command `_refuse_project_options` boilerplate.
5. **`to_help(ast) -> str` & `is_project_scoped(ast, argv) -> bool`:** Drives `--help` (`--advanced`) and `edits_the_project` from the exact same data structure, making cross-module drift unrepresentable.

---

## 4. Why This Matters for LLM Collaborators (Empirical Evidence)

While frontier LLMs tolerate local syntactic verbosity within a single file well, empirical research from 2025–2026 shows they hit a steep reliability and token-cost cliff on **non-local invariant synchronization** and **nonlinear conditional branching**:

* **Branching Entropy (*Xie et al., ICML 2026*, `arXiv:2602.07882`):** Scattered conditional branching increases autoregressive token uncertainty (`LM-CC`); semantics-preserving structural simplification measurably improves LLM `pass@1` accuracy.
* **Defect Amplification in Low-Cohesion Code (*Tornhill, Borg et al., 2026*, `arXiv:2608.18645`):** Across 5,000 programs and 6 frontier LLMs, modifying lower-cohesion / higher-complexity code produced **60%+ more AI-induced defects** and higher token consumption. Without explicit human architectural direction, LLMs default to local additive patches rather than unifying abstractions.
* **Agentic Token Multipliers (*SIG State of Software 2026*) & Type Constraints (*Mündler et al., PLDI 2025*, `arXiv:2504.09246`):** Encoding domain invariants directly in static types/grammars cuts synthesis errors by >50% and prevents multi-round agentic repair loops.

**Architectural Rule of Thumb:** Whenever a single grammar or contract drives $\ge 3$ consumers across packages/files, human-directed unification into a static, typed Python AST shifts verification from expensive combinatorial integration testing ("no obvious deficiencies") to structural construction ("obviously no deficiencies").

---

## Verification note — 2026-12-08, Claude Fable 5.2

Checked against `release-0.3.1` at `c5388513`:

- Section 2, gap 1 holds. `check_config_syntax_diagram` in `noxfile.py`
  compares the committed files with `SYNTAX` only. Every comparison of
  `SYNTAX` with the command line is in
  `tests/integration/test_config_syntax_diagram_script.py`, which the build
  gate and the pull-request workflow deselect.
- Gaps 2 to 4 hold: the unit file never calls `diagram()`; the scope
  comparison is in memory and marked `integration`; `_run()` passes
  `PATH: os.defpath`.
- `devcapsule_webconsole` does not import `devcapsule`. Its classifier
  cannot be a function over the launcher's structure without a delivered
  copy of the data.

The citations of section 4, read from their arXiv abstract pages:

- `arXiv:2602.07882`, Xie et al., matches its description.
- `arXiv:2504.09246`, Mündler et al., matches: compilation errors reduced
  by more than half. The technique constrains the model's decoding by
  types. It does not measure code written against typed designs.
- `arXiv:2608.18645` is "Code Health in LLM-Based Test Generation:
  Effectiveness and Token Efficiency" (Wirdemann, Borg, Hagatulah,
  Tornhill, SCAM 2026). Its abstract reports CodeHealth as a weak but
  consistent signal of the effectiveness of generated tests. It does not
  state 5,000 programs, six models or 60% more defects. Those figures
  belong to another source or are unsupported; do not cite them from here.
- The Software Improvement Group report was not checked.
